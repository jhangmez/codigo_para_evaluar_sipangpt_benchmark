from pathlib import Path
from typing import Dict, List, Sequence
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.container import BarContainer
from matplotlib.ticker import FuncFormatter
import pandas as pd
import seaborn as sns

from sipangpt_eval.config import settings
from sipangpt_eval.schemas.benchmark import TurnType
from sipangpt_eval.schemas.evaluation import (
    AblationEvaluatedCase,
    AblationSummaryMetrics,
    BenchmarkSummaryMetrics,
    EvaluatedPair,
    ScoreCategory,
)


def _format_es_number(value: float, decimals: int = 1, suffix: str = "") -> str:
    """Formatea un número utilizando coma decimal española (ej. 99,0%)."""
    return f"{value:.{decimals}f}{suffix}".replace(".", ",")


def _format_es_axis_tick(value: float, _pos: int | None = None) -> str:
    """Formatea etiquetas numéricas de ejes usando coma decimal española cuando tienen parte decimal."""
    if float(value).is_integer():
        return str(int(value))
    return f"{value:g}".replace(".", ",")


def _apply_es_bar_formatting(ax: Axes, decimals: int = 1, suffix: str = "") -> None:
    """Aplica formato de coma decimal española en etiquetas de barras y eje X."""
    ax.xaxis.set_major_formatter(FuncFormatter(_format_es_axis_tick))
    for container in ax.containers:
        if isinstance(container, BarContainer):
            bar_labels: List[str] = [
                _format_es_number(float(patch.get_width()), decimals=decimals, suffix=suffix)
                for patch in container.patches
            ]
            ax.bar_label(container, labels=bar_labels, padding=4, fontsize=10, fontweight="bold")


def _place_top_legend(ax: Axes, ncol: int = 2) -> None:
    """Ubica la leyenda horizontalmente sobre el área de barras para evitar solapamientos."""
    ax.legend(
        title=None,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=ncol,
        frameon=True,
        fontsize=10,
    )

