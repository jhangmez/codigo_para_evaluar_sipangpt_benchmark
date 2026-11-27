from sipangpt_eval.schemas.benchmark import (
    BenchmarkCase,
    ConversationMessage,
    ModuleCategory,
    TurnType,
)
from sipangpt_eval.schemas.evaluation import (
    AblationEvaluatedCase,
    AblationSummaryMetrics,
    BenchmarkSummaryMetrics,
    EvaluatedPair,
    JudgeEvaluationOutput,
    ScoreCategory,
)
from sipangpt_eval.schemas.inference import CitationSource, InferenceOutput


def test_benchmark_case_schema() -> None:
    case = BenchmarkCase(
        id=1,
        modulo=ModuleCategory.MATRICULA,
        tipo=TurnType.MONOTURNO,
        pregunta_usuario="¿Cómo realizo el trámite de reserva de matrícula?",
        respuesta_esperada="Presentar solicitud en Mesa de Partes Virtual.",
        documento_origen="Reglamento USS",
        seccion_o_articulo="Artículo 12",
        conversacion_completa=[
            ConversationMessage(role="human", content="¿Cómo realizo el trámite?"),
            ConversationMessage(role="gpt", content="Presentar solicitud."),
        ],
    )
    assert case.id == 1
    assert case.modulo == ModuleCategory.MATRICULA
    assert case.tipo == TurnType.MONOTURNO
    assert case.conversacion_completa is not None
    assert len(case.conversacion_completa) == 2


def test_inference_output_schema() -> None:
    citation = CitationSource(
        documento="Reglamento Académico 2024",
        articulo_o_seccion="Art. 45",
        url_publica="https://www.uss.edu.pe/reglamentos",
        similitud=0.95,
    )
    output = InferenceOutput(
        modelo_nombre="SipánGPT-RAG-STAIR",
        respuesta_generada="De acuerdo con el Reglamento Académico...",
        tiempo_total_ms=450.0,
        tiempo_busqueda_ms=120.0,
        tiempo_generacion_ms=330.0,
        tokens_totales=45,
        citas=[citation],
    )
    assert output.modelo_nombre == "SipánGPT-RAG-STAIR"
    assert len(output.citas) == 1
    assert output.citas[0].similitud == 0.95


def test_evaluation_schemas() -> None:
    metrics = BenchmarkSummaryMetrics(
        total_preguntas=50,
        exactitud_finetuned_pct=65.0,
        exactitud_rag_pct=92.0,
        alucinaciones_finetuned_count=12,
        alucinaciones_rag_count=2,
        latencia_media_finetuned_ms=480.0,
        latencia_media_rag_ms=850.0,
    )
    assert metrics.total_preguntas == 50
    assert metrics.exactitud_rag_pct > metrics.exactitud_finetuned_pct


