import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
from rich.console import Console

from sipangpt_eval.clients.base import BaseLLMClient
from sipangpt_eval.config import settings
from sipangpt_eval.schemas.benchmark import BenchmarkCase, TurnType
from sipangpt_eval.schemas.inference import InferenceOutput

console = Console()


class BenchmarkRunner:
    """Orquestador de inferencia sobre el banco de casos de prueba con soporte de checkpoints."""

    def __init__(
        self,
        gemma_client: BaseLLMClient,
        rag_client: BaseLLMClient,
        results_dir: Path = settings.results_dir,
        inter_case_delay_s: float = 2.5,
    ) -> None:
        self.gemma_client: BaseLLMClient = gemma_client
        self.rag_client: BaseLLMClient = rag_client
        self.results_dir: Path = results_dir
        self.inter_case_delay_s: float = max(0.0, inter_case_delay_s)
        self.results_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def load_saved_outputs(results_dir: Path) -> Tuple[List[InferenceOutput], List[InferenceOutput]]:
        """Carga los JSON de inferencia guardados en disco sin ejecutar inferencia adicional."""
        path_gemma: Path = results_dir / "run_gemma4_finetuned.json"
        path_rag: Path = results_dir / "run_sipan_stair_rag.json"

        if not path_gemma.exists():
            raise FileNotFoundError(f"No se encontró el archivo de inferencia Fine-Tuned en: {path_gemma}")
        if not path_rag.exists():
            raise FileNotFoundError(f"No se encontró el archivo de inferencia RAG en: {path_rag}")

        with open(path_gemma, "r", encoding="utf-8") as f_gemma:
            raw_gemma = json.load(f_gemma)
        if not isinstance(raw_gemma, list):
            raise ValueError(f"El archivo {path_gemma} debe contener una lista JSON de respuestas.")

        with open(path_rag, "r", encoding="utf-8") as f_rag:
            raw_rag = json.load(f_rag)
        if not isinstance(raw_rag, list):
            raise ValueError(f"El archivo {path_rag} debe contener una lista JSON de respuestas.")

        gemma_outputs: List[InferenceOutput] = [
            InferenceOutput.model_validate(item) for item in raw_gemma
        ]
        rag_outputs: List[InferenceOutput] = [
            InferenceOutput.model_validate(item) for item in raw_rag
        ]
        return gemma_outputs, rag_outputs

    def _save_checkpoint(
        self,
        path_gemma: Path,
        path_rag: Path,
        gemma_outputs: List[InferenceOutput],
        rag_outputs: List[InferenceOutput],
        save_gemma: bool = True,
    ) -> None:
        """Persiste los resultados de inferencia tras cada caso procesado."""
        if save_gemma:
            with open(path_gemma, "w", encoding="utf-8") as f:
                json.dump([out.model_dump() for out in gemma_outputs], f, indent=2, ensure_ascii=False)

        with open(path_rag, "w", encoding="utf-8") as f:
            json.dump([out.model_dump() for out in rag_outputs], f, indent=2, ensure_ascii=False)

    def run_benchmark(
        self,
        cases: Sequence[BenchmarkCase],
        resume: bool = True,
        only_rag: bool = False,
        refresh_multiturno: bool = False,
        save_checkpoints: bool = True,
        allow_missing_gemma: bool = False,
    ) -> Tuple[List[InferenceOutput], List[InferenceOutput]]:
        """Ejecuta inferencia con persistencia continua, pausa anti-rate-limit y reutilización de checkpoints."""
        path_gemma: Path = self.results_dir / "run_gemma4_finetuned.json"
        path_rag: Path = self.results_dir / "run_sipan_stair_rag.json"

        cached_gemma: Dict[int, InferenceOutput] = {}
        cached_rag: Dict[int, InferenceOutput] = {}

        if (resume or only_rag) and path_gemma.exists():
            try:
                with open(path_gemma, "r", encoding="utf-8") as f:
                    data_gemma = json.load(f)
                    if isinstance(data_gemma, list):
                        for idx_c, item in enumerate(data_gemma):
                            out = InferenceOutput.model_validate(item)
                            case_id = cases[idx_c].id if idx_c < len(cases) else idx_c + 1
                            cached_gemma[case_id] = out
            except Exception:
                pass

        if resume and path_rag.exists():
            try:
                with open(path_rag, "r", encoding="utf-8") as f:
                    data_rag = json.load(f)
                    if isinstance(data_rag, list):
                        for idx_c, item in enumerate(data_rag):
                            out = InferenceOutput.model_validate(item)
                            case_id = cases[idx_c].id if idx_c < len(cases) else idx_c + 1
                            cached_rag[case_id] = out
            except Exception:
                pass

        if refresh_multiturno:
            for case in cases:
                if case.tipo == TurnType.MULTITURNO:
                    cached_rag.pop(case.id, None)
                    if not only_rag:
                        cached_gemma.pop(case.id, None)

        gemma_outputs: List[InferenceOutput] = []
        rag_outputs: List[InferenceOutput] = []
        total_cases: int = len(cases)

        mode_label: str = "solo RAG" if only_rag else "Gemma-4 + RAG"
        console.print(
            f"[bold yellow]Iniciando inferencia ({mode_label} | Total: {total_cases} preguntas de prueba)...[/bold yellow]"
        )

        from concurrent.futures import ThreadPoolExecutor

        for idx, case in enumerate(cases, 1):
            out_gemma: Optional[InferenceOutput] = cached_gemma.get(case.id)
            out_rag: Optional[InferenceOutput] = cached_rag.get(case.id)

            if only_rag and out_gemma is None:
                if save_checkpoints and not allow_missing_gemma:
                    raise FileNotFoundError(
                        f"No existe respuesta persistida de Gemma-4 para el caso #{case.id} en {path_gemma}. "
                        "Asegúrate de tener run_gemma4_finetuned.json completo antes de usar only_rag=True."
                    )
                out_gemma = InferenceOutput(
                    modelo_nombre="Gemma-4-Placeholder",
                    respuesta_generada="[Omitido en ejecución solo-RAG]",
                    tiempo_total_ms=0.0,
                    tiempo_busqueda_ms=0.0,
                    tiempo_generacion_ms=0.0,
                    tokens_totales=0,
                    citas=[],
                )

            is_from_cache: bool = False
            if out_gemma is not None and out_rag is not None:
                is_from_cache = True
            elif only_rag:
                out_rag = self.rag_client.query(case)
            else:
                with ThreadPoolExecutor(max_workers=2) as executor:
                    fut_g = executor.submit(self.gemma_client.query, case) if out_gemma is None else None
                    fut_r = executor.submit(self.rag_client.query, case) if out_rag is None else None
                    if fut_g is not None:
                        out_gemma = fut_g.result()
                    if fut_r is not None:
                        out_rag = fut_r.result()

            assert out_gemma is not None
            assert out_rag is not None
            gemma_outputs.append(out_gemma)
            rag_outputs.append(out_rag)

            if save_checkpoints:
                self._save_checkpoint(
                    path_gemma,
                    path_rag,
                    gemma_outputs,
                    rag_outputs,
                    save_gemma=not (only_rag and allow_missing_gemma and not path_gemma.exists()),
                )

            status_tag = "[blue][REUTILIZADO][/blue]" if is_from_cache else "[bold green][PROCESADO][/bold green]"
            console.print(
                f"{status_tag} [bold green][{idx}/{total_cases}][/bold green] Caso #{case.id} ({case.tipo.value}) "
                f"[{case.modulo.value}] | "
                f"Gemma-4: [magenta]{out_gemma.tiempo_total_ms:.0f}ms[/magenta] | "
                f"RAG: [cyan]{out_rag.tiempo_total_ms:.0f}ms[/cyan] "
                f"(Search: {out_rag.tiempo_busqueda_ms:.0f}ms | Chars: {len(out_rag.respuesta_generada)} | Citas: {len(out_rag.citas)})"
            )

            if not is_from_cache and idx < total_cases and self.inter_case_delay_s > 0.0:
                time.sleep(self.inter_case_delay_s)

        return gemma_outputs, rag_outputs