def generate_accuracy_chart(
    metrics: BenchmarkSummaryMetrics,
    pairs: Sequence[EvaluatedPair],
    output_path: Path = settings.figures_dir / "curva_exactitud_comparada.png",
    judge_name: str = "",
) -> None:
    """Genera gráfico comparativo de exactitud fáctica por módulo a 300 DPI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Orden canónico de los 5 módulos académicos USS
    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]

    pts_map: Dict[ScoreCategory, float] = {
        ScoreCategory.CORRECTA: 1.0,
        ScoreCategory.PARCIAL: 0.5,
        ScoreCategory.INCORRECTA: 0.0,
    }

    mod_scores_ft: Dict[str, List[float]] = {}
    mod_scores_rag: Dict[str, List[float]] = {}

    for pair in pairs:
        mod_name: str = pair.caso.modulo.value
        if mod_name not in mod_scores_ft:
            mod_scores_ft[mod_name] = []
            mod_scores_rag[mod_name] = []

        mod_scores_ft[mod_name].append(pts_map[pair.score_finetuned])
        mod_scores_rag[mod_name].append(pts_map[pair.score_rag])

    mod_data: List[Dict[str, str | float]] = []
    # Filtrar solo módulos que existan en el conjunto evaluado preservando orden
    active_mods: List[str] = [m for m in mod_order if m in mod_scores_ft]
    for mod in active_mods:
        pct_ft: float = (sum(mod_scores_ft[mod]) / len(mod_scores_ft[mod])) * 100.0
        pct_rag: float = (sum(mod_scores_rag[mod]) / len(mod_scores_rag[mod])) * 100.0

        mod_data.append({"Módulo": mod, "Modelo": "Gemma-4 Fine-Tuned", "Exactitud (%)": round(pct_ft, 1)})
        mod_data.append({"Módulo": mod, "Modelo": "Sipán-STAIR (RAG)", "Exactitud (%)": round(pct_rag, 1)})

    df_plot = pd.DataFrame(mod_data)

    plt.figure(figsize=(10, 6), dpi=300)
    sns.set_theme(style="whitegrid")

    palette: Dict[str, str] = {
        "Gemma-4 Fine-Tuned": "#D9534F",
        "Sipán-STAIR (RAG)": "#0275D8",
    }

    from matplotlib.container import BarContainer

    ax = sns.barplot(
        data=df_plot,
        x="Exactitud (%)",
        y="Módulo",
        hue="Modelo",
        order=active_mods,
        palette=palette,
    )

    n_cases: int = len(pairs)
    chart_title: str = (
        f"Exactitud Fáctica Comparada por Módulo Académico\n({n_cases} Preguntas — Juez: {judge_name})"
        if judge_name
        else f"Exactitud Fáctica Comparada por Módulo Académico ({n_cases} Preguntas)"
    )
    plt.title(
        chart_title,
        fontsize=12 if judge_name else 13,
        fontweight="bold",
        pad=34,
    )
    plt.xlabel("Exactitud (%)", fontsize=11, fontweight="bold")
    plt.ylabel("Módulo Evaluado", fontsize=11, fontweight="bold")
    plt.xlim(0, 112)

    _apply_es_bar_formatting(ax, decimals=1, suffix="%")
    _place_top_legend(ax)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_latency_boxplot(
    pairs: Sequence[EvaluatedPair],
    output_path: Path = settings.figures_dir / "latencia_boxplots.png",
) -> None:
    """Genera gráfico comparativo de latencia media de inferencia por módulo en segundos a 300 DPI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]

    mod_lat_ft: Dict[str, List[float]] = {}
    mod_lat_rag: Dict[str, List[float]] = {}

    for pair in pairs:
        mod_name: str = pair.caso.modulo.value
        if mod_name not in mod_lat_ft:
            mod_lat_ft[mod_name] = []
            mod_lat_rag[mod_name] = []

        mod_lat_ft[mod_name].append(pair.inferencia_finetuned.tiempo_total_ms / 1000.0)
        mod_lat_rag[mod_name].append(pair.inferencia_rag.tiempo_total_ms / 1000.0)

    mod_data: List[Dict[str, str | float]] = []
    active_mods: List[str] = [m for m in mod_order if m in mod_lat_ft]
    for mod in active_mods:
        sec_ft: float = sum(mod_lat_ft[mod]) / len(mod_lat_ft[mod])
        sec_rag: float = sum(mod_lat_rag[mod]) / len(mod_lat_rag[mod])

        mod_data.append({"Módulo": mod, "Modelo": "Gemma-4 Fine-Tuned", "Latencia (s)": round(sec_ft, 1)})
        mod_data.append({"Módulo": mod, "Modelo": "Sipán-STAIR (RAG)", "Latencia (s)": round(sec_rag, 1)})

    df_lat = pd.DataFrame(mod_data)

    plt.figure(figsize=(10, 6), dpi=300)
    sns.set_theme(style="whitegrid")

    palette: Dict[str, str] = {
        "Gemma-4 Fine-Tuned": "#D9534F",
        "Sipán-STAIR (RAG)": "#0275D8",
    }

    from matplotlib.container import BarContainer

    ax = sns.barplot(
        data=df_lat,
        x="Latencia (s)",
        y="Módulo",
        hue="Modelo",
        order=active_mods,
        palette=palette,
    )

    plt.title(
        "Latencia Media de Inferencia por Módulo Académico (Segundos)",
        fontsize=13,
        fontweight="bold",
        pad=34,
    )
    plt.xlabel("Tiempo de Respuesta Promedio (Segundos)", fontsize=11, fontweight="bold")
    plt.ylabel("Módulo Evaluado", fontsize=11, fontweight="bold")

    max_lat: float = float(df_lat["Latencia (s)"].max()) if not df_lat.empty else 100.0
    plt.xlim(0, max(max_lat * 1.18, 15.0))

    _apply_es_bar_formatting(ax, decimals=1, suffix="s")
    _place_top_legend(ax)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_markdown_table(
    metrics: BenchmarkSummaryMetrics,
    pairs: Sequence[EvaluatedPair],
    output_path: Path = settings.tables_dir / "tabla_exactitud_50_preguntas.md",
    judge_label: str = "Juez LLM Gemini (Zheng et al., NeurIPS 2023)",
    judge_short_name: str = "Juez LLM Gemini (Reference-Guided)",
) -> None:
    """Genera la tabla de resultados del Capítulo V formateada en Markdown para el informe de Tesis."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Conteo por categorías
    c_ft: int = sum(1 for p in pairs if p.score_finetuned == ScoreCategory.CORRECTA)
    p_ft: int = sum(1 for p in pairs if p.score_finetuned == ScoreCategory.PARCIAL)
    i_ft: int = sum(1 for p in pairs if p.score_finetuned == ScoreCategory.INCORRECTA)

    c_rag: int = sum(1 for p in pairs if p.score_rag == ScoreCategory.CORRECTA)
    p_rag: int = sum(1 for p in pairs if p.score_rag == ScoreCategory.PARCIAL)
    i_rag: int = sum(1 for p in pairs if p.score_rag == ScoreCategory.INCORRECTA)

    jev_section: str = ""
    has_jev: bool = any(p.jev_eval_finetuned is not None for p in pairs)
    if has_jev:
        j_c_ft: int = sum(1 for p in pairs if p.jev_eval_finetuned and p.jev_eval_finetuned.veredicto_choice == "C")
        j_p_ft: int = sum(1 for p in pairs if p.jev_eval_finetuned and p.jev_eval_finetuned.veredicto_choice == "P")
        j_i_ft: int = sum(1 for p in pairs if p.jev_eval_finetuned and p.jev_eval_finetuned.veredicto_choice == "I")
        j_c_rag: int = sum(1 for p in pairs if p.jev_eval_rag and p.jev_eval_rag.veredicto_choice == "C")
        j_p_rag: int = sum(1 for p in pairs if p.jev_eval_rag and p.jev_eval_rag.veredicto_choice == "P")
        j_i_rag: int = sum(1 for p in pairs if p.jev_eval_rag and p.jev_eval_rag.veredicto_choice == "I")

        j_aluc_ft: int = sum(1 for p in pairs if p.jev_eval_finetuned and p.jev_eval_finetuned.alucinacion_detectada)
        j_aluc_rag: int = sum(1 for p in pairs if p.jev_eval_rag and p.jev_eval_rag.alucinacion_detectada)

        j_exact_ft: float = (j_c_ft * 1.0 + j_p_ft * 0.5) / max(1, len(pairs)) * 100.0
        j_exact_rag: float = (j_c_rag * 1.0 + j_p_rag * 0.5) / max(1, len(pairs)) * 100.0

        j_cal_ft: float = sum(p.jev_eval_finetuned.calidad_score for p in pairs if p.jev_eval_finetuned) / max(1, len(pairs))
        j_cal_rag: float = sum(p.jev_eval_rag.calidad_score for p in pairs if p.jev_eval_rag) / max(1, len(pairs))

        jev_section = f"""
## Tabla V.2: Evaluación de Decisiones Tipadas con TypeSafe AI Jev (System One)

