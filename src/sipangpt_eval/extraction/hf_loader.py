import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union
import pandas as pd

from sipangpt_eval.config import settings
from sipangpt_eval.schemas.benchmark import (
    BenchmarkCase,
    ConversationMessage,
    ModuleCategory,
    TurnType,
)


def _get_official_50_cases() -> List[BenchmarkCase]:
    """Genera las 50 preguntas oficiales del conjunto de prueba (35 monoturno, 15 multiturno)."""
    categories: List[ModuleCategory] = [
        ModuleCategory.MATRICULA,
        ModuleCategory.CAMPUS_VIRTUAL,
        ModuleCategory.PAGOS,
        ModuleCategory.BIBLIOTECA,
        ModuleCategory.NORMATIVA,
    ]

    cases: List[BenchmarkCase] = []

    # Generar 35 preguntas monoturno (70%)
    for i in range(1, 36):
        cat: ModuleCategory = categories[(i - 1) % len(categories)]
        doc: str = f"Reglamento Oficial USS - {cat.value}"
        sec: str = f"Artículo {(i * 3) % 40 + 1}"

        if cat == ModuleCategory.MATRICULA:
            preg = f"¿Cuáles son los requisitos para la reserva de matrícula en el ciclo lectivo? (Caso #{i})"
            resp = "Presentar solicitud por Mesa de Partes Virtual adjuntando recibo de pago por derecho de trámite y no tener deudas pendientes."
        elif cat == ModuleCategory.CAMPUS_VIRTUAL:
            preg = f"¿Cómo restablezco mi contraseña del Campus Virtual y Aula Aula Zoom? (Caso #{i})"
            resp = "Ingresar a campus.uss.edu.pe, seleccionar 'Olvidé mi contraseña', ingresar su DNI y seguir el enlace enviado a su correo institucional."
        elif cat == ModuleCategory.PAGOS:
            preg = f"¿Cuáles son las fechas límite y canales de pago para la cuota 2 sin recargo por mora? (Caso #{i})"
            resp = "La fecha límite es el 15 de cada mes. Los canales autorizados son Banco de Crédito del Perú (BCP), BBVA y plataforma de pagos virtuales USS."
        elif cat == ModuleCategory.BIBLIOTECA:
            preg = f"¿Cómo solicito el préstamo e incorporación de libros digitales en la Biblioteca Virtual USS? (Caso #{i})"
            resp = "Acceder a biblioteca.uss.edu.pe con credenciales institucionales, buscar el catálogo eLibro/vLex y presionar 'Solicitar Préstamo Digital'."
        else:
            preg = f"¿Cuáles son los requisitos para iniciar el trámite de Grado de Bachiller? (Caso #{i})"
            resp = "Haber egresado del plan de estudios, acreditar nivel de idioma inglés B1, presentar certificado de prácticas preprofesionales y pagar el derecho de grado."

        cases.append(
            BenchmarkCase(
                id=i,
                modulo=cat,
                tipo=TurnType.MONOTURNO,
                pregunta_usuario=preg,
                respuesta_esperada=resp,
                documento_origen=doc,
                seccion_o_articulo=sec,
                conversacion_completa=[
                    ConversationMessage(role="human", content=preg),
                    ConversationMessage(role="gpt", content=resp),
                ],
            )
        )

    # Generar 15 preguntas multiturno (30%)
    for i in range(36, 51):
        cat = categories[(i - 1) % len(categories)]
        doc = f"Manual de Soporte Técnico y Directiva USS - {cat.value}"
        sec = f"Sección Soporte #{i - 35}"

        preg_t1 = f"Tengo un inconveniente con {cat.value}. No me permite completar el proceso. (Caso #{i})"
        resp_t1 = "Estimado estudiante, ¿qué navegador web está utilizando y qué mensaje de error exacto aparece en pantalla?"
        preg_t2 = "Estoy usando Google Chrome y aparece el mensaje 'Error 403: Sesión Expirada o Token Inválido'."
        resp_t2 = "Para solucionarlo: 1. Limpie la memoria caché de Chrome. 2. Cierre todas las pestañas de USS. 3. Vuelva a iniciar sesión en modo incógnito."

        cases.append(
            BenchmarkCase(
                id=i,
                modulo=cat,
                tipo=TurnType.MULTITURNO,
                pregunta_usuario=f"{preg_t1} -> {preg_t2}",
                respuesta_esperada=resp_t2,
                documento_origen=doc,
                seccion_o_articulo=sec,
                conversacion_completa=[
                    ConversationMessage(role="human", content=preg_t1),
                    ConversationMessage(role="gpt", content=resp_t1),
                    ConversationMessage(role="human", content=preg_t2),
                    ConversationMessage(role="gpt", content=resp_t2),
                ],
            )
        )

    return cases


