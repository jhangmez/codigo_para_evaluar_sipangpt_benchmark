import shutil
import sys
from pathlib import Path
from typing import Annotated, Dict, List, Optional, Tuple
from rich.console import Console
from rich.table import Table
import typer

if sys.platform == "win32":
    try:
        if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if sys.stderr is not None and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from sipangpt_eval.clients.gemini_zeroshot import GeminiZeroShotClient
from sipangpt_eval.clients.local_gemma import LocalGemmaClient
from sipangpt_eval.clients.sipan_rag import SipanRAGClient
from sipangpt_eval.config import settings
from sipangpt_eval.core.runner import BenchmarkRunner, SingleModelRunner
from sipangpt_eval.core.scorer import BenchmarkScorer
from sipangpt_eval.core.openai_scorer import (
    OpenAIBenchmarkScorer,
    compute_inter_judge_agreement,
    load_verdict_map,
)
from sipangpt_eval.core.jev_scorer import JevScorer
from sipangpt_eval.extraction.hf_loader import (
    load_local_benchmark_cases,
    load_or_generate_test_benchmark,
)
from sipangpt_eval.reporting.charts import (
    generate_ablation_reports_and_charts,
    generate_all_reports_and_charts,
)
from sipangpt_eval.reporting.excel_generator import (
    generate_ablation_excel,
    generate_comparative_excel,
    generate_jev_comparative_excel,
)
from sipangpt_eval.schemas.benchmark import BenchmarkCase
from sipangpt_eval.schemas.evaluation import (
    AblationEvaluatedCase,
    AblationSummaryMetrics,
    BenchmarkSummaryMetrics,
    EvaluatedPair,
    JevSummaryMetrics,
    ScoreCategory,
)
from sipangpt_eval.schemas.inference import InferenceOutput

app = typer.Typer(
    name="codigo-para-evaluar-sipangpt-benchmark",
    help="Suite de Evaluación Comparativa de Rigor Científico: Gemma-4 Fine-Tuned vs Sipán-STAIR RAG",
)
console = Console(legacy_windows=False) if sys.platform == "win32" else Console()


def _resolve_benchmark_cases(benchmark_file: str = "") -> List[BenchmarkCase]:
    """Carga el banco de casos indicado o usa benchmark_test_50.jsonl por defecto."""
    if benchmark_file:
        target_path: Path = Path(benchmark_file)
        if not target_path.is_absolute() and not target_path.exists():
            candidate: Path = settings.ground_truth_dir / benchmark_file
            if candidate.exists():
                target_path = candidate
        return load_local_benchmark_cases(target_path)

    local_jsonl: Path = settings.ground_truth_dir / "benchmark_test_50.jsonl"
    return (
        load_local_benchmark_cases(local_jsonl)
        if local_jsonl.exists()
        else load_or_generate_test_benchmark()
    )


@app.command()
def extract() -> None:
    """Extrae y genera el conjunto de prueba oficial de 50 preguntas (Ground Truth)."""
    console.print("[bold blue]Descargando / Extrayendo 50 preguntas de prueba...[/bold blue]")
    cases: List[BenchmarkCase] = load_or_generate_test_benchmark()
    console.print(
        f"[bold green][OK] Exitosamente extraídas {len(cases)} preguntas de prueba.[/bold green]"
    )
    console.print(f"-> Guardado en: {settings.ground_truth_dir / 'benchmark_test_50.jsonl'}")
    console.print(f"-> Excel generado: {settings.results_dir / 'banco_pruebas_50.xlsx'}")


