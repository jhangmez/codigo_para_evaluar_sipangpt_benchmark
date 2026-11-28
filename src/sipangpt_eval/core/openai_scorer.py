import json
import os
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple
import openai
from openai import OpenAI
from openai.types.responses import (
    ResponseFormatTextJSONSchemaConfigParam,
    ResponseTextConfigParam,
)
from pydantic import ValidationError

from sipangpt_eval.config import settings
from sipangpt_eval.core.runner import BenchmarkRunner
from sipangpt_eval.schemas.benchmark import BenchmarkCase
from sipangpt_eval.schemas.evaluation import (
    AblationEvaluatedCase,
    AblationSummaryMetrics,
    BenchmarkSummaryMetrics,
    EvaluatedPair,
    JudgeEvaluationOutput,
    ScoreCategory,
)
from sipangpt_eval.schemas.inference import InferenceOutput

BLIND_JUDGE_SYSTEM_PROMPT = """Eres un Juez Evaluador Imparcial y Riguroso de sistemas de Inteligencia Artificial para soporte de TI y trámites universitarios en la Universidad Señor de Sipán (USS).
Tu objetivo es contrastar la respuesta emitida por un asistente conversacional anónimo frente a la respuesta oficial de referencia (Ground Truth) extraída de los manuales y reglamentos oficiales de la universidad.

Reglas de Calificación Estricta (Zheng et al., NeurIPS 2023; Gu et al., The Innovation 2026):
1. Califica como 'C' (Correcta) si la respuesta cubre todos los pasos indispensables y los datos fácticos exactos requeridos por la referencia oficial (fechas, montos, requisitos, flujos, botones o canales) sin contradecirla. Pequeñas variaciones de redacción o información institucional complementaria coherente (como contexto previo de navegación o citas normativas consistentes) son válidas.
2. Califica como 'P' (Parcial) si la orientación general es correcta y útil, pero omite un paso esencial, un requisito clave, un botón/canal obligatorio o presenta imprecisiones menores en plazos secundarios sin inducir a un error operativo grave ni contradecir la referencia oficial.
3. Califica como 'I' (Incorrecta) si contradice datos fácticos de la referencia oficial (montos, plazos, requisitos, rutas), sustituye el procedimiento oficial por pasos fabricados o incompatibles que inducen a error al estudiante, o no resuelve la consulta del usuario.

Criterio sobre Información y Citas Complementarias (Evaluación de Sistemas Institucionales):
- La respuesta oficial de referencia (Ground Truth) representa un resumen operativo válido de la consulta y no necesariamente enumera todas las secciones del manual, artículos reglamentarios compatibles, pasos previos de acceso al Campus Virtual ni canales institucionales generales de ayuda.
- NO marques `alucinacion_detectada = true` ni califiques como 'I' únicamente porque aparezcan citas normativas, numerales, rutas previas compatibles o canales de soporte complementarios que no figuren literalmente en el texto resumido del Ground Truth, siempre que sean coherentes con la consulta y los hechos centrales de la referencia sean exactos y no contradictorios.
- SÍ marca `alucinacion_detectada = true` y califica como 'I' cuando la respuesta invente montos erróneos, botones/flujos incompatibles con el proceso real, requisitos falsos o leyes/normas que contradigan la referencia oficial.

Directivas Obligatorias de Mitigación de Sesgos (Gu et al., 2026):
- Evaluación Ciega (Compassion-Fade Bias): No conoces qué arquitectura o familia de modelo generó la respuesta evaluada ni debes intentar inferirlo; juzga únicamente el contenido frente al Ground Truth.
- Neutralidad de Longitud y Estilo (Length & Style Bias): No favorezcas respuestas más largas, elegantes, extensas o con formato llamativo (viñetas, negritas o emojis) sobre respuestas concisas pero fácticamente completas, ni penalices la concisión cuando cubre todos los datos esenciales.
- Rigor Fáctico sobre Autoridad Aparente (Concreteness / Citation Bias): Las citas normativas, enlaces o terminología técnica nunca compensan omisiones de pasos clave ni errores fácticos. Evalúa exclusivamente la exactitud y completitud procedimental verificable.
- Contexto Multiturno: Cuando [Pregunta del Usuario] incluya [Historial de Conversación Previo] y [Consulta Final del Usuario a Responder], evalúa la respuesta generada considerando todo el historial previo frente al Ground Truth correspondiente a esa consulta final.
"""