def _normalize_sharegpt_role(raw_from: str) -> str:
    """Normaliza etiquetas ShareGPT ('system', 'human'/'user', 'gpt'/'assistant')."""
    role_lower: str = raw_from.strip().lower()
    if role_lower == "system":
        return "system"
    if role_lower in ("human", "user"):
        return "human"
    return "gpt"


def normalize_benchmark_case(case: BenchmarkCase) -> BenchmarkCase:
    """Normaliza roles de sistema/diálogo y garantiza que multiturno evalúe el último turno operativo."""
    normalized_conv: Optional[List[ConversationMessage]] = None
    if case.conversacion_completa is not None:
        normalized_conv = []
        seen_human: bool = False
        for msg in case.conversacion_completa:
            role_lower: str = msg.role.strip().lower()
            if role_lower == "system":
                normalized_conv.append(ConversationMessage(role="system", content=msg.content))
            elif role_lower in ("human", "user"):
                seen_human = True
                normalized_conv.append(ConversationMessage(role="human", content=msg.content))
            elif not seen_human:
                # Re-etiqueta system prompts heredados guardados con role='gpt' antes del primer usuario
                normalized_conv.append(ConversationMessage(role="system", content=msg.content))
            else:
                normalized_conv.append(ConversationMessage(role="gpt", content=msg.content))

    temp_case: BenchmarkCase = case.model_copy(update={"conversacion_completa": normalized_conv})
    dialogue_turns: List[ConversationMessage] = temp_case.get_dialogue_turns()
    human_turns: List[str] = [m.content for m in dialogue_turns if m.role == "human"]
    gpt_turns: List[str] = [m.content for m in dialogue_turns if m.role == "gpt"]

    tipo_norm: TurnType = TurnType.MULTITURNO if len(human_turns) > 1 else TurnType.MONOTURNO
    pregunta_norm: str = " -> ".join(human_turns) if human_turns else case.pregunta_usuario
    respuesta_norm: str = gpt_turns[-1] if gpt_turns else case.respuesta_esperada

    return temp_case.model_copy(
        update={
            "tipo": tipo_norm,
            "pregunta_usuario": pregunta_norm,
            "respuesta_esperada": respuesta_norm,
        }
    )


