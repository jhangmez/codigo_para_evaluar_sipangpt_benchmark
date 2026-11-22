from pathlib import Path
from unittest.mock import patch
from sipangpt_eval.clients.local_gemma import LocalGemmaClient
from sipangpt_eval.clients.sipan_rag import SipanRAGClient
from sipangpt_eval.core.openai_scorer import (
    OpenAIBenchmarkScorer,
    compute_inter_judge_agreement,
)
from sipangpt_eval.core.runner import BenchmarkRunner
from sipangpt_eval.core.scorer import BenchmarkScorer
from sipangpt_eval.extraction.hf_loader import load_local_benchmark_cases
from sipangpt_eval.reporting.charts import (
    _format_es_axis_tick,
    _format_es_number,
    generate_all_reports_and_charts,
)
from sipangpt_eval.reporting.excel_generator import generate_comparative_excel
from sipangpt_eval.schemas.evaluation import JudgeEvaluationOutput, ScoreCategory


def test_full_evaluation_pipeline(tmp_path: Path) -> None:
    # 1. Extraer casos desde JSONL local sin mutar data/results
    cases = load_local_benchmark_cases()
    assert len(cases) == 50

    # Contar monoturno vs multiturno
    monoturno_count = sum(1 for c in cases if c.tipo.value == "monoturno")
    multiturno_count = sum(1 for c in cases if c.tipo.value == "multiturno")
    assert monoturno_count + multiturno_count == 50
    assert monoturno_count >= 30
    assert multiturno_count >= 10

    # 2. Correr inferencia con clientes de prueba/mock fallback
    gemma_client = LocalGemmaClient(api_url="")
    rag_client = SipanRAGClient(api_url="")
    runner = BenchmarkRunner(
        gemma_client, rag_client, results_dir=tmp_path / "results", inter_case_delay_s=0.0
    )

    outs_ft, outs_rag = runner.run_benchmark(cases[:3])
    assert len(outs_ft) == 3
    assert len(outs_rag) == 3

    # 3. Evaluar y calificar usando mock para pruebas unitarias rápidas
    mock_judge = JudgeEvaluationOutput(
        analisis_comparativo="Prueba unitaria correcta",
        omisiones_o_errores="Sin omisiones",
        alucinacion_detectada=False,
        veredicto=ScoreCategory.CORRECTA,
    )

    with patch.object(BenchmarkScorer, "evaluate_with_llm_judge", return_value=mock_judge):
        scorer = BenchmarkScorer()
        pairs, metrics = scorer.evaluate_all(
            cases[:3],
            outs_ft[:3],
            outs_rag[:3],
            cache_file_path=tmp_path / "results" / "judge_evaluations_cache.json",
        )
        assert len(pairs) == 3
        assert metrics.total_preguntas == 3

    # 4. Generar Excel
    excel_file = tmp_path / "results" / "matriz_comparativa_final.xlsx"
    generate_comparative_excel(pairs, metrics, output_path=excel_file)
    assert excel_file.exists()

    # 5. Generar reportes y gráficos en directorio temporal
    fig_dir = tmp_path / "reports" / "figures"
    tab_dir = tmp_path / "reports" / "tables"
    fig_dir.mkdir(parents=True, exist_ok=True)
    tab_dir.mkdir(parents=True, exist_ok=True)

    acc_file = fig_dir / "curva_exactitud_comparada.png"
    lat_file = fig_dir / "latencia_boxplots.png"
    tab_file = tab_dir / "tabla_exactitud_50_preguntas.md"
    jev_acc_file = fig_dir / "jev_exactitud_comparada.png"
    jev_qual_file = fig_dir / "jev_calidad_tecnica.png"

    generate_all_reports_and_charts(
        metrics,
        pairs,
        accuracy_path=acc_file,
        latency_path=lat_file,
        table_path=tab_file,
        jev_accuracy_path=jev_acc_file,
        jev_quality_path=jev_qual_file,
    )
    assert acc_file.exists()
    assert lat_file.exists()
    assert tab_file.exists()
    assert jev_acc_file.exists()
    assert jev_qual_file.exists()