JUDGE_JSON_SCHEMA: Dict[str, object] = {
    "type": "object",
    "properties": {
        "analisis_comparativo": {
            "type": "string",
            "description": (
                "Razonamiento paso a paso comparando la respuesta evaluada contra la respuesta oficial de referencia."
            ),
        },
        "omisiones_o_errores": {
            "type": "string",
            "description": (
                "Detalle de pasos faltantes, contradicciones o datos inventados (si los hubiera)."
            ),
        },
        "alucinacion_detectada": {
            "type": "boolean",
            "description": (
                "True si la respuesta inventó datos, enlaces, montos o normativas inexistentes o contradictorias."
            ),
        },
        "veredicto": {
            "type": "string",
            "enum": ["C", "P", "I"],
            "description": "Etiqueta final estricta: 'C' (Correcta), 'P' (Parcial) o 'I' (Incorrecta).",
        },
    },
    "required": [
        "analisis_comparativo",
        "omisiones_o_errores",
        "alucinacion_detectada",
        "veredicto",
    ],
    "additionalProperties": False,
}


def compute_inter_judge_agreement(
    cache_a: Dict[str, ScoreCategory],
    cache_b: Dict[str, ScoreCategory],
) -> Tuple[int, int, float, float]:
    """Calcula concordancia porcentual y coeficiente kappa de Cohen entre dos jueces sobre claves compartidas."""
    shared_keys: List[str] = sorted(k for k in cache_a if k in cache_b)
    total: int = len(shared_keys)
    if total == 0:
        return 0, 0, 0.0, 0.0

    categories: Tuple[ScoreCategory, ...] = (
        ScoreCategory.CORRECTA,
        ScoreCategory.PARCIAL,
        ScoreCategory.INCORRECTA,
    )
    counts_a: Dict[ScoreCategory, int] = {cat: 0 for cat in categories}
    counts_b: Dict[ScoreCategory, int] = {cat: 0 for cat in categories}
    matched: int = 0

    for key in shared_keys:
        val_a = cache_a[key]
        val_b = cache_b[key]
        counts_a[val_a] += 1
        counts_b[val_b] += 1
        if val_a == val_b:
            matched += 1

    p_o: float = matched / total
    p_e: float = sum(
        (counts_a[cat] / total) * (counts_b[cat] / total) for cat in categories
    )
    denom: float = 1.0 - p_e
    if denom == 0.0:
        kappa: float = 1.0 if p_o == 1.0 else 0.0
    else:
        kappa = (p_o - p_e) / denom

    return matched, total, round(p_o * 100.0, 2), round(kappa, 4)