@app.command()
def run(
    limit: Annotated[
        Optional[int],
        typer.Option(help="Limita el número de preguntas a ejecutar (ej. 3 para prueba rápida)"),
    ] = None,
    only_rag: Annotated[
        bool,
        typer.Option(help="Ejecuta inferencia únicamente en Sipán-STAIR RAG reutilizando Gemma-4 persistido"),
    ] = False,
    fresh_rag: Annotated[
        bool,
        typer.Option(help="Ignora caché previo de RAG para forzar nuevas consultas"),
    ] = False,
    refresh_multiturno: Annotated[
        bool,
        typer.Option(help="Re-ejecuta únicamente los casos multiturno preservando el caché monoturno"),
    ] = False,
    delay: Annotated[
        float,
        typer.Option(help="Pausa en segundos entre consultas reales para evitar 429"),
    ] = 2.5,
    no_save: Annotated[
        bool,
        typer.Option(help="Ejecuta prueba sin sobreescribir los JSON de data/results"),
    ] = False,
    output_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio destino en data/results/ (ej. 'tanda_6' o '' para raíz)"),
    ] = "",
    benchmark_file: Annotated[
        str,
        typer.Option(help="Ruta opcional a JSONL alternativo (ej. 'data/ground_truth/benchmark_heldout_25.jsonl')"),
    ] = "",
    allow_missing_gemma: Annotated[
        bool,
        typer.Option(help="Permite ejecutar --only-rag sin requerir run_gemma4_finetuned.json previo"),
    ] = False,
) -> Tuple[List[InferenceOutput], List[InferenceOutput]]:
    """Ejecuta inferencia en Gemma-4 Fine-Tuned y/o Sipán-STAIR RAG."""
    cases: List[BenchmarkCase] = _resolve_benchmark_cases(benchmark_file)
    if limit is not None:
        cases = cases[: max(1, limit)]

    gemma_client = LocalGemmaClient(
        api_url=settings.gemma_api_url, model_name=settings.gemma_model_name
    )
    rag_client = SipanRAGClient(
        api_url=settings.sipan_rag_api_url,
        api_key=settings.sipan_rag_api_key,
        api_token=settings.sipan_rag_api_token,
        cookie=settings.sipan_rag_cookie,
    )

    target_results_dir: Path = settings.results_dir / output_dir if output_dir else settings.results_dir

    runner = BenchmarkRunner(
        gemma_client=gemma_client,
        rag_client=rag_client,
        results_dir=target_results_dir,
        inter_case_delay_s=delay,
    )

    save_checkpoints: bool = not no_save
    if no_save:
        console.print("[bold cyan]Modo prueba (--no-save): no se modificarán los JSON en data/results.[/bold cyan]")

    console.print("[bold yellow]Iniciando ejecución de inferencia...[/bold yellow]")
    outs_ft, outs_rag = runner.run_benchmark(
        cases,
        resume=not fresh_rag,
        only_rag=only_rag,
        refresh_multiturno=refresh_multiturno,
        save_checkpoints=save_checkpoints,
        allow_missing_gemma=allow_missing_gemma,
    )
    console.print("[bold green][OK] Inferencia completada con éxito.[/bold green]")
    if save_checkpoints:
        if not (only_rag and allow_missing_gemma and not (target_results_dir / "run_gemma4_finetuned.json").exists()):
            console.print(f"-> Outputs Gemma-4: {target_results_dir / 'run_gemma4_finetuned.json'}")
        console.print(f"-> Outputs RAG: {target_results_dir / 'run_sipan_stair_rag.json'}")
    return outs_ft, outs_rag


@app.command()
def evaluate() -> Tuple[List[EvaluatedPair], BenchmarkSummaryMetrics]:
    """Evalúa los resultados de inferencia, califica (C/P/I) y genera la matriz Excel."""
    local_jsonl: Path = settings.ground_truth_dir / "benchmark_test_50.jsonl"
    cases: List[BenchmarkCase] = (
        load_local_benchmark_cases(local_jsonl)
        if local_jsonl.exists()
        else load_or_generate_test_benchmark()
    )

    gemma_client = LocalGemmaClient(
        api_url=settings.gemma_api_url, model_name=settings.gemma_model_name
    )
    rag_client = SipanRAGClient(
        api_url=settings.sipan_rag_api_url,
        api_key=settings.sipan_rag_api_key,
        api_token=settings.sipan_rag_api_token,
        cookie=settings.sipan_rag_cookie,
    )
    runner = BenchmarkRunner(
        gemma_client=gemma_client, rag_client=rag_client, results_dir=settings.results_dir
    )

    outs_ft, outs_rag = runner.run_benchmark(cases)

    scorer = BenchmarkScorer()
    pairs, metrics = scorer.evaluate_all(cases, outs_ft, outs_rag)

    excel_path: Path = settings.results_dir / "matriz_comparativa_final.xlsx"
    generate_comparative_excel(pairs, metrics, excel_path)

    # Imprimir tabla resumida en consola
    table = Table(title="Resumen General de Métricas del Benchmark")
    table.add_column("Métrica", style="cyan", no_wrap=True)
    table.add_column("Gemma-4 Fine-Tuned", style="magenta")
    table.add_column("Sipán-STAIR (RAG)", style="green")

    table.add_row("Total Preguntas Evaluadas", str(metrics.total_preguntas), str(metrics.total_preguntas))
    table.add_row("Exactitud Global (%)", f"{metrics.exactitud_finetuned_pct:.2f}%", f"{metrics.exactitud_rag_pct:.2f}%")
    table.add_row("Total Alucinaciones (Conteo I)", str(metrics.alucinaciones_finetuned_count), str(metrics.alucinaciones_rag_count))
    table.add_row("Latencia Media (ms)", f"{metrics.latencia_media_finetuned_ms:.2f} ms", f"{metrics.latencia_media_rag_ms:.2f} ms")

    console.print(table)
    console.print(f"[bold green][OK] Matriz Excel generada:[/bold green] {excel_path}")
    return pairs, metrics