def test_jev_evaluation_pipeline(tmp_path: Path) -> None:
    from sipangpt_eval.core.jev_scorer import JevScorer
    from sipangpt_eval.reporting.excel_generator import generate_jev_comparative_excel
    from sipangpt_eval.schemas.evaluation import JevEvaluationOutput

    cases = load_local_benchmark_cases()[:2]
    gemma_client = LocalGemmaClient(api_url="")
    rag_client = SipanRAGClient(api_url="")
    runner = BenchmarkRunner(
        gemma_client, rag_client, results_dir=tmp_path / "results", inter_case_delay_s=0.0
    )
    outs_ft, outs_rag = runner.run_benchmark(cases)

    mock_jev = JevEvaluationOutput(
        veredicto=ScoreCategory.CORRECTA,
        veredicto_choice="C",
        veredicto_confianza=0.95,
        veredicto_probabilidades={"C": 0.95, "P": 0.04, "I": 0.01},
        alucinacion_detectada=False,
        alucinacion_probabilidad=0.02,
        calidad_score=2.85,
        calidad_confianza=0.90,
        latencia_ms=450.0,
    )

    with patch.object(JevScorer, "evaluate_with_jev", return_value=mock_jev):
        scorer = JevScorer(api_key="mock_key")
        pairs, j_metrics = scorer.evaluate_all(
            cases, outs_ft, outs_rag, cache_file_path=tmp_path / "results" / "jev_cache.json"
        )
        assert len(pairs) == 2
        assert j_metrics.total_preguntas == 2
        assert j_metrics.exactitud_finetuned_pct == 100.0
        assert j_metrics.exactitud_rag_pct == 100.0

    excel_file = tmp_path / "results" / "matriz_evaluacion_jev.xlsx"
    generate_jev_comparative_excel(pairs, j_metrics, output_path=excel_file)
    assert excel_file.exists()


def test_openai_reevaluation_pipeline(tmp_path: Path) -> None:
    from dataclasses import dataclass
    from typing import Dict, List

    @dataclass
    class DummyResponse:
        output_text: str
        status: str = "completed"

    cases = load_local_benchmark_cases()[:3]
    gemma_client = LocalGemmaClient(api_url="")
    rag_client = SipanRAGClient(api_url="")
    saved_dir = tmp_path / "tanda_4_mock"
    runner = BenchmarkRunner(
        gemma_client, rag_client, results_dir=saved_dir, inter_case_delay_s=0.0
    )
    runner.run_benchmark(cases)

    # Cargar salidas sin re-inferencia
    loaded_ft, loaded_rag = BenchmarkRunner.load_saved_outputs(saved_dir)
    assert len(loaded_ft) == 3
    assert len(loaded_rag) == 3

    captured_kwargs: List[Dict[str, object]] = []
    sample_json = JudgeEvaluationOutput(
        analisis_comparativo="Evaluación ciega verificada contra Ground Truth.",
        omisiones_o_errores="Ninguna.",
        alucinacion_detectada=False,
        veredicto=ScoreCategory.CORRECTA,
    ).model_dump_json()

    def fake_create(**kwargs: object) -> DummyResponse:
        captured_kwargs.append(kwargs)
        return DummyResponse(output_text=sample_json)

    scorer = OpenAIBenchmarkScorer(
        api_key="test-key",
        base_url="https://example.invalid/openai/v1",
        model_name="gpt-6.2-astra",
    )
    assert scorer._client is not None

    cache_file = tmp_path / "tanda_5_mock" / "judge_evaluations_cache.json"
    with patch.object(scorer._client.responses, "create", side_effect=fake_create):
        pairs, metrics = scorer.evaluate_all(
            cases,
            loaded_ft,
            loaded_rag,
            cache_file_path=cache_file,
            sleep_seconds=0.0,
        )
        assert len(captured_kwargs) == 6
        for call_kw in captured_kwargs:
            assert "temperature" not in call_kw
            prompt_text = str(call_kw.get("input", ""))
            assert "Sipán-STAIR RAG" not in prompt_text
            assert "Gemma-4 Fine-Tuned" not in prompt_text

        # Segunda pasada debe reutilizar 100% el caché sin nuevas llamadas
        pairs_cached, metrics_cached = scorer.evaluate_all(
            cases,
            loaded_ft,
            loaded_rag,
            cache_file_path=cache_file,
            sleep_seconds=0.0,
        )
        assert len(captured_kwargs) == 6

    assert len(pairs) == 3
    assert len(pairs_cached) == 3
    assert metrics.exactitud_rag_pct == 100.0
    assert metrics_cached.exactitud_rag_pct == 100.0
    assert all(p.jev_eval_finetuned is None and p.jev_eval_rag is None for p in pairs)
    assert cache_file.exists()

    excel_file = tmp_path / "tanda_5_mock" / "matriz_comparativa_final.xlsx"
    generate_comparative_excel(pairs, metrics, output_path=excel_file)
    assert excel_file.exists()

    fig_dir = tmp_path / "reports" / "figures" / "tanda_5"
    tab_dir = tmp_path / "reports" / "tables" / "tanda_5"
    acc_file = fig_dir / "curva_exactitud_comparada.png"
    lat_file = fig_dir / "latencia_boxplots.png"
    tab_file = tab_dir / "tabla_exactitud_50_preguntas.md"

    generate_all_reports_and_charts(
        metrics,
        pairs,
        accuracy_path=acc_file,
        latency_path=lat_file,
        table_path=tab_file,
        judge_name="gpt-6.2-astra (Azure OpenAI)",
        judge_label="Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)",
        judge_short_name="Juez LLM Independiente gpt-6.2-astra (Evaluación Ciega, Azure OpenAI)",
    )
    assert acc_file.exists()
    assert lat_file.exists()
    assert tab_file.exists()
    assert "gpt-6.2-astra" in tab_file.read_text(encoding="utf-8")

    # Validar cálculo de concordancia inter-juez y Cohen's kappa
    ref_map = {
        "case_1_ft": ScoreCategory.INCORRECTA,
        "case_2_ft": ScoreCategory.CORRECTA,
        "case_1_rag": ScoreCategory.CORRECTA,
        "case_2_rag": ScoreCategory.PARCIAL,
    }
    new_map = {
        "case_1_ft": ScoreCategory.INCORRECTA,
        "case_2_ft": ScoreCategory.CORRECTA,
        "case_1_rag": ScoreCategory.CORRECTA,
        "case_2_rag": ScoreCategory.PARCIAL,
    }
    matched, total, pct, kappa = compute_inter_judge_agreement(ref_map, new_map)
    assert (matched, total, pct, kappa) == (4, 4, 100.0, 1.0)

    # Validar formato de coma decimal española en etiquetas y ejes
    assert _format_es_number(99.0, 1, "%") == "99,0%"
    assert _format_es_number(13.64, 1, "s") == "13,6s"
    assert _format_es_number(0.7833, 4, "") == "0,7833"
    assert _format_es_axis_tick(1.5) == "1,5"
    assert _format_es_axis_tick(20.0) == "20"