| Métrica / Dimensión Jev (System One) | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia (%) |
| :--- | :---: | :---: | :---: |
| **Veredicto Jev Correcto ('C')** | {j_c_ft} ({j_c_ft / len(pairs) * 100:.1f}%) | {j_c_rag} ({j_c_rag / len(pairs) * 100:.1f}%) | +{(j_c_rag - j_c_ft) / len(pairs) * 100:.1f}% |
| **Veredicto Jev Parcial ('P')** | {j_p_ft} ({j_p_ft / len(pairs) * 100:.1f}%) | {j_p_rag} ({j_p_rag / len(pairs) * 100:.1f}%) | +{(j_p_rag - j_p_ft) / len(pairs) * 100:.1f}% |
| **Veredicto Jev Incorrecto ('I')** | {j_i_ft} ({j_i_ft / len(pairs) * 100:.1f}%) | {j_i_rag} ({j_i_rag / len(pairs) * 100:.1f}%) | -{(j_i_ft - j_i_rag) / len(pairs) * 100:.1f}% |
| **Exactitud Calibrada Jev (%)** | **{j_exact_ft:.2f}%** | **{j_exact_rag:.2f}%** | **+{(j_exact_rag - j_exact_ft):.2f}%** |
| **Alucinaciones Detectadas (Prob >= 0.50)** | {j_aluc_ft} ({j_aluc_ft / len(pairs) * 100:.1f}%) | {j_aluc_rag} ({j_aluc_rag / len(pairs) * 100:.1f}%) | -{(j_aluc_ft - j_aluc_rag) / len(pairs) * 100:.1f}% |
| **Calidad Técnica Media (Escala 0-3)** | {j_cal_ft:.2f} | {j_cal_rag:.2f} | +{(j_cal_rag - j_cal_ft):.2f} |
"""
        j_disc: str = f"\n   En la evaluación experimental con **TypeSafe AI Jev (System One)**, Sipán-STAIR (RAG) logra **{j_exact_rag:.2f}%** frente a **{j_exact_ft:.2f}%** de Gemma-4 Fine-Tuned, con una calidad técnica promedio de {j_cal_rag:.2f} vs {j_cal_ft:.2f}."
    else:
        j_disc = ""

    pct_c_ft: float = (c_ft / max(1, metrics.total_preguntas)) * 100.0
    pct_c_rag: float = (c_rag / max(1, metrics.total_preguntas)) * 100.0
    diff_c: float = pct_c_rag - pct_c_ft

    pct_p_ft: float = (p_ft / max(1, metrics.total_preguntas)) * 100.0
    pct_p_rag: float = (p_rag / max(1, metrics.total_preguntas)) * 100.0
    diff_p: float = pct_p_rag - pct_p_ft

    pct_i_ft: float = (i_ft / max(1, metrics.total_preguntas)) * 100.0
    pct_i_rag: float = (i_rag / max(1, metrics.total_preguntas)) * 100.0
    diff_i: float = pct_i_ft - pct_i_rag

    diff_exact: float = metrics.exactitud_rag_pct - metrics.exactitud_finetuned_pct
    diff_lat: float = metrics.latencia_media_rag_ms - metrics.latencia_media_finetuned_ms
    diff_lat_str: str = f"+{diff_lat:.2f} ms" if diff_lat >= 0 else f"{diff_lat:.2f} ms"

    md_content: str = f"""# Capítulo V: Resultados y Evaluación del Benchmark

## Tabla V.1: Matriz Comparativa de Desempeño - {judge_label}

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia (%) |
| :--- | :---: | :---: | :---: |
| **Total de Casos Evaluados** | {metrics.total_preguntas} | {metrics.total_preguntas} | - |
| **Respuestas Correctas (C - 1.0 pt)** | {c_ft} ({pct_c_ft:.1f}%) | {c_rag} ({pct_c_rag:.1f}%) | +{diff_c:.1f}% |
| **Respuestas Parciales (P - 0.5 pt)** | {p_ft} ({pct_p_ft:.1f}%) | {p_rag} ({pct_p_rag:.1f}%) | {diff_p:+.1f}% |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | {i_ft} ({pct_i_ft:.1f}%) | {i_rag} ({pct_i_rag:.1f}%) | -{diff_i:.1f}% |
| **Porcentaje Global de Exactitud** | **{metrics.exactitud_finetuned_pct:.2f}%** | **{metrics.exactitud_rag_pct:.2f}%** | **+{diff_exact:.2f}%** |
| **Latencia Media por Consulta** | {metrics.latencia_media_finetuned_ms:.2f} ms | {metrics.latencia_media_rag_ms:.2f} ms | {diff_lat_str} |
{jev_section}
---

### Resumen Técnico y Discusión de los Resultados

1. **Exactitud y Reducción de Alucinaciones:**
   En la evaluación con el **{judge_short_name}**, la arquitectura **Sipán-STAIR (RAG)** alcanza un **{metrics.exactitud_rag_pct:.2f}%** de exactitud frente al **{metrics.exactitud_finetuned_pct:.2f}%** de **Gemma-4 Fine-Tuned**, lo que representa una ventaja neta de **+{diff_exact:.2f}%** de fidelidad fáctica gracias al anclaje en el contexto documental institucional verificado.{j_disc}

2. **Análisis de Latencia e Inferencia:**
   El modelo Fine-Tuned procesa respuestas en una media de **{metrics.latencia_media_finetuned_ms:.2f} ms**, mientras que Sipán-STAIR registra **{metrics.latencia_media_rag_ms:.2f} ms**, demostrando la alta eficiencia del motor RAG con reranking semántico y streaming de respuestas bajo condiciones óptimas de red.
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_content)