@app.command(name="evaluate-jev")
def evaluate_jev() -> Tuple[List[EvaluatedPair], JevSummaryMetrics]:
    """Evalúa los resultados de inferencia utilizando TypeSafe AI Jev (System One) vía Vercel AI Gateway."""
    local_jsonl: Path = settings.ground_truth_dir / "benchmark_test_50.jsonl"
    cases: List[BenchmarkCase] = (
        load_local_benchmark_cases(local_jsonl)
        if local_jsonl.exists()
        else load_or_generate_test_benchmark()
    )

    gemma_client = LocalGemmaClient(
        api_url=settings.gemma_api_url, model_name=settings.gemma_model_name
    )
    rag_client = SipanRAGClient(
        api_url=settings.sipan_rag_api_url,
        api_key=settings.sipan_rag_api_key,
        api_token=settings.sipan_rag_api_token,
        cookie=settings.sipan_rag_cookie,
    )
    runner = BenchmarkRunner(
        gemma_client=gemma_client, rag_client=rag_client, results_dir=settings.results_dir
    )

    outs_ft, outs_rag = runner.run_benchmark(cases)

    jev_scorer = JevScorer()
    pairs, j_metrics = jev_scorer.evaluate_all(cases, outs_ft, outs_rag)

    excel_path: Path = settings.results_dir / "matriz_evaluacion_jev.xlsx"
    generate_jev_comparative_excel(pairs, j_metrics, excel_path)

    # Imprimir tabla resumida en consola
    table = Table(title="Evaluación Jev (TypeSafe AI System One)")
    table.add_column("Métrica", style="cyan", no_wrap=True)
    table.add_column("Gemma-4 Fine-Tuned", style="magenta")
    table.add_column("Sipán-STAIR (RAG)", style="green")

    table.add_row("Total Preguntas Evaluadas", str(j_metrics.total_preguntas), str(j_metrics.total_preguntas))
    table.add_row("Exactitud Global Jev (%)", f"{j_metrics.exactitud_finetuned_pct:.2f}%", f"{j_metrics.exactitud_rag_pct:.2f}%")
    table.add_row("Alucinaciones Detectadas (Jev)", str(j_metrics.alucinaciones_finetuned_count), str(j_metrics.alucinaciones_rag_count))
    table.add_row("Calidad Técnica Media (0-3)", f"{j_metrics.promedio_calidad_finetuned:.2f}", f"{j_metrics.promedio_calidad_rag:.2f}")
    table.add_row("Latencia Media de Evaluación (ms)", f"{j_metrics.latencia_media_ms:.2f} ms", f"{j_metrics.latencia_media_ms:.2f} ms")

    console.print(table)
    console.print(f"[bold green][OK] Matriz Excel Jev generada:[/bold green] {excel_path}")
    return pairs, j_metrics


