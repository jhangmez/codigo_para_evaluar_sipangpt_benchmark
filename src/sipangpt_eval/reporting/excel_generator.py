from pathlib import Path
from typing import Dict, List, Sequence, Union
import openpyxl  # type: ignore
from openpyxl.styles import Alignment, Font, PatternFill  # type: ignore
from openpyxl.utils.dataframe import dataframe_to_rows  # type: ignore
import pandas as pd

from sipangpt_eval.config import settings
from sipangpt_eval.schemas.evaluation import (
    AblationEvaluatedCase,
    AblationSummaryMetrics,
    BenchmarkSummaryMetrics,
    EvaluatedPair,
    JevSummaryMetrics,
)


def generate_comparative_excel(
    pairs: Sequence[EvaluatedPair],
    metrics: BenchmarkSummaryMetrics,
    output_path: Path = settings.results_dir / "matriz_comparativa_final.xlsx",
) -> None:
    """Genera la matriz comparativa final en formato Excel (.xlsx) con diseño profesional."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows_detail: List[Dict[str, Union[int, float, str]]] = []

    for pair in pairs:
        c = pair.caso
        ft = pair.inferencia_finetuned
        rag = pair.inferencia_rag

        citas_str: str = "; ".join(
            [f"{cit.documento} ({cit.articulo_o_seccion or ''})" for cit in rag.citas]
        )

        rows_detail.append(
            {
                "ID": c.id,
                "Modulo": c.modulo.value,
                "Tipo": c.tipo.value.capitalize(),
                "Pregunta_Usuario": c.pregunta_usuario,
                "Respuesta_Esperada_GroundTruth": c.respuesta_esperada,
                "Respuesta_Gemma4_Finetuned": ft.respuesta_generada,
                "Latencia_FT_ms": round(ft.tiempo_total_ms, 2),
                "Calificacion_Finetuned": pair.score_finetuned.value,
                "Respuesta_Sipan_STAIR_RAG": rag.respuesta_generada,
                "Latencia_RAG_ms": round(rag.tiempo_total_ms, 2),
                "Citas_RAG": citas_str,
                "Calificacion_RAG": pair.score_rag.value,
                "Observaciones": pair.observaciones,
            }
        )

    df_detail = pd.DataFrame(rows_detail)

    rows_metrics: List[Dict[str, Union[int, float, str]]] = [
        {"Métrica": "Total Preguntas de Prueba", "Valor": metrics.total_preguntas},
        {
            "Métrica": "Exactitud Gemma-4 Fine-Tuned (%)",
            "Valor": f"{metrics.exactitud_finetuned_pct:.2f}%",
        },
        {
            "Métrica": "Exactitud Sipán-STAIR RAG (%)",
            "Valor": f"{metrics.exactitud_rag_pct:.2f}%",
        },
        {
            "Métrica": "Total Alucinaciones (Gemma-4 Fine-Tuned)",
            "Valor": metrics.alucinaciones_finetuned_count,
        },
        {
            "Métrica": "Total Alucinaciones (Sipán-STAIR RAG)",
            "Valor": metrics.alucinaciones_rag_count,
        },
        {
            "Métrica": "Latencia Media Gemma-4 Fine-Tuned (ms)",
            "Valor": metrics.latencia_media_finetuned_ms,
        },
        {
            "Métrica": "Latencia Media Sipán-STAIR RAG (ms)",
            "Valor": metrics.latencia_media_rag_ms,
        },
    ]

    df_metrics = pd.DataFrame(rows_metrics)

    wb = openpyxl.Workbook()
    ws_detail = wb.active
    ws_detail.title = "Matriz_Comparativa_50_Casos"

    for r in dataframe_to_rows(df_detail, index=False, header=True):
        ws_detail.append(r)

    ws_summary = wb.create_sheet(title="Resumen_Metricas")
    for r in dataframe_to_rows(df_metrics, index=False, header=True):
        ws_summary.append(r)

    # Aplicar estilos visuales profesionales
    header_fill = PatternFill(
        start_color="1F4E78", end_color="1F4E78", fill_type="solid"
    )
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for sheet in [ws_detail, ws_summary]:
        for cell in sheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for col in sheet.columns:
            max_len: int = max(len(str(cell.value or "")) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 50)

    wb.save(output_path)


def generate_jev_comparative_excel(
    pairs: Sequence[EvaluatedPair],
    metrics: JevSummaryMetrics,
    output_path: Path = settings.results_dir / "matriz_evaluacion_jev.xlsx",
) -> None:
    """Genera la matriz comparativa de evaluación con TypeSafe AI Jev (System One) en Excel (.xlsx)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows_detail: List[Dict[str, Union[int, float, str]]] = []

    for pair in pairs:
        c = pair.caso
        ft = pair.inferencia_finetuned
        rag = pair.inferencia_rag
        jev_ft = pair.jev_eval_finetuned
        jev_rag = pair.jev_eval_rag

        citas_str: str = "; ".join(
            [f"{cit.documento} ({cit.articulo_o_seccion or ''})" for cit in rag.citas]
        )

        rows_detail.append(
            {
                "ID": c.id,
                "Modulo": c.modulo.value,
                "Tipo": c.tipo.value.capitalize(),
                "Pregunta_Usuario": c.pregunta_usuario,
                "Respuesta_Esperada_GroundTruth": c.respuesta_esperada,
                "Respuesta_Gemma4_Finetuned": ft.respuesta_generada,
                "Veredicto_Jev_FT": jev_ft.veredicto_choice if jev_ft else "",
                "Confianza_Jev_FT": round(jev_ft.veredicto_confianza, 2) if jev_ft else 0.0,
                "Prob_Aluc_Jev_FT": round(jev_ft.alucinacion_probabilidad, 2) if jev_ft else 0.0,
                "Calidad_Jev_FT": round(jev_ft.calidad_score, 2) if jev_ft else 0.0,
                "Respuesta_Sipan_STAIR_RAG": rag.respuesta_generada,
                "Veredicto_Jev_RAG": jev_rag.veredicto_choice if jev_rag else "",
                "Confianza_Jev_RAG": round(jev_rag.veredicto_confianza, 2) if jev_rag else 0.0,
                "Prob_Aluc_Jev_RAG": round(jev_rag.alucinacion_probabilidad, 2) if jev_rag else 0.0,
                "Calidad_Jev_RAG": round(jev_rag.calidad_score, 2) if jev_rag else 0.0,
                "Citas_RAG": citas_str,
                "Observaciones_Jev": pair.observaciones,
            }
        )

    df_detail = pd.DataFrame(rows_detail)

    rows_metrics: List[Dict[str, Union[int, float, str]]] = [
        {"Métrica": "Total Preguntas de Prueba", "Valor": metrics.total_preguntas},
        {
            "Métrica": "Exactitud Jev Gemma-4 Fine-Tuned (%)",
            "Valor": f"{metrics.exactitud_finetuned_pct:.2f}%",
        },
        {
            "Métrica": "Exactitud Jev Sipán-STAIR RAG (%)",
            "Valor": f"{metrics.exactitud_rag_pct:.2f}%",
        },
        {
            "Métrica": "Alucinaciones Detectadas (Gemma-4 Fine-Tuned)",
            "Valor": metrics.alucinaciones_finetuned_count,
        },
        {
            "Métrica": "Alucinaciones Detectadas (Sipán-STAIR RAG)",
            "Valor": metrics.alucinaciones_rag_count,
        },
        {
            "Métrica": "Calidad Media Técnica (Gemma-4 Fine-Tuned, 0-3)",
            "Valor": metrics.promedio_calidad_finetuned,
        },
        {
            "Métrica": "Calidad Media Técnica (Sipán-STAIR RAG, 0-3)",
            "Valor": metrics.promedio_calidad_rag,
        },
        {
            "Métrica": "Latencia Media de Evaluación Jev (ms)",
            "Valor": metrics.latencia_media_ms,
        },
    ]

    df_metrics = pd.DataFrame(rows_metrics)

    wb = openpyxl.Workbook()
    ws_detail = wb.active
    ws_detail.title = "Matriz_Jev_50_Casos"

    for r in dataframe_to_rows(df_detail, index=False, header=True):
        ws_detail.append(r)

    ws_summary = wb.create_sheet(title="Resumen_Metricas_Jev")
    for r in dataframe_to_rows(df_metrics, index=False, header=True):
        ws_summary.append(r)

    header_fill = PatternFill(
        start_color="111827", end_color="111827", fill_type="solid"
    )
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for sheet in [ws_detail, ws_summary]:
        for cell in sheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for col in sheet.columns:
            max_len: int = max(len(str(cell.value or "")) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 50)

    wb.save(output_path)