def generate_jev_accuracy_chart(
    pairs: Sequence[EvaluatedPair],
    output_path: Path = settings.figures_dir / "jev_exactitud_comparada.png",
) -> None:
    """Genera gráfico comparativo de exactitud calibrada por módulo con TypeSafe AI Jev a 300 DPI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]

    pts_map: Dict[str, float] = {"C": 1.0, "P": 0.5, "I": 0.0}
    mod_scores_ft: Dict[str, List[float]] = {}
    mod_scores_rag: Dict[str, List[float]] = {}

    for pair in pairs:
        if not pair.jev_eval_finetuned or not pair.jev_eval_rag:
            continue
        mod_name: str = pair.caso.modulo.value
        if mod_name not in mod_scores_ft:
            mod_scores_ft[mod_name] = []
            mod_scores_rag[mod_name] = []

        mod_scores_ft[mod_name].append(pts_map.get(pair.jev_eval_finetuned.veredicto_choice, 0.0))
        mod_scores_rag[mod_name].append(pts_map.get(pair.jev_eval_rag.veredicto_choice, 0.0))

    if not mod_scores_ft:
        return

    mod_data: List[Dict[str, str | float]] = []
    active_mods: List[str] = [m for m in mod_order if m in mod_scores_ft]
    for mod in active_mods:
        pct_ft: float = (sum(mod_scores_ft[mod]) / len(mod_scores_ft[mod])) * 100.0
        pct_rag: float = (sum(mod_scores_rag[mod]) / len(mod_scores_rag[mod])) * 100.0

        mod_data.append({"Módulo": mod, "Modelo": "Gemma-4 Fine-Tuned", "Exactitud Calibrada (%)": round(pct_ft, 1)})
        mod_data.append({"Módulo": mod, "Modelo": "Sipán-STAIR (RAG)", "Exactitud Calibrada (%)": round(pct_rag, 1)})

    df_plot = pd.DataFrame(mod_data)

    plt.figure(figsize=(10, 6), dpi=300)
    sns.set_theme(style="whitegrid")

    palette: Dict[str, str] = {
        "Gemma-4 Fine-Tuned": "#D9534F",
        "Sipán-STAIR (RAG)": "#0275D8",
    }

    from matplotlib.container import BarContainer

    ax = sns.barplot(
        data=df_plot,
        x="Exactitud Calibrada (%)",
        y="Módulo",
        hue="Modelo",
        order=active_mods,
        palette=palette,
    )

    plt.title(
        "Exactitud Calibrada por Módulo Académico (TypeSafe AI Jev System One)",
        fontsize=13,
        fontweight="bold",
        pad=15,
    )
    plt.xlabel("Exactitud Calibrada (%)", fontsize=11, fontweight="bold")
    plt.ylabel("Módulo Evaluado", fontsize=11, fontweight="bold")
    plt.xlim(0, 100)

    _apply_es_bar_formatting(ax, decimals=1, suffix="%")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def generate_jev_quality_chart(
    pairs: Sequence[EvaluatedPair],
    output_path: Path = settings.figures_dir / "jev_calidad_tecnica.png",
) -> None:
    """Genera gráfico comparativo de calidad técnica (escala 0-3) evaluada por Jev a 300 DPI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]

    mod_cal_ft: Dict[str, List[float]] = {}
    mod_cal_rag: Dict[str, List[float]] = {}

    for pair in pairs:
        if not pair.jev_eval_finetuned or not pair.jev_eval_rag:
            continue
        mod_name: str = pair.caso.modulo.value
        if mod_name not in mod_cal_ft:
            mod_cal_ft[mod_name] = []
            mod_cal_rag[mod_name] = []

        mod_cal_ft[mod_name].append(pair.jev_eval_finetuned.calidad_score)
        mod_cal_rag[mod_name].append(pair.jev_eval_rag.calidad_score)

    if not mod_cal_ft:
        return

    mod_data: List[Dict[str, str | float]] = []
    active_mods: List[str] = [m for m in mod_order if m in mod_cal_ft]
    for mod in active_mods:
        score_ft: float = sum(mod_cal_ft[mod]) / len(mod_cal_ft[mod])
        score_rag: float = sum(mod_cal_rag[mod]) / len(mod_cal_rag[mod])

        mod_data.append({"Módulo": mod, "Modelo": "Gemma-4 Fine-Tuned", "Calidad Técnica (0-3)": round(score_ft, 2)})
        mod_data.append({"Módulo": mod, "Modelo": "Sipán-STAIR (RAG)", "Calidad Técnica (0-3)": round(score_rag, 2)})

    df_plot = pd.DataFrame(mod_data)

    plt.figure(figsize=(10, 6), dpi=300)
    sns.set_theme(style="whitegrid")

    palette: Dict[str, str] = {
        "Gemma-4 Fine-Tuned": "#D9534F",
        "Sipán-STAIR (RAG)": "#0275D8",
    }

    from matplotlib.container import BarContainer

    ax = sns.barplot(
        data=df_plot,
        x="Calidad Técnica (0-3)",
        y="Módulo",
        hue="Modelo",
        order=active_mods,
        palette=palette,
    )

    plt.title(
        "Calidad Técnica Media por Módulo Académico (Escala 0 a 3 - Jev)",
        fontsize=13,
        fontweight="bold",
        pad=15,
    )
    plt.xlabel("Calidad Técnica Media (Puntos de 0,0 a 3,0)", fontsize=11, fontweight="bold")
    plt.ylabel("Módulo Evaluado", fontsize=11, fontweight="bold")
    plt.xlim(0, 3.0)

    _apply_es_bar_formatting(ax, decimals=2, suffix="")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def generate_all_reports_and_charts(
    metrics: BenchmarkSummaryMetrics,
    pairs: Sequence[EvaluatedPair],
    accuracy_path: Path = settings.figures_dir / "curva_exactitud_comparada.png",
    latency_path: Path = settings.figures_dir / "latencia_boxplots.png",
    table_path: Path = settings.tables_dir / "tabla_exactitud_50_preguntas.md",
    jev_accuracy_path: Path = settings.figures_dir / "jev_exactitud_comparada.png",
    jev_quality_path: Path = settings.figures_dir / "jev_calidad_tecnica.png",
    judge_name: str = "",
    judge_label: str = "Juez LLM Gemini (Zheng et al., NeurIPS 2023)",
    judge_short_name: str = "Juez LLM Gemini (Reference-Guided)",
) -> None:
    """Genera todos los reportes, figuras a 300 DPI y tablas Markdown."""
    generate_accuracy_chart(metrics, pairs, output_path=accuracy_path, judge_name=judge_name)
    generate_latency_boxplot(pairs, output_path=latency_path)
    generate_markdown_table(
        metrics,
        pairs,
        output_path=table_path,
        judge_label=judge_label,
        judge_short_name=judge_short_name,
    )
    if any(p.jev_eval_finetuned is not None for p in pairs):
        generate_jev_accuracy_chart(pairs, output_path=jev_accuracy_path)
        generate_jev_quality_chart(pairs, output_path=jev_quality_path)