def test_clients_fail_fast_when_api_url_configured() -> None:
    import httpx
    import pytest

    case = load_local_benchmark_cases()[0]

    with (
        patch("httpx.Client.post", side_effect=httpx.ConnectError("connection refused")),
        patch("time.sleep", return_value=None),
    ):
        rag_client = SipanRAGClient(api_url="http://127.0.0.1:9999/api/chat")
        with pytest.raises(RuntimeError, match="Sipán-STAIR RAG"):
            rag_client.query(case)

        gemma_client = LocalGemmaClient(api_url="http://127.0.0.1:9999/api/generate")
        with pytest.raises(RuntimeError, match="Gemma-4 Fine-Tuned"):
            gemma_client.query(case)

    # Modo sin URL (api_url="") sigue devolviendo simulación determinística para tests unitarios
    mock_rag = SipanRAGClient(api_url="").query(case)
    mock_gemma = LocalGemmaClient(api_url="").query(case)
    assert mock_rag.respuesta_generada
    assert mock_gemma.respuesta_generada


def test_rag_backoff_and_runner_pacing(tmp_path: Path) -> None:
    import httpx
    import pytest
    from typing import List

    cases = load_local_benchmark_cases()[:2]
    rag_client = SipanRAGClient(
        api_url="http://127.0.0.1:9999/api/chat",
        max_retries=5,
        rate_limit_backoff_base_s=10.0,
        transient_backoff_base_s=3.0,
    )

    responses: List[httpx.Response] = [
        httpx.Response(429, text='{"error":"RESOURCE_EXHAUSTED"}'),
        httpx.Response(503, text="Service Unavailable"),
        httpx.Response(
            200,
            headers={"content-type": "application/json"},
            json={"answer": "Respuesta completa del RAG", "search_time_ms": 150.0, "citations": []},
        ),
    ]
    recorded_sleeps: List[float] = []

    with (
        patch("httpx.Client.post", side_effect=responses),
        patch("time.sleep", side_effect=lambda s: recorded_sleeps.append(float(s))),
    ):
        out = rag_client.query(cases[0])

    assert out.respuesta_generada == "Respuesta completa del RAG"
    assert recorded_sleeps == [10.0, 20.0]

    # Error 401 debe fallar rápido sin reintentos ni esperas
    auth_sleeps: List[float] = []
    with (
        patch("httpx.Client.post", return_value=httpx.Response(401, text="Unauthorized")),
        patch("time.sleep", side_effect=lambda s: auth_sleeps.append(float(s))),
    ):
        with pytest.raises(RuntimeError, match="HTTP 401"):
            rag_client.query(cases[0])
    assert auth_sleeps == []

    # Verificar pausa entre consultas reales en BenchmarkRunner (2.5s solo entre casos no cacheados)
    runner = BenchmarkRunner(
        LocalGemmaClient(api_url=""),
        SipanRAGClient(api_url=""),
        results_dir=tmp_path / "pacing_results",
        inter_case_delay_s=2.5,
    )
    runner_sleeps: List[float] = []
    with patch("time.sleep", side_effect=lambda s: runner_sleeps.append(float(s))):
        runner.run_benchmark(cases, resume=False)
    assert runner_sleeps == [2.5]

    # Segunda corrida desde caché no debe dormir
    cached_sleeps: List[float] = []
    with patch("time.sleep", side_effect=lambda s: cached_sleeps.append(float(s))):
        runner.run_benchmark(cases, resume=True)
    assert cached_sleeps == []

    # Verificar manejo de evento SSE error dentro de HTTP 200 (Vercel AI SDK) con backoff exponencial
    sse_err_body = (
        'data: {"type":"start","messageMetadata":{"retrievalLatencyMs":4500,"sources":[]}}\n\n'
        'data: {"type":"error","errorText":"An error occurred."}\n\n'
        "data: [DONE]\n"
    )
    sse_responses: List[httpx.Response] = [
        httpx.Response(200, headers={"content-type": "text/event-stream"}, text=sse_err_body),
        httpx.Response(
            200,
            headers={"content-type": "application/json"},
            json={"answer": "Recuperado tras error SSE", "search_time_ms": 200.0, "citations": []},
        ),
    ]
    sse_sleeps: List[float] = []
    with (
        patch("httpx.Client.post", side_effect=sse_responses),
        patch("time.sleep", side_effect=lambda s: sse_sleeps.append(float(s))),
    ):
        sse_out = rag_client.query(cases[0])
    assert sse_out.respuesta_generada == "Recuperado tras error SSE"
    assert sse_sleeps == [10.0]