def test_benchmark_case_multiturno_helpers() -> None:
    # 1. Monoturno normalizado con role='system'
    mono = BenchmarkCase(
        id=1,
        modulo=ModuleCategory.PAGOS,
        tipo=TurnType.MONOTURNO,
        pregunta_usuario="¿Cómo pago con Yape?",
        respuesta_esperada="Ingrese a la pasarela y elija Pago con Yape.",
        conversacion_completa=[
            ConversationMessage(role="system", content="Eres SipánGPT."),
            ConversationMessage(role="human", content="¿Cómo pago con Yape?"),
            ConversationMessage(role="gpt", content="Ingrese a la pasarela y elija Pago con Yape."),
        ],
    )
    assert len(mono.get_dialogue_turns()) == 2
    assert len(mono.get_inference_messages()) == 1
    assert mono.get_final_user_message() == "¿Cómo pago con Yape?"
    assert mono.format_for_judge() == "¿Cómo pago con Yape?"

    # 2. Multiturno normalizado con historial real (system + H1 + G1 + H2 + G2)
    multi = BenchmarkCase(
        id=6,
        modulo=ModuleCategory.CAMPUS_VIRTUAL,
        tipo=TurnType.MULTITURNO,
        pregunta_usuario="¿Cómo configuro la tarea? -> Ya estoy en Calificación, ¿qué valores pongo?",
        respuesta_esperada="Tipo: Puntuación, Máxima: 20, Método: Rúbrica.",
        conversacion_completa=[
            ConversationMessage(role="system", content="Eres SipánGPT."),
            ConversationMessage(role="human", content="¿Cómo configuro la tarea?"),
            ConversationMessage(role="gpt", content="¿Ya visualizas Calificación?"),
            ConversationMessage(role="human", content="Ya estoy en Calificación, ¿qué valores pongo?"),
            ConversationMessage(role="gpt", content="Tipo: Puntuación, Máxima: 20, Método: Rúbrica."),
        ],
    )
    multi_inf = multi.get_inference_messages()
    assert [m.role for m in multi_inf] == ["human", "gpt", "human"]
    assert multi.get_final_user_message() == "Ya estoy en Calificación, ¿qué valores pongo?"
    formatted = multi.format_for_judge()
    assert "[Historial de Conversación Previo]" in formatted
    assert "Usuario: ¿Cómo configuro la tarea?" in formatted
    assert "Asistente: ¿Ya visualizas Calificación?" in formatted
    assert "[Consulta Final del Usuario a Responder]" in formatted
    assert "Ya estoy en Calificación, ¿qué valores pongo?" in formatted

    # 3. Formato legado con system prompt guardado como role='gpt'
    legacy_multi = BenchmarkCase(
        id=8,
        modulo=ModuleCategory.MATRICULA,
        tipo=TurnType.MULTITURNO,
        pregunta_usuario="Necesito ayuda con mi matrícula",
        respuesta_esperada="¿Ya viste la advertencia?",
        conversacion_completa=[
            ConversationMessage(role="gpt", content="Eres SipánGPT."),
            ConversationMessage(role="human", content="Necesito ayuda con mi matrícula"),
            ConversationMessage(role="gpt", content="¿Ya viste la advertencia?"),
            ConversationMessage(role="human", content="Sí, ya hice clic en aceptar."),
            ConversationMessage(role="gpt", content="Ahora haga clic en Registrar Curso Integrado."),
        ],
    )
    assert [m.role for m in legacy_multi.get_dialogue_turns()] == ["human", "gpt", "human", "gpt"]
    assert [m.role for m in legacy_multi.get_inference_messages()] == ["human", "gpt", "human"]
    assert legacy_multi.get_final_user_message() == "Sí, ya hice clic en aceptar."

    # 4. Sin conversacion_completa (respaldo seguro)
    no_conv = BenchmarkCase(
        id=99,
        modulo=ModuleCategory.BIBLIOTECA,
        tipo=TurnType.MONOTURNO,
        pregunta_usuario="¿Cómo accedo a Scopus?",
        respuesta_esperada="Desde el Catálogo en Línea.",
        conversacion_completa=None,
    )
    assert [m.role for m in no_conv.get_inference_messages()] == ["human"]
    assert no_conv.get_final_user_message() == "¿Cómo accedo a Scopus?"
    assert no_conv.format_for_judge() == "¿Cómo accedo a Scopus?"


def test_ablation_schemas() -> None:
    case = BenchmarkCase(
        id=1,
        modulo=ModuleCategory.PAGOS,
        tipo=TurnType.MONOTURNO,
        pregunta_usuario="¿Cuánto cuesta la segunda matrícula?",
        respuesta_esperada="S/ 100 por curso presencial.",
    )
    out = InferenceOutput(
        modelo_nombre="gemini-4-hydrogen-ZeroShot",
        respuesta_generada="El monto aproximado depende del reglamento vigente.",
        tiempo_total_ms=1450.0,
        tiempo_busqueda_ms=0.0,
        tiempo_generacion_ms=1450.0,
        tokens_totales=12,
        citas=[],
    )
    judge = JudgeEvaluationOutput(
        analisis_comparativo="No indica el monto exacto.",
        omisiones_o_errores="Omite S/ 100.",
        alucinacion_detectada=False,
        veredicto=ScoreCategory.INCORRECTA,
    )
    item = AblationEvaluatedCase(
        caso=case,
        inferencia_zeroshot=out,
        score_zeroshot=ScoreCategory.INCORRECTA,
        judge_eval_zeroshot=judge,
        score_finetuned=ScoreCategory.INCORRECTA,
        score_rag=ScoreCategory.CORRECTA,
        latencia_finetuned_ms=11200.0,
        latencia_rag_ms=12400.0,
    )
    summary = AblationSummaryMetrics(
        total_preguntas=50,
        modelo_base="gemini-4-hydrogen",
        exactitud_zeroshot_pct=12.0,
        correctas_zeroshot=2,
        parciales_zeroshot=8,
        incorrectas_zeroshot=40,
        alucinaciones_explicitas_zeroshot_count=32,
        alucinaciones_zeroshot_count=41,
        latencia_media_zeroshot_ms=1850.0,
        exactitud_finetuned_pct=2.0,
        exactitud_rag_pct=77.0,
        alucinaciones_explicitas_finetuned_count=49,
        alucinaciones_explicitas_rag_count=4,
        latencia_media_finetuned_ms=11280.0,
        latencia_media_rag_ms=12460.0,
        ganancia_rag_sobre_mismo_modelo_pp=65.0,
        ganancia_modelo_base_sin_rag_pp=10.0,
    )
    assert item.score_zeroshot == ScoreCategory.INCORRECTA
    assert item.score_rag == ScoreCategory.CORRECTA
    assert summary.ganancia_rag_sobre_mismo_modelo_pp == 65.0