def generate_ablation_accuracy_chart(
    evaluated_cases: Sequence[AblationEvaluatedCase],
    output_path: Path = settings.figures_dir / "ablacion_zeroshot" / "ablacion_exactitud_comparada.png",
    modelo_base: str = "gemini-4-hydrogen",
    judge_name: str = "",
    title_prefix: str = "Ablación Ceteris Paribus por Módulo Académico",
) -> None:
    """Genera gráfico comparativo (1, 2 o 3 vías) por módulo a 300 DPI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]
    pts_map: Dict[ScoreCategory, float] = {
        ScoreCategory.CORRECTA: 1.0,
        ScoreCategory.PARCIAL: 0.5,
        ScoreCategory.INCORRECTA: 0.0,
    }

    has_ft: bool = bool(evaluated_cases) and all(item.score_finetuned is not None for item in evaluated_cases)
    has_rag: bool = bool(evaluated_cases) and all(item.score_rag is not None for item in evaluated_cases)
    num_series: int = 1 + int(has_ft) + int(has_rag)

    mod_scores_ft: Dict[str, List[float]] = {}
    mod_scores_zs: Dict[str, List[float]] = {}
    mod_scores_rag: Dict[str, List[float]] = {}

    for item in evaluated_cases:
        mod_name: str = item.caso.modulo.value
        if mod_name not in mod_scores_zs:
            mod_scores_ft[mod_name] = []
            mod_scores_zs[mod_name] = []
            mod_scores_rag[mod_name] = []
        mod_scores_zs[mod_name].append(pts_map[item.score_zeroshot])
        if has_ft and item.score_finetuned is not None:
            mod_scores_ft[mod_name].append(pts_map[item.score_finetuned])
        if has_rag and item.score_rag is not None:
            mod_scores_rag[mod_name].append(pts_map[item.score_rag])

    zs_label: str = f"{modelo_base} (Sin RAG)"
    mod_data: List[Dict[str, str | float]] = []
    active_mods: List[str] = [m for m in mod_order if m in mod_scores_zs]
    for mod in active_mods:
        if has_ft:
            pct_ft: float = (sum(mod_scores_ft[mod]) / len(mod_scores_ft[mod])) * 100.0
            mod_data.append({"Módulo": mod, "Configuración": "Gemma-4 Fine-Tuned", "Exactitud (%)": round(pct_ft, 1)})
        pct_zs: float = (sum(mod_scores_zs[mod]) / len(mod_scores_zs[mod])) * 100.0
        mod_data.append({"Módulo": mod, "Configuración": zs_label, "Exactitud (%)": round(pct_zs, 1)})
        if has_rag:
            pct_rag: float = (sum(mod_scores_rag[mod]) / len(mod_scores_rag[mod])) * 100.0
            mod_data.append({"Módulo": mod, "Configuración": "Sipán-STAIR (RAG)", "Exactitud (%)": round(pct_rag, 1)})

    df_plot = pd.DataFrame(mod_data)

    plt.figure(figsize=(11, 6.6), dpi=300)
    sns.set_theme(style="whitegrid")

    palette: Dict[str, str] = {
        "Gemma-4 Fine-Tuned": "#D9534F",
        zs_label: "#F0AD4E",
        "Sipán-STAIR (RAG)": "#0275D8",
    }

    ax = sns.barplot(
        data=df_plot,
        x="Exactitud (%)",
        y="Módulo",
        hue="Configuración",
        order=active_mods,
        palette=palette,
    )

    n_cases: int = len(evaluated_cases)
    chart_title: str = (
        f"{title_prefix}\n({n_cases} Preguntas — Juez: {judge_name})"
        if judge_name
        else f"{title_prefix} ({n_cases} Preguntas)"
    )
    plt.title(
        chart_title,
        fontsize=12 if judge_name else 13,
        fontweight="bold",
        pad=34,
    )
    plt.xlabel("Exactitud (%)", fontsize=11, fontweight="bold")
    plt.ylabel("Módulo Evaluado", fontsize=11, fontweight="bold")
    plt.xlim(0, 114)

    _apply_es_bar_formatting(ax, decimals=1, suffix="%")
    _place_top_legend(ax, ncol=num_series)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_ablation_latency_chart(
    evaluated_cases: Sequence[AblationEvaluatedCase],
    output_path: Path = settings.figures_dir / "ablacion_zeroshot" / "ablacion_latencia_boxplots.png",
    modelo_base: str = "gemini-4-hydrogen",
    title_text: str = "Latencia Media de Inferencia por Módulo Académico — Ablación (Segundos)",
) -> None:
    """Genera gráfico comparativo de latencia media (s) por módulo (1, 2 o 3 vías) a 300 DPI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]

    has_ft: bool = bool(evaluated_cases) and all(item.latencia_finetuned_ms is not None for item in evaluated_cases)
    has_rag: bool = bool(evaluated_cases) and all(item.latencia_rag_ms is not None for item in evaluated_cases)
    num_series: int = 1 + int(has_ft) + int(has_rag)

    mod_lat_ft: Dict[str, List[float]] = {}
    mod_lat_zs: Dict[str, List[float]] = {}
    mod_lat_rag: Dict[str, List[float]] = {}

    for item in evaluated_cases:
        mod_name: str = item.caso.modulo.value
        if mod_name not in mod_lat_zs:
            mod_lat_ft[mod_name] = []
            mod_lat_zs[mod_name] = []
            mod_lat_rag[mod_name] = []
        mod_lat_zs[mod_name].append(item.inferencia_zeroshot.tiempo_total_ms / 1000.0)
        if has_ft and item.latencia_finetuned_ms is not None:
            mod_lat_ft[mod_name].append(item.latencia_finetuned_ms / 1000.0)
        if has_rag and item.latencia_rag_ms is not None:
            mod_lat_rag[mod_name].append(item.latencia_rag_ms / 1000.0)

    zs_label: str = f"{modelo_base} (Sin RAG)"
    mod_data: List[Dict[str, str | float]] = []
    active_mods: List[str] = [m for m in mod_order if m in mod_lat_zs]
    for mod in active_mods:
        if has_ft:
            sec_ft: float = sum(mod_lat_ft[mod]) / len(mod_lat_ft[mod])
            mod_data.append({"Módulo": mod, "Configuración": "Gemma-4 Fine-Tuned", "Latencia (s)": round(sec_ft, 1)})
        sec_zs: float = sum(mod_lat_zs[mod]) / len(mod_lat_zs[mod])
        mod_data.append({"Módulo": mod, "Configuración": zs_label, "Latencia (s)": round(sec_zs, 1)})
        if has_rag:
            sec_rag: float = sum(mod_lat_rag[mod]) / len(mod_lat_rag[mod])
            mod_data.append({"Módulo": mod, "Configuración": "Sipán-STAIR (RAG)", "Latencia (s)": round(sec_rag, 1)})

    df_lat = pd.DataFrame(mod_data)

    plt.figure(figsize=(11, 6.6), dpi=300)
    sns.set_theme(style="whitegrid")

    palette: Dict[str, str] = {
        "Gemma-4 Fine-Tuned": "#D9534F",
        zs_label: "#F0AD4E",
        "Sipán-STAIR (RAG)": "#0275D8",
    }

    ax = sns.barplot(
        data=df_lat,
        x="Latencia (s)",
        y="Módulo",
        hue="Configuración",
        order=active_mods,
        palette=palette,
    )

    plt.title(
        title_text,
        fontsize=13,
        fontweight="bold",
        pad=34,
    )
    plt.xlabel("Tiempo de Respuesta Promedio (Segundos)", fontsize=11, fontweight="bold")
    plt.ylabel("Módulo Evaluado", fontsize=11, fontweight="bold")

    max_lat: float = float(df_lat["Latencia (s)"].max()) if not df_lat.empty else 30.0
    plt.xlim(0, max(max_lat * 1.18, 15.0))

    _apply_es_bar_formatting(ax, decimals=1, suffix="s")
    _place_top_legend(ax, ncol=num_series)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_ablation_markdown_table(
    metrics: AblationSummaryMetrics,
    evaluated_cases: Sequence[AblationEvaluatedCase],
    output_path: Path = settings.tables_dir / "ablacion_zeroshot" / "tabla_ablacion_ceteris_paribus.md",
    judge_label: str = "Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)",
) -> None:
    """Genera tabla Markdown de 3 vías para reportar la ablación ceteris paribus en la Tesis."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pts_map: Dict[ScoreCategory, float] = {
        ScoreCategory.CORRECTA: 1.0,
        ScoreCategory.PARCIAL: 0.5,
        ScoreCategory.INCORRECTA: 0.0,
    }
    total: int = max(1, len(evaluated_cases))
    mono_items = [item for item in evaluated_cases if item.caso.tipo == TurnType.MONOTURNO]
    multi_items = [item for item in evaluated_cases if item.caso.tipo == TurnType.MULTITURNO]

    zs_mono_pct: float = (
        (sum(pts_map[item.score_zeroshot] for item in mono_items) / len(mono_items)) * 100.0
        if mono_items
        else 0.0
    )
    zs_multi_pct: float = (
        (sum(pts_map[item.score_zeroshot] for item in multi_items) / len(multi_items)) * 100.0
        if multi_items
        else 0.0
    )

    mod_order: List[str] = [
        "Matrícula y Registros",
        "Campus Virtual y Aprendizaje",
        "Pagos y Cobranzas",
        "Biblioteca Virtual",
        "Normativa y Trámites",
    ]
    has_ft: bool = (
        metrics.exactitud_finetuned_pct is not None
        and all(item.score_finetuned is not None for item in evaluated_cases)
    )
    has_rag: bool = (
        metrics.exactitud_rag_pct is not None
        and all(item.score_rag is not None for item in evaluated_cases)
    )

    if has_ft and has_rag:
        assert metrics.exactitud_finetuned_pct is not None
        assert metrics.exactitud_rag_pct is not None
        assert metrics.latencia_media_finetuned_ms is not None
        assert metrics.latencia_media_rag_ms is not None
        assert metrics.alucinaciones_explicitas_finetuned_count is not None
        assert metrics.alucinaciones_explicitas_rag_count is not None

        c_ft = sum(1 for item in evaluated_cases if item.score_finetuned == ScoreCategory.CORRECTA)
        p_ft = sum(1 for item in evaluated_cases if item.score_finetuned == ScoreCategory.PARCIAL)
        i_ft = sum(1 for item in evaluated_cases if item.score_finetuned == ScoreCategory.INCORRECTA)
        c_rag = sum(1 for item in evaluated_cases if item.score_rag == ScoreCategory.CORRECTA)
        p_rag = sum(1 for item in evaluated_cases if item.score_rag == ScoreCategory.PARCIAL)
        i_rag = sum(1 for item in evaluated_cases if item.score_rag == ScoreCategory.INCORRECTA)

        ft_mono_pct: float = (
            (sum(pts_map[item.score_finetuned] for item in mono_items if item.score_finetuned) / len(mono_items)) * 100.0
            if mono_items
            else 0.0
        )
        ft_multi_pct: float = (
            (sum(pts_map[item.score_finetuned] for item in multi_items if item.score_finetuned) / len(multi_items)) * 100.0
            if multi_items
            else 0.0
        )
        rag_mono_pct: float = (
            (sum(pts_map[item.score_rag] for item in mono_items if item.score_rag) / len(mono_items)) * 100.0
            if mono_items
            else 0.0
        )
        rag_multi_pct: float = (
            (sum(pts_map[item.score_rag] for item in multi_items if item.score_rag) / len(multi_items)) * 100.0
            if multi_items
            else 0.0
        )

        delta_total: float = round(metrics.exactitud_rag_pct - metrics.exactitud_finetuned_pct, 2)
        delta_base: float = metrics.ganancia_modelo_base_sin_rag_pp or round(
            metrics.exactitud_zeroshot_pct - metrics.exactitud_finetuned_pct, 2
        )
        delta_rag: float = metrics.ganancia_rag_sobre_mismo_modelo_pp or round(
            metrics.exactitud_rag_pct - metrics.exactitud_zeroshot_pct, 2
        )

        mod_rows: List[str] = []
        for mod in mod_order:
            mod_items = [item for item in evaluated_cases if item.caso.modulo.value == mod]
            if not mod_items:
                continue
            m_ft = (sum(pts_map[item.score_finetuned] for item in mod_items if item.score_finetuned) / len(mod_items)) * 100.0
            m_zs = (sum(pts_map[item.score_zeroshot] for item in mod_items) / len(mod_items)) * 100.0
            m_rag = (sum(pts_map[item.score_rag] for item in mod_items if item.score_rag) / len(mod_items)) * 100.0
            mod_rows.append(
                f"| **{mod}** ({len(mod_items)}) | {m_ft:.2f}% | {m_zs:.2f}% | {m_rag:.2f}% | {m_rag - m_zs:+.2f} pp |"
            )

        mod_table: str = "\n".join(mod_rows)
        md_content: str = f"""# Control de Ablación *Ceteris Paribus* (3 Vías)