@app.command(name="evaluate-openai")
def evaluate_openai(
    source_dir: str = typer.Option(
        "tanda_4",
        help="Subdirectorio origen en data/results/ con los JSON de inferencia a recalificar (sin re-inferencia)",
    ),
    output_dir: str = typer.Option(
        "tanda_5",
        help="Subdirectorio destino para guardar resultados, gráficos y tablas de la recalificación",
    ),
    benchmark_file: str = typer.Option(
        "",
        help="Ruta opcional a JSONL alternativo",
    ),
) -> Tuple[List[EvaluatedPair], BenchmarkSummaryMetrics]:
    """Recalifica salidas de inferencia existentes con juez independiente OpenAI/Azure (evaluación ciega sin re-inferencia)."""
    src_res_dir: Path = settings.results_dir / source_dir if source_dir else settings.results_dir
    sub_res_dir: Path = settings.results_dir / output_dir if output_dir else settings.results_dir
    sub_res_dir.mkdir(parents=True, exist_ok=True)

    console.print(
        f"[bold blue]Cargando banco local y salidas persistidas desde '{src_res_dir}' (sin re-inferencia)...[/bold blue]"
    )
    cases: List[BenchmarkCase] = _resolve_benchmark_cases(benchmark_file)
    outs_ft, outs_rag = BenchmarkRunner.load_saved_outputs(src_res_dir)

    if sub_res_dir != src_res_dir:
        for fname in [
            "run_gemma4_finetuned.json",
            "run_sipan_stair_rag.json",
            "banco_pruebas_50.xlsx",
        ]:
            src_file: Path = src_res_dir / fname
            if src_file.exists():
                shutil.copy2(src_file, sub_res_dir / fname)

    scorer = OpenAIBenchmarkScorer()
    console.print(
        f"[bold yellow]Iniciando recalificación ciega con Juez Independiente '{scorer.model_name}'...[/bold yellow]"
    )
    cache_path: Path = sub_res_dir / "judge_evaluations_cache.json"
    pairs, metrics = scorer.evaluate_all(
        cases,
        outs_ft,
        outs_rag,
        cache_file_path=cache_path,
    )

    excel_path: Path = sub_res_dir / "matriz_comparativa_final.xlsx"
    generate_comparative_excel(pairs, metrics, output_path=excel_path)

    if sub_res_dir != settings.results_dir:
        for fname in ["judge_evaluations_cache.json", "matriz_comparativa_final.xlsx"]:
            target_copy: Path = sub_res_dir / fname
            if target_copy.exists():
                shutil.copy2(target_copy, settings.results_dir / fname)

    sub_fig_dir: Path = settings.figures_dir / output_dir if output_dir else settings.figures_dir
    sub_tab_dir: Path = settings.tables_dir / output_dir if output_dir else settings.tables_dir
    sub_fig_dir.mkdir(parents=True, exist_ok=True)
    sub_tab_dir.mkdir(parents=True, exist_ok=True)

    acc_path: Path = sub_fig_dir / "curva_exactitud_comparada.png"
    lat_path: Path = sub_fig_dir / "latencia_boxplots.png"
    tab_path: Path = sub_tab_dir / "tabla_exactitud_50_preguntas.md"

    generate_all_reports_and_charts(
        metrics,
        pairs,
        accuracy_path=acc_path,
        latency_path=lat_path,
        table_path=tab_path,
        judge_name=f"{scorer.model_name} (Azure OpenAI)",
        judge_label=(
            f"Juez LLM Independiente {scorer.model_name} "
            "(Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)"
        ),
        judge_short_name=(
            f"Juez LLM Independiente {scorer.model_name} (Evaluación Ciega, Azure OpenAI)"
        ),
    )

    c_ft: int = sum(1 for p in pairs if p.score_finetuned == ScoreCategory.CORRECTA)
    p_ft: int = sum(1 for p in pairs if p.score_finetuned == ScoreCategory.PARCIAL)
    i_ft: int = sum(1 for p in pairs if p.score_finetuned == ScoreCategory.INCORRECTA)
    c_rag: int = sum(1 for p in pairs if p.score_rag == ScoreCategory.CORRECTA)
    p_rag: int = sum(1 for p in pairs if p.score_rag == ScoreCategory.PARCIAL)
    i_rag: int = sum(1 for p in pairs if p.score_rag == ScoreCategory.INCORRECTA)

    table = Table(title=f"Resumen Recalificación Independiente ({scorer.model_name})")
    table.add_column("Métrica", style="cyan", no_wrap=True)
    table.add_column("Gemma-4 Fine-Tuned", style="magenta")
    table.add_column("Sipán-STAIR (RAG)", style="green")

    table.add_row("Total Preguntas Evaluadas", str(metrics.total_preguntas), str(metrics.total_preguntas))
    table.add_row("Desglose C / P / I", f"{c_ft} / {p_ft} / {i_ft}", f"{c_rag} / {p_rag} / {i_rag}")
    table.add_row(
        "Exactitud Global (%)",
        f"{metrics.exactitud_finetuned_pct:.2f}%",
        f"{metrics.exactitud_rag_pct:.2f}%",
    )
    table.add_row(
        "Alucinaciones Detectadas",
        str(metrics.alucinaciones_finetuned_count),
        str(metrics.alucinaciones_rag_count),
    )
    table.add_row(
        "Latencia Media Heredada (ms)",
        f"{metrics.latencia_media_finetuned_ms:.2f} ms",
        f"{metrics.latencia_media_rag_ms:.2f} ms",
    )

    console.print(table)

    ref_cache_path: Path = src_res_dir / "judge_evaluations_cache.json"
    if ref_cache_path.exists():
        ref_verdicts: Dict[str, ScoreCategory] = load_verdict_map(ref_cache_path)
        new_verdicts: Dict[str, ScoreCategory] = load_verdict_map(cache_path)

        ft_ref: Dict[str, ScoreCategory] = {
            k: v for k, v in ref_verdicts.items() if k.endswith("_ft")
        }
        ft_new: Dict[str, ScoreCategory] = {
            k: v for k, v in new_verdicts.items() if k.endswith("_ft")
        }
        rag_ref: Dict[str, ScoreCategory] = {
            k: v for k, v in ref_verdicts.items() if k.endswith("_rag")
        }
        rag_new: Dict[str, ScoreCategory] = {
            k: v for k, v in new_verdicts.items() if k.endswith("_rag")
        }

        m_ft, t_ft, pct_ft_agr, kap_ft = compute_inter_judge_agreement(ft_ref, ft_new)
        m_rag, t_rag, pct_rag_agr, kap_rag = compute_inter_judge_agreement(rag_ref, rag_new)
        m_all, t_all, pct_all_agr, kap_all = compute_inter_judge_agreement(ref_verdicts, new_verdicts)

        agr_table = Table(
            title=f"Concordancia Inter-Juez: {source_dir} (Gemini) vs {output_dir} ({scorer.model_name})"
        )
        agr_table.add_column("Subconjunto", style="cyan")
        agr_table.add_column("Coincidencias", style="yellow")
        agr_table.add_column("Concordancia (%)", style="green")
        agr_table.add_column("Cohen's kappa", style="magenta")

        agr_table.add_row("Gemma-4 Fine-Tuned", f"{m_ft}/{t_ft}", f"{pct_ft_agr:.2f}%", f"{kap_ft:.4f}")
        agr_table.add_row("Sipán-STAIR (RAG)", f"{m_rag}/{t_rag}", f"{pct_rag_agr:.2f}%", f"{kap_rag:.4f}")
        agr_table.add_row("Combinado (FT + RAG)", f"{m_all}/{t_all}", f"{pct_all_agr:.2f}%", f"{kap_all:.4f}")
        console.print(agr_table)

    console.print(f"[bold green][OK] Cache de juez guardado en:[/bold green] {cache_path}")
    console.print(f"[bold green][OK] Matriz Excel generada:[/bold green] {excel_path}")
    console.print(f"[bold green][OK] Gráficos 300 DPI en:[/bold green] {sub_fig_dir}")
    console.print(f"[bold green][OK] Tabla Markdown en:[/bold green] {tab_path}")
    return pairs, metrics