def generate_ablation_excel(
    evaluated_cases: Sequence[AblationEvaluatedCase],
    metrics: AblationSummaryMetrics,
    output_path: Path = settings.results_dir / "ablacion_zeroshot" / "matriz_ablacion_zeroshot.xlsx",
) -> None:
    """Genera matriz Excel multi-pestaña para el control de ablación Zero-Shot (ceteris paribus)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows_detail: List[Dict[str, Union[int, float, str]]] = []
    for item in evaluated_cases:
        c = item.caso
        zs = item.inferencia_zeroshot
        j_zs = item.judge_eval_zeroshot
        rows_detail.append(
            {
                "ID": c.id,
                "Modulo": c.modulo.value,
                "Tipo": c.tipo.value.capitalize(),
                "Pregunta_Usuario": c.pregunta_usuario,
                "Respuesta_Esperada_GroundTruth": c.respuesta_esperada,
                "Respuesta_ZeroShot": zs.respuesta_generada,
                "Latencia_ZeroShot_ms": round(zs.tiempo_total_ms, 2),
                "Calificacion_ZeroShot": item.score_zeroshot.value,
                "Alucinacion_Explicita_ZeroShot": "Sí" if j_zs.alucinacion_detectada else "No",
                "Calificacion_FT_Ref": item.score_finetuned.value if item.score_finetuned else "-",
                "Calificacion_RAG_Ref": item.score_rag.value if item.score_rag else "-",
                "Analisis_Comparativo_Juez": j_zs.analisis_comparativo,
                "Omisiones_o_Errores": j_zs.omisiones_o_errores,
            }
        )

    df_detail = pd.DataFrame(rows_detail)

    rows_metrics: List[Dict[str, Union[int, float, str]]] = [
        {"Métrica": "Total Preguntas Evaluadas", "Valor": metrics.total_preguntas},
        {"Métrica": "Modelo Base Evaluado (Sin RAG)", "Valor": metrics.modelo_base},
        {"Métrica": "Exactitud Control Zero-Shot (%)", "Valor": f"{metrics.exactitud_zeroshot_pct:.2f}%"},
        {"Métrica": "Desglose Zero-Shot (C / P / I)", "Valor": f"{metrics.correctas_zeroshot} / {metrics.parciales_zeroshot} / {metrics.incorrectas_zeroshot}"},
        {"Métrica": "Alucinaciones Explícitas Zero-Shot", "Valor": metrics.alucinaciones_explicitas_zeroshot_count},
        {"Métrica": "Respuestas Erróneas o Alucinaciones Zero-Shot", "Valor": metrics.alucinaciones_zeroshot_count},
        {"Métrica": "Latencia Media Zero-Shot (ms)", "Valor": metrics.latencia_media_zeroshot_ms},
    ]

    if metrics.exactitud_finetuned_pct is not None:
        rows_metrics.append(
            {"Métrica": "Exactitud Rama A: Gemma-4 Fine-Tuned (%)", "Valor": f"{metrics.exactitud_finetuned_pct:.2f}%"}
        )
    if metrics.exactitud_rag_pct is not None:
        rows_metrics.append(
            {"Métrica": "Exactitud Rama B: Sipán-STAIR RAG (%)", "Valor": f"{metrics.exactitud_rag_pct:.2f}%"}
        )
        rows_metrics.append(
            {
                "Métrica": "Aporte Neto Sipán-STAIR sobre mismo modelo base (pp)",
                "Valor": f"{metrics.ganancia_rag_sobre_mismo_modelo_pp:+.2f} pp"
                if metrics.ganancia_rag_sobre_mismo_modelo_pp is not None
                else "-",
            }
        )
    if metrics.exactitud_finetuned_pct is not None and metrics.ganancia_modelo_base_sin_rag_pp is not None:
        rows_metrics.append(
            {
                "Métrica": "Diferencia Capacidad Modelo Base sin RAG vs Rama A (pp)",
                "Valor": f"{metrics.ganancia_modelo_base_sin_rag_pp:+.2f} pp",
            }
        )

    df_metrics = pd.DataFrame(rows_metrics)

    wb = openpyxl.Workbook()
    ws_detail = wb.active
    ws_detail.title = "Ablacion_50_Casos"
    for r in dataframe_to_rows(df_detail, index=False, header=True):
        ws_detail.append(r)

    ws_summary = wb.create_sheet(title="Resumen_Ceteris_Paribus")
    for r in dataframe_to_rows(df_metrics, index=False, header=True):
        ws_summary.append(r)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for sheet in [ws_detail, ws_summary]:
        for cell in sheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for col in sheet.columns:
            max_len: int = max(len(str(cell.value or "")) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 50)

    wb.save(output_path)