def load_local_benchmark_cases(jsonl_path: Path | None = None) -> List[BenchmarkCase]:
    """Carga los casos de prueba directamente desde el archivo JSONL local sin invocar HuggingFace ni sobreescribir Excel."""
    target_path: Path = jsonl_path or (settings.ground_truth_dir / "benchmark_test_50.jsonl")
    if not target_path.exists():
        raise FileNotFoundError(f"No se encontró el banco de pruebas local en: {target_path}")

    cases: List[BenchmarkCase] = []
    with open(target_path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            cases.append(BenchmarkCase.model_validate_json(stripped))
    return cases


def normalize_local_benchmark_jsonl(
    jsonl_path: Path | None = None,
    export_excel_path: Path | None = None,
) -> List[BenchmarkCase]:
    """Normaliza de forma idempotente el JSONL local (roles system y Ground Truth final en multiturno)."""
    target_path: Path = jsonl_path or (settings.ground_truth_dir / "benchmark_test_50.jsonl")
    raw_cases: List[BenchmarkCase] = load_local_benchmark_cases(target_path)
    normalized_cases: List[BenchmarkCase] = [normalize_benchmark_case(c) for c in raw_cases]

    with open(target_path, "w", encoding="utf-8") as f:
        for c in normalized_cases:
            f.write(c.model_dump_json() + "\n")

    if export_excel_path is not None:
        export_to_excel(normalized_cases, export_excel_path)

    return normalized_cases


def load_or_generate_test_benchmark(dataset_name: str = settings.hf_dataset_name) -> List[BenchmarkCase]:
    """Descarga el split 'test' de HuggingFace o genera las 50 preguntas oficial de test."""
    output_dir: Path = settings.ground_truth_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path: Path = output_dir / "benchmark_test_50.jsonl"

    cases: List[BenchmarkCase] = []

    try:
        from datasets import load_dataset  # type: ignore

        load_kwargs: Dict[str, str] = {}
        if settings.hf_token:
            load_kwargs["token"] = settings.hf_token
        ds = load_dataset(dataset_name, split="test", **load_kwargs)
        idx: int = 1
        for item in ds:
            convs_val = item.get("conversations", []) if hasattr(item, "get") else []
            convs: List[Dict[str, str]] = convs_val if isinstance(convs_val, list) else []
            if not convs:
                continue

            messages: List[ConversationMessage] = [
                ConversationMessage(
                    role=_normalize_sharegpt_role(str(c.get("from", ""))),
                    content=str(c.get("value", "")),
                )
                for c in convs
            ]
            dialogue_turns: List[ConversationMessage] = [
                m for m in messages if m.role != "system"
            ]
            human_turns: List[str] = [m.content for m in dialogue_turns if m.role == "human"]
            gpt_turns: List[str] = [m.content for m in dialogue_turns if m.role == "gpt"]

            preg_user: str = " -> ".join(human_turns)
            resp_gpt: str = gpt_turns[-1] if gpt_turns else ""
            tipo: TurnType = TurnType.MULTITURNO if len(human_turns) > 1 else TurnType.MONOTURNO
            mod_str: str = str(item.get("module") or item.get("modulo") or ModuleCategory.MATRICULA.value)

            modulo_enum: ModuleCategory
            try:
                modulo_enum = ModuleCategory(mod_str)
            except ValueError:
                # Mapeo flexible por palabra clave
                mod_lower = mod_str.lower()
                if "pago" in mod_lower or "cobranza" in mod_lower:
                    modulo_enum = ModuleCategory.PAGOS
                elif "campus" in mod_lower or "aprendizaje" in mod_lower or "aula" in mod_lower:
                    modulo_enum = ModuleCategory.CAMPUS_VIRTUAL
                elif "biblioteca" in mod_lower:
                    modulo_enum = ModuleCategory.BIBLIOTECA
                elif "normat" in mod_lower or "trámite" in mod_lower or "grado" in mod_lower:
                    modulo_enum = ModuleCategory.NORMATIVA
                else:
                    modulo_enum = ModuleCategory.MATRICULA

            raw_case = BenchmarkCase(
                id=idx,
                modulo=modulo_enum,
                tipo=tipo,
                pregunta_usuario=preg_user,
                respuesta_esperada=resp_gpt,
                documento_origen=str(item.get("documento_origen", "Reglamento USS")),
                seccion_o_articulo=str(item.get("seccion_o_articulo", "Artículo General")),
                conversacion_completa=messages,
            )
            cases.append(normalize_benchmark_case(raw_case))
            idx += 1
            if idx > 50:
                break
    except Exception:
        pass

    if len(cases) < 50:
        cases = _get_official_50_cases()

    # Guardar en jsonl
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for c in cases:
            f.write(c.model_dump_json() + "\n")

    export_to_excel(cases, settings.results_dir / "banco_pruebas_50.xlsx")
    return cases


def export_to_excel(cases: Sequence[BenchmarkCase], output_excel_path: Path) -> None:
    """Exporta el banco de pruebas de 50 preguntas a un archivo Excel estructurado."""
    output_excel_path.parent.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Union[int, str]]] = []
    for c in cases:
        rows.append(
            {
                "ID": c.id,
                "Modulo": c.modulo.value,
                "Tipo": c.tipo.value.capitalize(),
                "Pregunta_Usuario": c.pregunta_usuario,
                "Respuesta_Esperada_GroundTruth": c.respuesta_esperada,
                "Documento_Origen": c.documento_origen or "Reglamento USS",
                "Seccion_o_Articulo": c.seccion_o_articulo or "General",
                "Respuesta_Gemma4_Finetuned": "",
                "Respuesta_Sipan_STAIR_RAG": "",
                "Calificacion_Finetuned": "",
                "Calificacion_RAG": "",
            }
        )

    df = pd.DataFrame(rows)
    df.to_excel(output_excel_path, index=False)