@app.command(name="run-ablation")
def run_ablation(
    limit: Annotated[
        Optional[int],
        typer.Option(help="Limita el número de preguntas a ejecutar (ej. 3 para prueba rápida)"),
    ] = None,
    fresh: Annotated[
        bool,
        typer.Option(help="Ignora caché previo de Zero-Shot para forzar nuevas consultas"),
    ] = False,
    delay: Annotated[
        float,
        typer.Option(help="Pausa en segundos entre consultas reales para evitar 429"),
    ] = 1.5,
    no_save: Annotated[
        bool,
        typer.Option(help="Ejecuta prueba sin sobreescribir run_gemini_zeroshot.json"),
    ] = False,
    output_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio destino en data/results/ (ej. 'ablacion_zeroshot')"),
    ] = "ablacion_zeroshot",
    model: Annotated[
        str,
        typer.Option(help="Modelo Gemini a evaluar en modo Zero-Shot (SIN RAG)"),
    ] = "",
    thinking_level: Annotated[
        str,
        typer.Option(help="Nivel de razonamiento ('minimal', 'low', 'medium', 'high')"),
    ] = "",
    benchmark_file: Annotated[
        str,
        typer.Option(help="Ruta opcional a JSONL alternativo (ej. 'data/ground_truth/benchmark_heldout_25.jsonl')"),
    ] = "",
) -> List[InferenceOutput]:
    """Ejecuta corrida de ablación de control Zero-Shot (modelo base Gemini SIN RAG)."""
    cases: List[BenchmarkCase] = _resolve_benchmark_cases(benchmark_file)
    if limit is not None:
        cases = cases[: max(1, limit)]

    zs_client = GeminiZeroShotClient(
        model_name=model or settings.gemini_zeroshot_model_name,
        thinking_level=thinking_level or settings.gemini_zeroshot_thinking_level,
    )
    target_results_dir: Path = settings.results_dir / output_dir if output_dir else settings.results_dir
    runner = SingleModelRunner(
        client=zs_client,
        results_dir=target_results_dir,
        output_filename="run_gemini_zeroshot.json",
        inter_case_delay_s=delay,
    )

    save_checkpoints: bool = not no_save
    if no_save:
        console.print(
            "[bold cyan]Modo prueba (--no-save): no se modificará run_gemini_zeroshot.json.[/bold cyan]"
        )

    outputs: List[InferenceOutput] = runner.run(
        cases,
        resume=not fresh,
        save_checkpoints=save_checkpoints,
    )
    mean_lat_s: float = (
        sum(o.tiempo_total_ms for o in outputs) / max(1, len(outputs)) / 1000.0
    )
    mean_chars: float = sum(len(o.respuesta_generada) for o in outputs) / max(1, len(outputs))
    console.print(
        f"[bold green][OK] Ablación Zero-Shot completada:[/bold green] {len(outputs)} casos | "
        f"Latencia media: {mean_lat_s:.2f}s | Longitud media: {mean_chars:.1f} chars"
    )
    if save_checkpoints:
        console.print(f"-> Outputs Zero-Shot: {target_results_dir / 'run_gemini_zeroshot.json'}")
    return outputs