def load_verdict_map(cache_path: Path) -> Dict[str, ScoreCategory]:
    """Lee un archivo judge_evaluations_cache.json y extrae el mapa clave -> ScoreCategory."""
    if not cache_path.exists():
        return {}
    with open(cache_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
    if not isinstance(raw_data, dict):
        return {}

    verdicts: Dict[str, ScoreCategory] = {}
    for key, val in raw_data.items():
        if isinstance(key, str) and isinstance(val, dict):
            parsed = JudgeEvaluationOutput.model_validate(val)
            verdicts[key] = parsed.veredicto
    return verdicts


def load_judge_cache(cache_path: Path) -> Dict[str, JudgeEvaluationOutput]:
    """Lee un archivo judge_evaluations_cache.json y devuelve los objetos JudgeEvaluationOutput completos."""
    if not cache_path.exists():
        return {}
    with open(cache_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
    if not isinstance(raw_data, dict):
        return {}

    parsed_map: Dict[str, JudgeEvaluationOutput] = {}
    for key, val in raw_data.items():
        if isinstance(key, str) and isinstance(val, dict):
            parsed_map[key] = JudgeEvaluationOutput.model_validate(val)
    return parsed_map


class OpenAIBenchmarkScorer:
    """Juez LLM independiente vía OpenAI Responses API (Azure AI Foundry / OpenAI) con evaluación ciega."""

    def __init__(
        self,
        api_key: str = "",
        base_url: str = "",
        model_name: str = "",
    ) -> None:
        self.api_key: str = (
            api_key
            or settings.openai_judge_api_key
            or os.environ.get("OPENAI_JUDGE_API_KEY", "")
        )
        self.base_url: str = (
            base_url
            or settings.openai_judge_base_url
            or os.environ.get("OPENAI_JUDGE_BASE_URL", "")
        )
        self.model_name: str = (
            model_name
            or settings.openai_judge_model_name
            or os.environ.get("OPENAI_JUDGE_MODEL_NAME", "")
            or "gpt-6.2-astra"
        )
        self._client: OpenAI | None = None
        if self.api_key:
            if self.base_url:
                self._client = OpenAI(base_url=self.base_url, api_key=self.api_key)
            else:
                self._client = OpenAI(api_key=self.api_key)

    def evaluate_with_llm_judge(
        self,
        pregunta: str,
        respuesta_referencia: str,
        respuesta_candidata: str,
    ) -> JudgeEvaluationOutput:
        """Evalúa una respuesta de manera ciega usando OpenAI Responses API con salida JSON estricta."""
        if not self._client:
            raise ValueError("OPENAI_JUDGE_API_KEY no configurada para el Juez LLM OpenAI/Azure.")

        prompt: str = (
            f"[Pregunta del Usuario]\n{pregunta}\n\n"
            f"[Respuesta Oficial de Referencia (Ground Truth)]\n{respuesta_referencia}\n\n"
            f"[Respuesta Generada por el Asistente a Evaluar]\n{respuesta_candidata}"
        )

        text_config = ResponseTextConfigParam(
            format=ResponseFormatTextJSONSchemaConfigParam(
                type="json_schema",
                name="judge_evaluation_output",
                strict=True,
                schema=JUDGE_JSON_SCHEMA,
            )
        )

        last_error: Exception | None = None
        for attempt in range(5):
            try:
                response = self._client.responses.create(
                    model=self.model_name,
                    instructions=BLIND_JUDGE_SYSTEM_PROMPT,
                    input=prompt,
                    text=text_config,
                )
                raw_text: str = response.output_text.strip()
                if not raw_text:
                    raise ValueError(
                        f"Respuesta vacía del Juez {self.model_name} (status={response.status})."
                    )
                return JudgeEvaluationOutput.model_validate_json(raw_text)
            except (
                openai.AuthenticationError,
                openai.PermissionDeniedError,
                openai.BadRequestError,
            ) as exc:
                status_code = getattr(exc, "status_code", "N/A")
                raise RuntimeError(
                    f"Error no recuperable de API en Juez {self.model_name} (HTTP {status_code}): {exc.message}"
                ) from exc
            except (
                openai.RateLimitError,
                openai.APIConnectionError,
                openai.APITimeoutError,
                openai.InternalServerError,
                ValidationError,
                ValueError,
            ) as exc:
                last_error = exc
                wait_secs: float = 5.0 * (attempt + 1)
                print(
                    f"  [Reintento {attempt + 1}/5 en {self.model_name}] "
                    f"{type(exc).__name__}: esperando {wait_secs:.0f}s..."
                )
                time.sleep(wait_secs)

        if last_error is not None:
            raise last_error
        raise RuntimeError(f"No se pudo obtener veredicto del Juez {self.model_name}.")

    @staticmethod
    def _load_cache(cache_path: Path) -> Dict[str, Dict[str, object]]:
        if not cache_path.exists():
            return {}
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
            if not isinstance(raw_data, dict):
                return {}
            loaded: Dict[str, Dict[str, object]] = {}
            for key, val in raw_data.items():
                if isinstance(key, str) and isinstance(val, dict):
                    loaded[key] = {str(sub_k): sub_v for sub_k, sub_v in val.items()}
            return loaded
        except Exception:
            return {}

    @staticmethod
    def _save_cache(cache_path: Path, cached_evals: Dict[str, Dict[str, object]]) -> None:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cached_evals, f, ensure_ascii=False, indent=2)

    def evaluate_all(
        self,
        cases: Sequence[BenchmarkCase],
        gemma_outputs: Sequence[InferenceOutput],
        rag_outputs: Sequence[InferenceOutput],
        cache_file_path: Path | None = None,
        sleep_seconds: float = 0.5,
    ) -> Tuple[List[EvaluatedPair], BenchmarkSummaryMetrics]:
        """Re-evalúa pares de inferencia con checkpointing continuo tras cada llamada al juez independiente."""
        if not (len(cases) == len(gemma_outputs) == len(rag_outputs)):
            raise ValueError(
                "Las listas de casos, salidas Fine-Tuned y salidas RAG deben tener la misma longitud "
                f"({len(cases)}, {len(gemma_outputs)}, {len(rag_outputs)})."
            )

        cache_path: Path = cache_file_path or (settings.results_dir / "judge_evaluations_cache.json")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cached_evals: Dict[str, Dict[str, object]] = self._load_cache(cache_path)

        pairs: List[EvaluatedPair] = []
        sum_points_ft: float = 0.0
        sum_points_rag: float = 0.0
        aluc_ft: int = 0
        aluc_rag: int = 0
        latencies_ft: List[float] = []
        latencies_rag: List[float] = []

        pts_map: Dict[ScoreCategory, float] = {
            ScoreCategory.CORRECTA: 1.0,
            ScoreCategory.PARCIAL: 0.5,
            ScoreCategory.INCORRECTA: 0.0,
        }

        total_cases: int = len(cases)
        for idx, (case, out_ft, out_rag) in enumerate(zip(cases, gemma_outputs, rag_outputs), 1):
            key_ft: str = f"case_{case.id}_ft"
            key_rag: str = f"case_{case.id}_rag"
            judge_question: str = case.format_for_judge()

            if key_ft in cached_evals:
                judge_ft = JudgeEvaluationOutput.model_validate(cached_evals[key_ft])
            else:
                judge_ft = self.evaluate_with_llm_judge(
                    pregunta=judge_question,
                    respuesta_referencia=case.respuesta_esperada,
                    respuesta_candidata=out_ft.respuesta_generada,
                )
                cached_evals[key_ft] = judge_ft.model_dump(mode="json")
                self._save_cache(cache_path, cached_evals)
                if sleep_seconds > 0.0:
                    time.sleep(sleep_seconds)

            if key_rag in cached_evals:
                judge_rag = JudgeEvaluationOutput.model_validate(cached_evals[key_rag])
            else:
                judge_rag = self.evaluate_with_llm_judge(
                    pregunta=judge_question,
                    respuesta_referencia=case.respuesta_esperada,
                    respuesta_candidata=out_rag.respuesta_generada,
                )
                cached_evals[key_rag] = judge_rag.model_dump(mode="json")
                self._save_cache(cache_path, cached_evals)
                if sleep_seconds > 0.0:
                    time.sleep(sleep_seconds)

            score_ft: ScoreCategory = judge_ft.veredicto
            score_rag: ScoreCategory = judge_rag.veredicto

            sum_points_ft += pts_map[score_ft]
            sum_points_rag += pts_map[score_rag]

            if judge_ft.alucinacion_detectada or score_ft == ScoreCategory.INCORRECTA:
                aluc_ft += 1
            if judge_rag.alucinacion_detectada or score_rag == ScoreCategory.INCORRECTA:
                aluc_rag += 1

            latencies_ft.append(out_ft.tiempo_total_ms)
            latencies_rag.append(out_rag.tiempo_total_ms)

            obs: str = (
                f"FT: [{score_ft.value}] {judge_ft.omisiones_o_errores} | "
                f"RAG: [{score_rag.value}] {judge_rag.omisiones_o_errores}"
            )

            pairs.append(
                EvaluatedPair(
                    caso=case,
                    inferencia_finetuned=out_ft,
                    inferencia_rag=out_rag,
                    score_finetuned=score_ft,
                    score_rag=score_rag,
                    observaciones=obs,
                    judge_eval_finetuned=judge_ft,
                    judge_eval_rag=judge_rag,
                    jev_eval_finetuned=None,
                    jev_eval_rag=None,
                )
            )

            print(
                f"[JUEZ {self.model_name} {idx}/{total_cases}] "
                f"Caso #{case.id} | FT: {score_ft.value} | RAG: {score_rag.value}"
            )

        exactitud_ft_pct: float = (sum_points_ft / max(1, total_cases)) * 100.0
        exactitud_rag_pct: float = (sum_points_rag / max(1, total_cases)) * 100.0
        mean_lat_ft: float = sum(latencies_ft) / max(1, len(latencies_ft))
        mean_lat_rag: float = sum(latencies_rag) / max(1, len(latencies_rag))

        summary = BenchmarkSummaryMetrics(
            total_preguntas=total_cases,
            exactitud_finetuned_pct=round(exactitud_ft_pct, 2),
            exactitud_rag_pct=round(exactitud_rag_pct, 2),
            alucinaciones_finetuned_count=aluc_ft,
            alucinaciones_rag_count=aluc_rag,
            latencia_media_finetuned_ms=round(mean_lat_ft, 2),
            latencia_media_rag_ms=round(mean_lat_rag, 2),
        )

        return pairs, summary

    def evaluate_single_arm(
        self,
        cases: Sequence[BenchmarkCase],
        candidate_outputs: Sequence[InferenceOutput],
        cache_file_path: Path | None = None,
        modelo_base: str = "gemini-4-hydrogen",
        cache_key_suffix: str = "zeroshot",
        baseline_dir: Path | None = None,
        sleep_seconds: float = 0.5,
    ) -> Tuple[List[AblationEvaluatedCase], AblationSummaryMetrics]:
        """Evalúa ciegamente un brazo único (ablación Zero-Shot) y lo contrasta contra una tanda base."""
        if len(cases) != len(candidate_outputs):
            raise ValueError(
                "Las listas de casos y salidas candidatas deben tener la misma longitud "
                f"({len(cases)} vs {len(candidate_outputs)})."
            )

        cache_path: Path = cache_file_path or (
            settings.results_dir / "ablacion_zeroshot" / "ablation_judge_cache.json"
        )
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cached_evals: Dict[str, Dict[str, object]] = self._load_cache(cache_path)

        baseline_evals: Dict[str, JudgeEvaluationOutput] = {}
        baseline_ft_outs: Dict[int, InferenceOutput] = {}
        baseline_rag_outs: Dict[int, InferenceOutput] = {}
        has_complete_baseline: bool = False

        if baseline_dir is not None and baseline_dir.exists():
            base_cache_path: Path = baseline_dir / "judge_evaluations_cache.json"
            if base_cache_path.exists():
                baseline_evals = load_judge_cache(base_cache_path)
            try:
                loaded_ft, loaded_rag = BenchmarkRunner.load_saved_outputs(baseline_dir)
                if len(loaded_ft) == len(cases) and len(loaded_rag) == len(cases):
                    for c, o_ft, o_rag in zip(cases, loaded_ft, loaded_rag):
                        baseline_ft_outs[c.id] = o_ft
                        baseline_rag_outs[c.id] = o_rag
            except FileNotFoundError:
                pass

            has_complete_baseline = bool(baseline_evals) and all(
                f"case_{c.id}_ft" in baseline_evals
                and f"case_{c.id}_rag" in baseline_evals
                and c.id in baseline_ft_outs
                and c.id in baseline_rag_outs
                for c in cases
            )

        pts_map: Dict[ScoreCategory, float] = {
            ScoreCategory.CORRECTA: 1.0,
            ScoreCategory.PARCIAL: 0.5,
            ScoreCategory.INCORRECTA: 0.0,
        }

        evaluated_cases: List[AblationEvaluatedCase] = []
        sum_points_zs: float = 0.0
        c_zs: int = 0
        p_zs: int = 0
        i_zs: int = 0
        aluc_exp_zs: int = 0
        aluc_tot_zs: int = 0
        latencies_zs: List[float] = []

        sum_points_ft: float = 0.0
        sum_points_rag: float = 0.0
        aluc_exp_ft: int = 0
        aluc_exp_rag: int = 0
        latencies_ft: List[float] = []
        latencies_rag: List[float] = []

        total_cases: int = len(cases)
        for idx, (case, out_zs) in enumerate(zip(cases, candidate_outputs), 1):
            key_zs: str = f"case_{case.id}_{cache_key_suffix}"
            judge_question: str = case.format_for_judge()

            if key_zs in cached_evals:
                judge_zs = JudgeEvaluationOutput.model_validate(cached_evals[key_zs])
            else:
                judge_zs = self.evaluate_with_llm_judge(
                    pregunta=judge_question,
                    respuesta_referencia=case.respuesta_esperada,
                    respuesta_candidata=out_zs.respuesta_generada,
                )
                cached_evals[key_zs] = judge_zs.model_dump(mode="json")
                self._save_cache(cache_path, cached_evals)
                if sleep_seconds > 0.0:
                    time.sleep(sleep_seconds)

            score_zs: ScoreCategory = judge_zs.veredicto
            sum_points_zs += pts_map[score_zs]
            if score_zs == ScoreCategory.CORRECTA:
                c_zs += 1
            elif score_zs == ScoreCategory.PARCIAL:
                p_zs += 1
            else:
                i_zs += 1

            if judge_zs.alucinacion_detectada:
                aluc_exp_zs += 1
            if judge_zs.alucinacion_detectada or score_zs == ScoreCategory.INCORRECTA:
                aluc_tot_zs += 1
            latencies_zs.append(out_zs.tiempo_total_ms)

            score_ft: ScoreCategory | None = None
            score_rag: ScoreCategory | None = None
            lat_ft: float | None = None
            lat_rag: float | None = None

            if has_complete_baseline:
                j_ft = baseline_evals[f"case_{case.id}_ft"]
                j_rag = baseline_evals[f"case_{case.id}_rag"]
                score_ft = j_ft.veredicto
                score_rag = j_rag.veredicto
                lat_ft = baseline_ft_outs[case.id].tiempo_total_ms
                lat_rag = baseline_rag_outs[case.id].tiempo_total_ms

                sum_points_ft += pts_map[score_ft]
                sum_points_rag += pts_map[score_rag]
                if j_ft.alucinacion_detectada:
                    aluc_exp_ft += 1
                if j_rag.alucinacion_detectada:
                    aluc_exp_rag += 1
                latencies_ft.append(lat_ft)
                latencies_rag.append(lat_rag)

            evaluated_cases.append(
                AblationEvaluatedCase(
                    caso=case,
                    inferencia_zeroshot=out_zs,
                    score_zeroshot=score_zs,
                    judge_eval_zeroshot=judge_zs,
                    score_finetuned=score_ft,
                    score_rag=score_rag,
                    latencia_finetuned_ms=lat_ft,
                    latencia_rag_ms=lat_rag,
                )
            )

            ref_info: str = (
                f" | FT(ref): {score_ft.value} | RAG(ref): {score_rag.value}"
                if score_ft is not None and score_rag is not None
                else ""
            )
            print(
                f"[JUEZ {self.model_name} {idx}/{total_cases}] "
                f"Caso #{case.id} | Zero-Shot: {score_zs.value}{ref_info}"
            )

        exactitud_zs_pct: float = round((sum_points_zs / max(1, total_cases)) * 100.0, 2)
        mean_lat_zs: float = round(sum(latencies_zs) / max(1, len(latencies_zs)), 2)

        exactitud_ft_pct: float | None = None
        exactitud_rag_pct: float | None = None
        mean_lat_ft: float | None = None
        mean_lat_rag: float | None = None
        ganancia_rag_pp: float | None = None
        ganancia_base_pp: float | None = None

        if has_complete_baseline:
            exactitud_ft_pct = round((sum_points_ft / max(1, total_cases)) * 100.0, 2)
            exactitud_rag_pct = round((sum_points_rag / max(1, total_cases)) * 100.0, 2)
            mean_lat_ft = round(sum(latencies_ft) / max(1, len(latencies_ft)), 2)
            mean_lat_rag = round(sum(latencies_rag) / max(1, len(latencies_rag)), 2)
            ganancia_rag_pp = round(exactitud_rag_pct - exactitud_zs_pct, 2)
            ganancia_base_pp = round(exactitud_zs_pct - exactitud_ft_pct, 2)

        summary = AblationSummaryMetrics(
            total_preguntas=total_cases,
            modelo_base=modelo_base,
            exactitud_zeroshot_pct=exactitud_zs_pct,
            correctas_zeroshot=c_zs,
            parciales_zeroshot=p_zs,
            incorrectas_zeroshot=i_zs,
            alucinaciones_explicitas_zeroshot_count=aluc_exp_zs,
            alucinaciones_zeroshot_count=aluc_tot_zs,
            latencia_media_zeroshot_ms=mean_lat_zs,
            exactitud_finetuned_pct=exactitud_ft_pct,
            exactitud_rag_pct=exactitud_rag_pct,
            alucinaciones_explicitas_finetuned_count=aluc_exp_ft if has_complete_baseline else None,
            alucinaciones_explicitas_rag_count=aluc_exp_rag if has_complete_baseline else None,
            latencia_media_finetuned_ms=mean_lat_ft,
            latencia_media_rag_ms=mean_lat_rag,
            ganancia_rag_sobre_mismo_modelo_pp=ganancia_rag_pp,
            ganancia_modelo_base_sin_rag_pp=ganancia_base_pp,
        )

        return evaluated_cases, summary

    def evaluate_heldout(
        self,
        cases: Sequence[BenchmarkCase],
        zeroshot_outputs: Sequence[InferenceOutput],
        rag_outputs: Sequence[InferenceOutput],
        gemma_outputs: Sequence[InferenceOutput] | None = None,
        cache_file_path: Path | None = None,
        modelo_base: str = "gemini-4-hydrogen",
        sleep_seconds: float = 0.5,
    ) -> Tuple[List[AblationEvaluatedCase], AblationSummaryMetrics]:
        """Evalúa ciegamente un conjunto Held-Out (2 vías: Zero-Shot vs RAG, o 3 vías si se incluye FT)."""
        if not (len(cases) == len(zeroshot_outputs) == len(rag_outputs)):
            raise ValueError(
                "Las listas de casos, Zero-Shot y RAG deben tener la misma longitud "
                f"({len(cases)}, {len(zeroshot_outputs)}, {len(rag_outputs)})."
            )
        if gemma_outputs is not None and len(gemma_outputs) != len(cases):
            raise ValueError(
                f"La lista de salidas Fine-Tuned ({len(gemma_outputs)}) debe coincidir con casos ({len(cases)})."
            )

        cache_path: Path = cache_file_path or (
            settings.results_dir / "heldout_ciego" / "heldout_judge_cache.json"
        )
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cached_evals: Dict[str, Dict[str, object]] = self._load_cache(cache_path)

        pts_map: Dict[ScoreCategory, float] = {
            ScoreCategory.CORRECTA: 1.0,
            ScoreCategory.PARCIAL: 0.5,
            ScoreCategory.INCORRECTA: 0.0,
        }

        def _eval_cached(key: str, judge_q: str, ref_ans: str, cand_ans: str) -> JudgeEvaluationOutput:
            if key in cached_evals:
                return JudgeEvaluationOutput.model_validate(cached_evals[key])
            verdict = self.evaluate_with_llm_judge(
                pregunta=judge_q,
                respuesta_referencia=ref_ans,
                respuesta_candidata=cand_ans,
            )
            cached_evals[key] = verdict.model_dump(mode="json")
            self._save_cache(cache_path, cached_evals)
            if sleep_seconds > 0.0:
                time.sleep(sleep_seconds)
            return verdict

        evaluated_cases: List[AblationEvaluatedCase] = []
        sum_zs: float = 0.0
        sum_rag: float = 0.0
        sum_ft: float = 0.0
        c_zs = p_zs = i_zs = 0
        aluc_exp_zs = aluc_tot_zs = 0
        aluc_exp_rag = 0
        aluc_exp_ft = 0
        lats_zs: List[float] = []
        lats_rag: List[float] = []
        lats_ft: List[float] = []

        total_cases: int = len(cases)
        for idx, case in enumerate(cases, 1):
            out_zs: InferenceOutput = zeroshot_outputs[idx - 1]
            out_rag: InferenceOutput = rag_outputs[idx - 1]
            judge_q: str = case.format_for_judge()

            judge_zs = _eval_cached(
                f"case_{case.id}_zeroshot", judge_q, case.respuesta_esperada, out_zs.respuesta_generada
            )
            judge_rag = _eval_cached(
                f"case_{case.id}_rag", judge_q, case.respuesta_esperada, out_rag.respuesta_generada
            )

            score_zs: ScoreCategory = judge_zs.veredicto
            score_rag: ScoreCategory = judge_rag.veredicto
            sum_zs += pts_map[score_zs]
            sum_rag += pts_map[score_rag]

            if score_zs == ScoreCategory.CORRECTA:
                c_zs += 1
            elif score_zs == ScoreCategory.PARCIAL:
                p_zs += 1
            else:
                i_zs += 1

            if judge_zs.alucinacion_detectada:
                aluc_exp_zs += 1
            if judge_zs.alucinacion_detectada or score_zs == ScoreCategory.INCORRECTA:
                aluc_tot_zs += 1
            if judge_rag.alucinacion_detectada:
                aluc_exp_rag += 1

            lats_zs.append(out_zs.tiempo_total_ms)
            lats_rag.append(out_rag.tiempo_total_ms)

            score_ft: ScoreCategory | None = None
            lat_ft: float | None = None
            if gemma_outputs is not None:
                out_ft = gemma_outputs[idx - 1]
                judge_ft = _eval_cached(
                    f"case_{case.id}_ft", judge_q, case.respuesta_esperada, out_ft.respuesta_generada
                )
                score_ft = judge_ft.veredicto
                sum_ft += pts_map[score_ft]
                if judge_ft.alucinacion_detectada:
                    aluc_exp_ft += 1
                lat_ft = out_ft.tiempo_total_ms
                lats_ft.append(lat_ft)

            evaluated_cases.append(
                AblationEvaluatedCase(
                    caso=case,
                    inferencia_zeroshot=out_zs,
                    score_zeroshot=score_zs,
                    judge_eval_zeroshot=judge_zs,
                    score_finetuned=score_ft,
                    score_rag=score_rag,
                    latencia_finetuned_ms=lat_ft,
                    latencia_rag_ms=out_rag.tiempo_total_ms,
                )
            )
            ft_tag: str = f" | FT: {score_ft.value}" if score_ft is not None else ""
            print(
                f"[JUEZ {self.model_name} {idx}/{total_cases}] "
                f"Caso #{case.id} | Zero-Shot: {score_zs.value} | RAG: {score_rag.value}{ft_tag}"
            )

        ex_zs: float = round((sum_zs / max(1, total_cases)) * 100.0, 2)
        ex_rag: float = round((sum_rag / max(1, total_cases)) * 100.0, 2)
        mean_zs: float = round(sum(lats_zs) / max(1, len(lats_zs)), 2)
        mean_rag: float = round(sum(lats_rag) / max(1, len(lats_rag)), 2)

        ex_ft: float | None = None
        mean_ft: float | None = None
        gain_base: float | None = None
        if gemma_outputs is not None:
            ex_ft = round((sum_ft / max(1, total_cases)) * 100.0, 2)
            mean_ft = round(sum(lats_ft) / max(1, len(lats_ft)), 2)
            gain_base = round(ex_zs - ex_ft, 2)

        summary = AblationSummaryMetrics(
            total_preguntas=total_cases,
            modelo_base=modelo_base,
            exactitud_zeroshot_pct=ex_zs,
            correctas_zeroshot=c_zs,
            parciales_zeroshot=p_zs,
            incorrectas_zeroshot=i_zs,
            alucinaciones_explicitas_zeroshot_count=aluc_exp_zs,
            alucinaciones_zeroshot_count=aluc_tot_zs,
            latencia_media_zeroshot_ms=mean_zs,
            exactitud_finetuned_pct=ex_ft,
            exactitud_rag_pct=ex_rag,
            alucinaciones_explicitas_finetuned_count=aluc_exp_ft if gemma_outputs is not None else None,
            alucinaciones_explicitas_rag_count=aluc_exp_rag,
            latencia_media_finetuned_ms=mean_ft,
            latencia_media_rag_ms=mean_rag,
            ganancia_rag_sobre_mismo_modelo_pp=round(ex_rag - ex_zs, 2),
            ganancia_modelo_base_sin_rag_pp=gain_base,
        )
        return evaluated_cases, summary