def test_multiturno_normalization_clients_and_judge(tmp_path: Path) -> None:
    from dataclasses import dataclass
    from typing import Dict, List
    from sipangpt_eval.extraction.hf_loader import normalize_benchmark_case
    from sipangpt_eval.schemas.benchmark import (
        BenchmarkCase,
        ConversationMessage,
        ModuleCategory,
        TurnType,
    )

    # 1. Normalización idempotente y verificación de los 50 casos oficiales locales
    cases = load_local_benchmark_cases()
    mono_cases = [c for c in cases if c.tipo == TurnType.MONOTURNO]
    multi_cases = [c for c in cases if c.tipo == TurnType.MULTITURNO]
    assert len(mono_cases) == 34
    assert len(multi_cases) == 16
    for mc in multi_cases:
        turns = mc.get_dialogue_turns()
        assert len(turns) == 4
        assert mc.respuesta_esperada == turns[-1].content
        assert len(mc.get_inference_messages()) == 3
        assert mc.conversacion_completa is not None
        assert mc.conversacion_completa[0].role == "system"

    legacy_case = BenchmarkCase(
        id=6,
        modulo=ModuleCategory.CAMPUS_VIRTUAL,
        tipo=TurnType.MULTITURNO,
        pregunta_usuario="Pregunta inicial",
        respuesta_esperada="Pregunta aclaratoria inicial",
        conversacion_completa=[
            ConversationMessage(role="gpt", content="Eres SipánGPT."),
            ConversationMessage(role="human", content="Pregunta inicial"),
            ConversationMessage(role="gpt", content="Pregunta aclaratoria inicial"),
            ConversationMessage(role="human", content="Respuesta del estudiante"),
            ConversationMessage(role="gpt", content="Solución operativa final."),
        ],
    )
    norm_once = normalize_benchmark_case(legacy_case)
    norm_twice = normalize_benchmark_case(norm_once)
    assert norm_once == norm_twice
    assert norm_once.conversacion_completa is not None
    assert norm_once.conversacion_completa[0].role == "system"
    assert norm_once.pregunta_usuario == "Pregunta inicial -> Respuesta del estudiante"
    assert norm_once.respuesta_esperada == "Solución operativa final."

    # 2. Payloads en SipanRAGClient (monoturno vs multiturno Vercel AI SDK)
    rag_client = SipanRAGClient(api_url="")
    mono_payload = rag_client._build_payload(mono_cases[0])
    mono_sdk_msgs = mono_payload["messages"]
    assert isinstance(mono_sdk_msgs, list)
    assert len(mono_sdk_msgs) == 1
    assert mono_payload["message"] == mono_cases[0].get_final_user_message()

    multi_payload = rag_client._build_payload(norm_once)
    multi_sdk_msgs = multi_payload["messages"]
    assert isinstance(multi_sdk_msgs, list)
    assert len(multi_sdk_msgs) == 3
    assert [m["role"] for m in multi_sdk_msgs] == ["user", "assistant", "user"]
    assert multi_payload["message"] == "Respuesta del estudiante"

    # 3. Payloads en LocalGemmaClient (OpenAI /v1/chat/completions, Ollama /api/chat y /api/generate)
    gemma_client = LocalGemmaClient(api_url="")
    openai_payload = gemma_client._build_payload(
        norm_once, is_openai_format=True, is_ollama_chat=False
    )
    openai_msgs = openai_payload["messages"]
    assert isinstance(openai_msgs, list)
    assert [m["role"] for m in openai_msgs] == ["system", "user", "assistant", "user"]

    ollama_chat_payload = gemma_client._build_payload(
        norm_once, is_openai_format=False, is_ollama_chat=True
    )
    assert isinstance(ollama_chat_payload["messages"], list)
    assert len(ollama_chat_payload["messages"]) == 4

    ollama_gen_payload = gemma_client._build_payload(
        norm_once, is_openai_format=False, is_ollama_chat=False
    )
    gen_prompt = str(ollama_gen_payload["prompt"])
    assert "Usuario: Pregunta inicial" in gen_prompt
    assert "Asistente: Pregunta aclaratoria inicial" in gen_prompt
    assert "Usuario: Respuesta del estudiante" in gen_prompt

    # 4. Juez ciego OpenAIBenchmarkScorer recibe historial previo + consulta final sin filtrar nombre de modelo
    @dataclass
    class DummyResp:
        output_text: str
        status: str = "completed"

    captured_prompts: List[str] = []
    valid_judge_json = JudgeEvaluationOutput(
        analisis_comparativo="Evalúa turno final con contexto previo.",
        omisiones_o_errores="Ninguna.",
        alucinacion_detectada=False,
        veredicto=ScoreCategory.CORRECTA,
    ).model_dump_json()

    def fake_create(**kwargs: object) -> DummyResp:
        captured_prompts.append(str(kwargs.get("input", "")))
        return DummyResp(output_text=valid_judge_json)

    scorer = OpenAIBenchmarkScorer(
        api_key="test-key",
        base_url="https://example.invalid/openai/v1",
        model_name="gpt-6.2-astra",
    )
    assert scorer._client is not None
    runner = BenchmarkRunner(
        gemma_client,
        rag_client,
        results_dir=tmp_path / "judge_ctx",
        inter_case_delay_s=0.0,
    )
    mixed_cases = [mono_cases[0], multi_cases[0]]
    outs_ft, outs_rag = runner.run_benchmark(mixed_cases, resume=False)
    with patch.object(scorer._client.responses, "create", side_effect=fake_create):
        scorer.evaluate_all(
            mixed_cases,
            outs_ft,
            outs_rag,
            cache_file_path=tmp_path / "judge_ctx" / "cache.json",
            sleep_seconds=0.0,
        )
    assert len(captured_prompts) == 4
    # Monoturno no agrega bloque de historial; multiturno sí agrega historial y consulta final
    assert "[Historial de Conversación Previo]" not in captured_prompts[0]
    assert "[Historial de Conversación Previo]" in captured_prompts[2]
    assert "[Consulta Final del Usuario a Responder]" in captured_prompts[2]
    for p in captured_prompts:
        assert "Sipán-STAIR RAG" not in p
        assert "Gemma-4 Fine-Tuned" not in p

    # 5. Runner refresh_multiturno=True preserva monoturno y re-ejecuta únicamente multiturno
    with (
        patch.object(gemma_client, "query", wraps=gemma_client.query) as spy_ft,
        patch.object(rag_client, "query", wraps=rag_client.query) as spy_rag,
    ):
        runner.run_benchmark(
            mixed_cases,
            resume=True,
            only_rag=True,
            refresh_multiturno=True,
        )
    assert spy_ft.call_count == 0
    assert spy_rag.call_count == 1
    called_case_obj = spy_rag.call_args.args[0]
    assert called_case_obj.id == multi_cases[0].id