@app.command(name="evaluate-ablation")
def evaluate_ablation(
    ablation_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio en data/results/ con run_gemini_zeroshot.json"),
    ] = "ablacion_zeroshot",
    baseline_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio de tanda base para contraste 3-vías (ej. 'tanda_10')"),
    ] = "tanda_10",
    output_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio destino para cache, Excel, figuras y tabla Markdown"),
    ] = "ablacion_zeroshot",
    benchmark_file: Annotated[
        str,
        typer.Option(help="Ruta opcional a JSONL alternativo"),
    ] = "",
) -> Tuple[List[AblationEvaluatedCase], AblationSummaryMetrics]:
    """Evalúa ciegamente la corrida Zero-Shot con OpenAI/Azure y genera el contraste ceteris paribus."""
    src_ablation_dir: Path = settings.results_dir / ablation_dir if ablation_dir else settings.results_dir
    base_dir_path: Optional[Path] = (
        settings.results_dir / baseline_dir if baseline_dir else None
    )
    out_res_dir: Path = settings.results_dir / output_dir if output_dir else settings.results_dir
    out_res_dir.mkdir(parents=True, exist_ok=True)

    cases: List[BenchmarkCase] = _resolve_benchmark_cases(benchmark_file)
    zeroshot_outputs: List[InferenceOutput] = SingleModelRunner.load_saved_output(
        src_ablation_dir / "run_gemini_zeroshot.json"
    )
    modelo_base: str = (
        zeroshot_outputs[0].modelo_nombre.removesuffix("-ZeroShot")
        if zeroshot_outputs
        else settings.gemini_zeroshot_model_name
    )

    scorer = OpenAIBenchmarkScorer()
    console.print(
        f"[bold yellow]Iniciando evaluación ciega de ablación ({modelo_base} Sin RAG) "
        f"con Juez '{scorer.model_name}'...[/bold yellow]"
    )
    cache_path: Path = out_res_dir / "ablation_judge_cache.json"
    evaluated_cases, metrics = scorer.evaluate_single_arm(
        cases=cases,
        candidate_outputs=zeroshot_outputs,
        cache_file_path=cache_path,
        modelo_base=modelo_base,
        cache_key_suffix="zeroshot",
        baseline_dir=base_dir_path,
    )

    excel_path: Path = out_res_dir / "matriz_ablacion_zeroshot.xlsx"
    generate_ablation_excel(evaluated_cases, metrics, output_path=excel_path)

    sub_fig_dir: Path = settings.figures_dir / output_dir if output_dir else settings.figures_dir
    sub_tab_dir: Path = settings.tables_dir / output_dir if output_dir else settings.tables_dir
    sub_fig_dir.mkdir(parents=True, exist_ok=True)
    sub_tab_dir.mkdir(parents=True, exist_ok=True)

    acc_path: Path = sub_fig_dir / "ablacion_exactitud_comparada.png"
    lat_path: Path = sub_fig_dir / "ablacion_latencia_boxplots.png"
    tab_path: Path = sub_tab_dir / "tabla_ablacion_ceteris_paribus.md"

    generate_ablation_reports_and_charts(
        metrics,
        evaluated_cases,
        accuracy_path=acc_path,
        latency_path=lat_path,
        table_path=tab_path,
        judge_name=f"{scorer.model_name} (Azure OpenAI)",
        judge_label=(
            f"Juez LLM Independiente {scorer.model_name} "
            "(Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)"
        ),
    )

    table = Table(title=f"Resumen Control de Ablación Ceteris Paribus ({scorer.model_name})")
    table.add_column("Métrica", style="cyan", no_wrap=True)
    if metrics.exactitud_finetuned_pct is not None and metrics.exactitud_rag_pct is not None:
        table.add_column("Rama A: Gemma-4 FT", style="magenta")
        table.add_column(f"Control: {modelo_base} (Sin RAG)", style="yellow")
        table.add_column("Rama B: Sipán-STAIR RAG", style="green")
        table.add_row(
            "Exactitud Global (%)",
            f"{metrics.exactitud_finetuned_pct:.2f}%",
            f"{metrics.exactitud_zeroshot_pct:.2f}%",
            f"{metrics.exactitud_rag_pct:.2f}%",
        )
        table.add_row(
            "Alucinaciones Explícitas",
            str(metrics.alucinaciones_explicitas_finetuned_count),
            str(metrics.alucinaciones_explicitas_zeroshot_count),
            str(metrics.alucinaciones_explicitas_rag_count),
        )
        table.add_row(
            "Latencia Media (ms)",
            f"{(metrics.latencia_media_finetuned_ms or 0.0):.2f} ms",
            f"{metrics.latencia_media_zeroshot_ms:.2f} ms",
            f"{(metrics.latencia_media_rag_ms or 0.0):.2f} ms",
        )
        console.print(table)
        console.print(
            f"[bold cyan]Aporte neto aislado de Sipán-STAIR sobre {modelo_base}:[/bold cyan] "
            f"{(metrics.ganancia_rag_sobre_mismo_modelo_pp or 0.0):+.2f} pp | "
            f"[bold cyan]Efecto capacidad base sin RAG vs FT:[/bold cyan] "
            f"{(metrics.ganancia_modelo_base_sin_rag_pp or 0.0):+.2f} pp"
        )
    else:
        table.add_column(f"Control: {modelo_base} (Sin RAG)", style="yellow")
        table.add_row("Total Preguntas Evaluadas", str(metrics.total_preguntas))
        table.add_row("Desglose C / P / I", f"{metrics.correctas_zeroshot} / {metrics.parciales_zeroshot} / {metrics.incorrectas_zeroshot}")
        table.add_row("Exactitud Global (%)", f"{metrics.exactitud_zeroshot_pct:.2f}%")
        table.add_row("Alucinaciones Explícitas", str(metrics.alucinaciones_explicitas_zeroshot_count))
        table.add_row("Latencia Media (ms)", f"{metrics.latencia_media_zeroshot_ms:.2f} ms")
        console.print(table)

    console.print(f"[bold green][OK] Cache de ablación guardado en:[/bold green] {cache_path}")
    console.print(f"[bold green][OK] Matriz Excel generada:[/bold green] {excel_path}")
    console.print(f"[bold green][OK] Gráficos 300 DPI en:[/bold green] {sub_fig_dir}")
    console.print(f"[bold green][OK] Tabla Markdown en:[/bold green] {tab_path}")
    return evaluated_cases, metrics