## Matriz Comparativa Global — {judge_label}

| Métrica / Dimensión | Rama A: Gemma-4 2B FT | Control: `{metrics.modelo_base}` Sin RAG | Rama B: Sipán-STAIR RAG (`{metrics.modelo_base}`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Total de Casos Evaluados** | {metrics.total_preguntas} | {metrics.total_preguntas} | {metrics.total_preguntas} | - |
| **Correctas (C - 1.0 pt)** | {c_ft} ({c_ft / total * 100:.1f}%) | {metrics.correctas_zeroshot} ({metrics.correctas_zeroshot / total * 100:.1f}%) | {c_rag} ({c_rag / total * 100:.1f}%) | {(c_rag - metrics.correctas_zeroshot) / total * 100:+.1f}% |
| **Parciales (P - 0.5 pt)** | {p_ft} ({p_ft / total * 100:.1f}%) | {metrics.parciales_zeroshot} ({metrics.parciales_zeroshot / total * 100:.1f}%) | {p_rag} ({p_rag / total * 100:.1f}%) | {(p_rag - metrics.parciales_zeroshot) / total * 100:+.1f}% |
| **Incorrectas (I - 0.0 pt)** | {i_ft} ({i_ft / total * 100:.1f}%) | {metrics.incorrectas_zeroshot} ({metrics.incorrectas_zeroshot / total * 100:.1f}%) | {i_rag} ({i_rag / total * 100:.1f}%) | {(i_rag - metrics.incorrectas_zeroshot) / total * 100:+.1f}% |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | {metrics.alucinaciones_explicitas_finetuned_count}/{metrics.total_preguntas} ({metrics.alucinaciones_explicitas_finetuned_count / total * 100:.1f}%) | {metrics.alucinaciones_explicitas_zeroshot_count}/{metrics.total_preguntas} ({metrics.alucinaciones_explicitas_zeroshot_count / total * 100:.1f}%) | {metrics.alucinaciones_explicitas_rag_count}/{metrics.total_preguntas} ({metrics.alucinaciones_explicitas_rag_count / total * 100:.1f}%) | {metrics.alucinaciones_explicitas_rag_count - metrics.alucinaciones_explicitas_zeroshot_count:+d} casos |
| **Exactitud Monoturno ({len(mono_items)})** | {ft_mono_pct:.2f}% | {zs_mono_pct:.2f}% | {rag_mono_pct:.2f}% | {rag_mono_pct - zs_mono_pct:+.2f} pp |
| **Exactitud Multiturno ({len(multi_items)})** | {ft_multi_pct:.2f}% | {zs_multi_pct:.2f}% | {rag_multi_pct:.2f}% | {rag_multi_pct - zs_multi_pct:+.2f} pp |
| **Exactitud Global Ponderada (%)** | **{metrics.exactitud_finetuned_pct:.2f}%** | **{metrics.exactitud_zeroshot_pct:.2f}%** | **{metrics.exactitud_rag_pct:.2f}%** | **{delta_rag:+.2f} pp** |
| **Latencia Media por Consulta** | {metrics.latencia_media_finetuned_ms / 1000.0:.2f} s | {metrics.latencia_media_zeroshot_ms / 1000.0:.2f} s | {metrics.latencia_media_rag_ms / 1000.0:.2f} s | {(metrics.latencia_media_rag_ms - metrics.latencia_media_zeroshot_ms) / 1000.0:+.2f} s |

## Desglose por Módulo Académico

| Módulo Académico (n) | Rama A (FT) | Control (`{metrics.modelo_base}` Sin RAG) | Rama B (RAG) | Aporte Neto RAG |
| :--- | :---: | :---: | :---: | :---: |
{mod_table}

## Descomposición Matemática *Ceteris Paribus*

- **Brecha arquitectónica total (Rama B vs Rama A)**: `{delta_total:+.2f} pp` (`{metrics.exactitud_rag_pct:.2f}%` vs `{metrics.exactitud_finetuned_pct:.2f}%`).
- **Efecto aislado de capacidad del modelo base sin RAG (`{metrics.modelo_base}` Zero-Shot vs Rama A)**: `{delta_base:+.2f} pp` (`{metrics.exactitud_zeroshot_pct:.2f}%` vs `{metrics.exactitud_finetuned_pct:.2f}%`).
- **Aporte causal aislado del mecanismo Sipán-STAIR RAG sobre exactamente el mismo modelo base (`{metrics.modelo_base}`)**: **`{delta_rag:+.2f} pp`** (`{metrics.exactitud_rag_pct:.2f}%` vs `{metrics.exactitud_zeroshot_pct:.2f}%`).
"""
    elif has_rag:
        assert metrics.exactitud_rag_pct is not None
        assert metrics.latencia_media_rag_ms is not None
        assert metrics.alucinaciones_explicitas_rag_count is not None

        c_rag = sum(1 for item in evaluated_cases if item.score_rag == ScoreCategory.CORRECTA)
        p_rag = sum(1 for item in evaluated_cases if item.score_rag == ScoreCategory.PARCIAL)
        i_rag = sum(1 for item in evaluated_cases if item.score_rag == ScoreCategory.INCORRECTA)

        rag_mono_pct = (
            (sum(pts_map[item.score_rag] for item in mono_items if item.score_rag) / len(mono_items)) * 100.0
            if mono_items
            else 0.0
        )
        rag_multi_pct = (
            (sum(pts_map[item.score_rag] for item in multi_items if item.score_rag) / len(multi_items)) * 100.0
            if multi_items
            else 0.0
        )
        delta_rag = metrics.ganancia_rag_sobre_mismo_modelo_pp or round(
            metrics.exactitud_rag_pct - metrics.exactitud_zeroshot_pct, 2
        )

        mod_rows_2w: List[str] = []
        for mod in mod_order:
            mod_items = [item for item in evaluated_cases if item.caso.modulo.value == mod]
            if not mod_items:
                continue
            m_zs = (sum(pts_map[item.score_zeroshot] for item in mod_items) / len(mod_items)) * 100.0
            m_rag = (sum(pts_map[item.score_rag] for item in mod_items if item.score_rag) / len(mod_items)) * 100.0
            mod_rows_2w.append(
                f"| **{mod}** ({len(mod_items)}) | {m_zs:.2f}% | {m_rag:.2f}% | {m_rag - m_zs:+.2f} pp |"
            )

        mod_table_2w: str = "\n".join(mod_rows_2w)
        md_content = f"""# Evaluación Ciega *Held-Out* (2 Vías — Mismo Modelo Base)

## Matriz Comparativa Global — {judge_label}

| Métrica / Dimensión | Control: `{metrics.modelo_base}` Sin RAG | Rama B: Sipán-STAIR RAG (`{metrics.modelo_base}`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: |
| **Total de Casos Evaluados** | {metrics.total_preguntas} | {metrics.total_preguntas} | - |
| **Correctas (C - 1.0 pt)** | {metrics.correctas_zeroshot} ({metrics.correctas_zeroshot / total * 100:.1f}%) | {c_rag} ({c_rag / total * 100:.1f}%) | {(c_rag - metrics.correctas_zeroshot) / total * 100:+.1f}% |
| **Parciales (P - 0.5 pt)** | {metrics.parciales_zeroshot} ({metrics.parciales_zeroshot / total * 100:.1f}%) | {p_rag} ({p_rag / total * 100:.1f}%) | {(p_rag - metrics.parciales_zeroshot) / total * 100:+.1f}% |
| **Incorrectas (I - 0.0 pt)** | {metrics.incorrectas_zeroshot} ({metrics.incorrectas_zeroshot / total * 100:.1f}%) | {i_rag} ({i_rag / total * 100:.1f}%) | {(i_rag - metrics.incorrectas_zeroshot) / total * 100:+.1f}% |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | {metrics.alucinaciones_explicitas_zeroshot_count}/{metrics.total_preguntas} ({metrics.alucinaciones_explicitas_zeroshot_count / total * 100:.1f}%) | {metrics.alucinaciones_explicitas_rag_count}/{metrics.total_preguntas} ({metrics.alucinaciones_explicitas_rag_count / total * 100:.1f}%) | {metrics.alucinaciones_explicitas_rag_count - metrics.alucinaciones_explicitas_zeroshot_count:+d} casos |
| **Exactitud Monoturno ({len(mono_items)})** | {zs_mono_pct:.2f}% | {rag_mono_pct:.2f}% | {rag_mono_pct - zs_mono_pct:+.2f} pp |
| **Exactitud Multiturno ({len(multi_items)})** | {zs_multi_pct:.2f}% | {rag_multi_pct:.2f}% | {rag_multi_pct - zs_multi_pct:+.2f} pp |
| **Exactitud Global Ponderada (%)** | **{metrics.exactitud_zeroshot_pct:.2f}%** | **{metrics.exactitud_rag_pct:.2f}%** | **{delta_rag:+.2f} pp** |
| **Latencia Media por Consulta** | {metrics.latencia_media_zeroshot_ms / 1000.0:.2f} s | {metrics.latencia_media_rag_ms / 1000.0:.2f} s | {(metrics.latencia_media_rag_ms - metrics.latencia_media_zeroshot_ms) / 1000.0:+.2f} s |

## Desglose por Módulo Académico

| Módulo Académico (n) | Control (`{metrics.modelo_base}` Sin RAG) | Rama B (RAG) | Aporte Neto RAG |
| :--- | :---: | :---: | :---: |
{mod_table_2w}
"""
    else:
        md_content = f"""# Control de Ablación Zero-Shot ({metrics.modelo_base} Sin RAG)

## Resumen de Resultados — {judge_label}

| Métrica / Dimensión | Control: `{metrics.modelo_base}` Sin RAG |
| :--- | :---: |
| **Total de Casos Evaluados** | {metrics.total_preguntas} |
| **Correctas (C - 1.0 pt)** | {metrics.correctas_zeroshot} ({metrics.correctas_zeroshot / total * 100:.1f}%) |
| **Parciales (P - 0.5 pt)** | {metrics.parciales_zeroshot} ({metrics.parciales_zeroshot / total * 100:.1f}%) |
| **Incorrectas (I - 0.0 pt)** | {metrics.incorrectas_zeroshot} ({metrics.incorrectas_zeroshot / total * 100:.1f}%) |
| **Alucinaciones Explícitas** | {metrics.alucinaciones_explicitas_zeroshot_count}/{metrics.total_preguntas} |
| **Exactitud Monoturno ({len(mono_items)})** | {zs_mono_pct:.2f}% |
| **Exactitud Multiturno ({len(multi_items)})** | {zs_multi_pct:.2f}% |
| **Exactitud Global Ponderada (%)** | **{metrics.exactitud_zeroshot_pct:.2f}%** |
| **Latencia Media por Consulta** | {metrics.latencia_media_zeroshot_ms / 1000.0:.2f} s |
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_content)


def generate_ablation_reports_and_charts(
    metrics: AblationSummaryMetrics,
    evaluated_cases: Sequence[AblationEvaluatedCase],
    accuracy_path: Path = settings.figures_dir / "ablacion_zeroshot" / "ablacion_exactitud_comparada.png",
    latency_path: Path = settings.figures_dir / "ablacion_zeroshot" / "ablacion_latencia_boxplots.png",
    table_path: Path = settings.tables_dir / "ablacion_zeroshot" / "tabla_ablacion_ceteris_paribus.md",
    judge_name: str = "",
    judge_label: str = "Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)",
    title_prefix: str = "Ablación Ceteris Paribus por Módulo Académico",
    latency_title: str = "Latencia Media de Inferencia por Módulo Académico — Ablación (Segundos)",
) -> None:
    """Genera todos los artefactos visuales (300 DPI) y tabla Markdown del control de ablación o held-out."""
    generate_ablation_accuracy_chart(
        evaluated_cases,
        output_path=accuracy_path,
        modelo_base=metrics.modelo_base,
        judge_name=judge_name,
        title_prefix=title_prefix,
    )
    generate_ablation_latency_chart(
        evaluated_cases,
        output_path=latency_path,
        modelo_base=metrics.modelo_base,
        title_text=latency_title,
    )
    generate_ablation_markdown_table(
        metrics,
        evaluated_cases,
        output_path=table_path,
        judge_label=judge_label,
    )