class SingleModelRunner:
    """Orquestador de inferencia para un solo modelo (ej. corrida de ablación Zero-Shot) con checkpoints."""

    def __init__(
        self,
        client: BaseLLMClient,
        results_dir: Path = settings.results_dir,
        output_filename: str = "run_gemini_zeroshot.json",
        inter_case_delay_s: float = 1.5,
    ) -> None:
        self.client: BaseLLMClient = client
        self.results_dir: Path = results_dir
        self.output_filename: str = output_filename
        self.inter_case_delay_s: float = max(0.0, inter_case_delay_s)
        self.results_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def load_saved_output(output_path: Path) -> List[InferenceOutput]:
        """Carga el archivo JSON de inferencia de un único modelo desde disco."""
        if not output_path.exists():
            raise FileNotFoundError(
                f"No se encontró el archivo de inferencia del modelo en: {output_path}"
            )
        with open(output_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        if not isinstance(raw_data, list):
            raise ValueError(
                f"El archivo {output_path} debe contener una lista JSON de respuestas."
            )
        return [InferenceOutput.model_validate(item) for item in raw_data]

    @staticmethod
    def _save_checkpoint(output_path: Path, outputs: List[InferenceOutput]) -> None:
        """Persiste en disco las respuestas acumuladas tras cada caso procesado."""
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump([out.model_dump() for out in outputs], f, indent=2, ensure_ascii=False)

    def run(
        self,
        cases: Sequence[BenchmarkCase],
        resume: bool = True,
        save_checkpoints: bool = True,
    ) -> List[InferenceOutput]:
        """Ejecuta inferencia de un solo brazo con checkpointing inmediato por caso."""
        output_path: Path = self.results_dir / self.output_filename
        cached_outputs: Dict[int, InferenceOutput] = {}

        if resume and output_path.exists():
            try:
                loaded_list: List[InferenceOutput] = self.load_saved_output(output_path)
                for idx_c, item in enumerate(loaded_list):
                    case_id: int = cases[idx_c].id if idx_c < len(cases) else idx_c + 1
                    cached_outputs[case_id] = item
            except Exception:
                pass

        outputs: List[InferenceOutput] = []
        total_cases: int = len(cases)
        model_label: str = str(getattr(self.client, "display_model_name", getattr(self.client, "model_name", "Modelo")))
        console.print(
            f"[bold yellow]Iniciando inferencia individual ({model_label} | Total: {total_cases} casos)...[/bold yellow]"
        )

        for idx, case in enumerate(cases, 1):
            cached_out: Optional[InferenceOutput] = cached_outputs.get(case.id)
            is_from_cache: bool = cached_out is not None
            out: InferenceOutput = cached_out if cached_out is not None else self.client.query(case)

            outputs.append(out)
            if save_checkpoints:
                self._save_checkpoint(output_path, outputs)

            status_tag: str = (
                "[blue][REUTILIZADO][/blue]"
                if is_from_cache
                else "[bold green][PROCESADO][/bold green]"
            )
            console.print(
                f"{status_tag} [bold green][{idx}/{total_cases}][/bold green] Caso #{case.id} "
                f"({case.tipo.value}) [{case.modulo.value}] | "
                f"{out.modelo_nombre}: [cyan]{out.tiempo_total_ms:.0f}ms[/cyan] "
                f"(Chars: {len(out.respuesta_generada)} | Tokens: {out.tokens_totales or 0})"
            )

            if not is_from_cache and idx < total_cases and self.inter_case_delay_s > 0.0:
                time.sleep(self.inter_case_delay_s)

        return outputs