@app.command(name="evaluate-heldout")
def evaluate_heldout(
    benchmark_file: Annotated[
        str,
        typer.Option(help="Ruta al banco Held-Out JSONL"),
    ] = "data/ground_truth/benchmark_heldout_25.jsonl",
    results_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio en data/results/ con las salidas del Held-Out"),
    ] = "heldout_ciego",
    output_dir: Annotated[
        str,
        typer.Option(help="Subdirectorio destino para cache, Excel, figuras y tabla Markdown"),
    ] = "heldout_ciego",
) -> Tuple[List[AblationEvaluatedCase], AblationSummaryMetrics]:
    """Evalúa ciegamente el Held-Out virgen (2 vías: Zero-Shot vs RAG, o 3 vías si existe FT)."""
    res_dir: Path = settings.results_dir / results_dir if results_dir else settings.results_dir
    out_res_dir: Path = settings.results_dir / output_dir if output_dir else settings.results_dir
    out_res_dir.mkdir(parents=True, exist_ok=True)

    cases: List[BenchmarkCase] = _resolve_benchmark_cases(benchmark_file)
    zeroshot_outputs: List[InferenceOutput] = SingleModelRunner.load_saved_output(
        res_dir / "run_gemini_zeroshot.json"
    )
    rag_outputs: List[InferenceOutput] = SingleModelRunner.load_saved_output(
        res_dir / "run_sipan_stair_rag.json"
    )
    ft_path: Path = res_dir / "run_gemma4_finetuned.json"
    gemma_outputs: Optional[List[InferenceOutput]] = (
        SingleModelRunner.load_saved_output(ft_path) if ft_path.exists() else None
    )

    modelo_base: str = (
        zeroshot_outputs[0].modelo_nombre.removesuffix("-ZeroShot")
        if zeroshot_outputs
        else settings.gemini_zeroshot_model_name
    )

    scorer = OpenAIBenchmarkScorer()
    arms_desc: str = "3 vías (FT + Zero-Shot + RAG)" if gemma_outputs is not None else "2 vías (Zero-Shot + RAG)"
    console.print(
        f"[bold yellow]Iniciando evaluación ciega Held-Out [{arms_desc}] "
        f"con Juez '{scorer.model_name}'...[/bold yellow]"
    )
    cache_path: Path = out_res_dir / "heldout_judge_cache.json"
    evaluated_cases, metrics = scorer.evaluate_heldout(
        cases=cases,
        zeroshot_outputs=zeroshot_outputs,
        rag_outputs=rag_outputs,
        gemma_outputs=gemma_outputs,
        cache_file_path=cache_path,
        modelo_base=modelo_base,
    )

    excel_path: Path = out_res_dir / "matriz_heldout_ciego.xlsx"
    generate_ablation_excel(evaluated_cases, metrics, output_path=excel_path)

    sub_fig_dir: Path = settings.figures_dir / output_dir if output_dir else settings.figures_dir
    sub_tab_dir: Path = settings.tables_dir / output_dir if output_dir else settings.tables_dir
    sub_fig_dir.mkdir(parents=True, exist_ok=True)
    sub_tab_dir.mkdir(parents=True, exist_ok=True)

    acc_path: Path = sub_fig_dir / "heldout_exactitud_comparada.png"
    lat_path: Path = sub_fig_dir / "heldout_latencia_boxplots.png"
    tab_path: Path = sub_tab_dir / "tabla_heldout_ciego.md"

    generate_ablation_reports_and_charts(
        metrics,
        evaluated_cases,
        accuracy_path=acc_path,
        latency_path=lat_path,
        table_path=tab_path,
        judge_name=f"{scorer.model_name} (Azure OpenAI)",
        judge_label=(
            f"Juez LLM Independiente {scorer.model_name} "
            "(Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)"
        ),
        title_prefix="Evaluación Ciega Held-Out por Módulo Académico",
        latency_title="Latencia Media de Inferencia por Módulo — Held-Out Ciego (Segundos)",
    )

    table = Table(title=f"Resumen Evaluación Ciega Held-Out ({scorer.model_name})")
    table.add_column("Métrica", style="cyan", no_wrap=True)
    if metrics.exactitud_finetuned_pct is not None:
        table.add_column("Rama A: Gemma-4 FT", style="magenta")
    table.add_column(f"Control: {modelo_base} (Sin RAG)", style="yellow")
    table.add_column("Rama B: Sipán-STAIR RAG", style="green")

    if metrics.exactitud_finetuned_pct is not None:
        table.add_row(
            "Exactitud Global (%)",
            f"{metrics.exactitud_finetuned_pct:.2f}%",
            f"{metrics.exactitud_zeroshot_pct:.2f}%",
            f"{(metrics.exactitud_rag_pct or 0.0):.2f}%",
        )
        table.add_row(
            "Alucinaciones Explícitas",
            str(metrics.alucinaciones_explicitas_finetuned_count),
            str(metrics.alucinaciones_explicitas_zeroshot_count),
            str(metrics.alucinaciones_explicitas_rag_count),
        )
        table.add_row(
            "Latencia Media (ms)",
            f"{(metrics.latencia_media_finetuned_ms or 0.0):.2f} ms",
            f"{metrics.latencia_media_zeroshot_ms:.2f} ms",
            f"{(metrics.latencia_media_rag_ms or 0.0):.2f} ms",
        )
    else:
        table.add_row(
            "Exactitud Global (%)",
            f"{metrics.exactitud_zeroshot_pct:.2f}%",
            f"{(metrics.exactitud_rag_pct or 0.0):.2f}%",
        )
        table.add_row(
            "Alucinaciones Explícitas",
            str(metrics.alucinaciones_explicitas_zeroshot_count),
            str(metrics.alucinaciones_explicitas_rag_count),
        )
        table.add_row(
            "Latencia Media (ms)",
            f"{metrics.latencia_media_zeroshot_ms:.2f} ms",
            f"{(metrics.latencia_media_rag_ms or 0.0):.2f} ms",
        )
    console.print(table)
    console.print(
        f"[bold cyan]Aporte neto de Sipán-STAIR sobre {modelo_base} en Held-Out:[/bold cyan] "
        f"{(metrics.ganancia_rag_sobre_mismo_modelo_pp or 0.0):+.2f} pp"
    )
    console.print(f"[bold green][OK] Cache Held-Out guardado en:[/bold green] {cache_path}")
    console.print(f"[bold green][OK] Matriz Excel generada:[/bold green] {excel_path}")
    console.print(f"[bold green][OK] Gráficos 300 DPI en:[/bold green] {sub_fig_dir}")
    console.print(f"[bold green][OK] Tabla Markdown en:[/bold green] {tab_path}")
    return evaluated_cases, metrics


@app.command()
def report(
    output_dir: str = typer.Option("tanda_4", help="Subdirectorio de destino para reportes y gráficos (ej. 'tanda_4', 'tanda_3', 'tanda_2', 'tanda_1' o '' para raíz)")
) -> None:
    """Genera gráficos a 300 DPI y tablas Markdown para la Tesis en el subdirectorio especificado."""
    pairs, metrics = evaluate()
    console.print(f"[bold cyan]Generando gráficos comparativos (300 DPI) y tablas para la Tesis en carpeta '{output_dir}'...[/bold cyan]")
    
    sub_fig_dir = settings.figures_dir / output_dir if output_dir else settings.figures_dir
    sub_tab_dir = settings.tables_dir / output_dir if output_dir else settings.tables_dir
    sub_fig_dir.mkdir(parents=True, exist_ok=True)
    sub_tab_dir.mkdir(parents=True, exist_ok=True)

    acc_path = sub_fig_dir / "curva_exactitud_comparada.png"
    lat_path = sub_fig_dir / "latencia_boxplots.png"
    tab_path = sub_tab_dir / "tabla_exactitud_50_preguntas.md"
    jev_acc_path = sub_fig_dir / "jev_exactitud_comparada.png"
    jev_qual_path = sub_fig_dir / "jev_calidad_tecnica.png"

    generate_all_reports_and_charts(
        metrics,
        pairs,
        accuracy_path=acc_path,
        latency_path=lat_path,
        table_path=tab_path,
        jev_accuracy_path=jev_acc_path,
        jev_quality_path=jev_qual_path,
    )

    if output_dir:
        import shutil
        sub_res_dir = settings.results_dir / output_dir
        sub_res_dir.mkdir(parents=True, exist_ok=True)
        for fname in [
            "run_gemma4_finetuned.json",
            "run_sipan_stair_rag.json",
            "judge_evaluations_cache.json",
            "matriz_comparativa_final.xlsx",
            "banco_pruebas_50.xlsx",
        ]:
            src_f = settings.results_dir / fname
            if src_f.exists():
                shutil.copy2(src_f, sub_res_dir / fname)
        console.print(f"-> Datos de la tanda respaldados en: {sub_res_dir}")

    console.print(f"-> Gráficos guardados en: {sub_fig_dir}")
    console.print(f"-> Tabla Markdown para Tesis: {tab_path}")


@app.command(name="all")
def full_pipeline() -> None:
    """Ejecuta el flujo de trabajo completo: Extracción -> Inferencia -> Evaluación -> Reportes."""
    console.print("[bold green]=== INICIANDO PIPELINE DE EVALUACIÓN BENCHMARK SIPANGPT ===[/bold green]")
    extract()
    report()
    console.print("[bold green]=== PIPELINE COMPLETADO EXITOSAMENTE ===[/bold green]")


if __name__ == "__main__":
    app()
