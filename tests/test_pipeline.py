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


def test_zeroshot_ablation_pipeline(tmp_path: Path) -> None:
    import json
    from dataclasses import dataclass
    from typing import Dict, List
    import pytest
    from sipangpt_eval.clients.gemini_zeroshot import GeminiZeroShotClient
    from sipangpt_eval.core.runner import SingleModelRunner
    from sipangpt_eval.reporting.charts import generate_ablation_reports_and_charts
    from sipangpt_eval.reporting.excel_generator import generate_ablation_excel
    from sipangpt_eval.schemas.benchmark import ModuleCategory, TurnType

    all_cases = load_local_benchmark_cases()
    # Seleccionar 1 caso representativo de cada uno de los 5 módulos + 1 multiturno
    selected_cases = []
    seen_mods: set[ModuleCategory] = set()
    for c in all_cases:
        if c.modulo not in seen_mods:
            selected_cases.append(c)
            seen_mods.add(c.modulo)
    multi_case = next(c for c in all_cases if c.tipo == TurnType.MULTITURNO)
    if all(c.id != multi_case.id for c in selected_cases):
        selected_cases.append(multi_case)

    # 1. Validar _build_contents en monoturno y multiturno (human -> user, gpt -> model)
    zs_mock_client = GeminiZeroShotClient(api_key="", model_name="gemini-4-hydrogen")
    mono_case = next(c for c in all_cases if c.tipo == TurnType.MONOTURNO)
    mono_contents = zs_mock_client._build_contents(mono_case)
    assert len(mono_contents) == 1
    assert mono_contents[0].role == "user"

    multi_contents = zs_mock_client._build_contents(multi_case)
    assert len(multi_contents) == 3
    assert [c.role for c in multi_contents] == ["user", "model", "user"]

    # Modo sin api_key devuelve simulación determinística sin citas
    sim_out = zs_mock_client.query(mono_case)
    assert sim_out.modelo_nombre == "gemini-4-hydrogen-ZeroShot"
    assert sim_out.citas == []
    assert sim_out.tiempo_busqueda_ms == 0.0

    # 2. Validar reintentos 429/503 y fail-fast 401 en GeminiZeroShotClient
    from dataclasses import field

    @dataclass
    class DummyUsage:
        candidates_token_count: int = 18

    @dataclass
    class DummyGenResponse:
        text: str
        usage_metadata: DummyUsage = field(default_factory=DummyUsage)

    zs_live_client = GeminiZeroShotClient(
        api_key="test-gemini-key",
        model_name="gemini-4-hydrogen",
        thinking_level="low",
        max_retries=4,
        rate_limit_backoff_base_s=10.0,
        transient_backoff_base_s=3.0,
    )
    assert zs_live_client._client is not None

    retry_sleeps: List[float] = []
    with (
        patch.object(
            zs_live_client._client.models,
            "generate_content",
            side_effect=[
                RuntimeError("429 RESOURCE_EXHAUSTED"),
                RuntimeError("503 UNAVAILABLE"),
                DummyGenResponse(text="Respuesta Zero-Shot de prueba"),
            ],
        ),
        patch("time.sleep", side_effect=lambda s: retry_sleeps.append(float(s))),
    ):
        ok_out = zs_live_client.query(mono_case)
    assert ok_out.respuesta_generada == "Respuesta Zero-Shot de prueba"
    assert ok_out.tokens_totales == 18
    assert ok_out.citas == []
    assert retry_sleeps == [10.0, 20.0]

    auth_sleeps: List[float] = []
    with (
        patch.object(
            zs_live_client._client.models,
            "generate_content",
            side_effect=RuntimeError("401 UNAUTHENTICATED"),
        ),
        patch("time.sleep", side_effect=lambda s: auth_sleeps.append(float(s))),
    ):
        with pytest.raises(RuntimeError, match="HTTP 401"):
            zs_live_client.query(mono_case)
    assert auth_sleeps == []

    # 3. SingleModelRunner: checkpointing y reanudación idempotente
    ablation_dir = tmp_path / "ablacion_zeroshot"
    single_runner = SingleModelRunner(
        client=zs_mock_client,
        results_dir=ablation_dir,
        output_filename="run_gemini_zeroshot.json",
        inter_case_delay_s=0.0,
    )
    zs_outs = single_runner.run(selected_cases, resume=False)
    assert len(zs_outs) == len(selected_cases)
    assert (ablation_dir / "run_gemini_zeroshot.json").exists()

    with patch.object(zs_mock_client, "query", wraps=zs_mock_client.query) as spy_zs:
        zs_reused = single_runner.run(selected_cases, resume=True)
    assert spy_zs.call_count == 0
    assert len(zs_reused) == len(selected_cases)

    # 4. Baseline mock en tmp_path + OpenAIBenchmarkScorer.evaluate_single_arm ciego
    baseline_dir = tmp_path / "baseline_mock"
    baseline_runner = BenchmarkRunner(
        LocalGemmaClient(api_url=""),
        SipanRAGClient(api_url=""),
        results_dir=baseline_dir,
        inter_case_delay_s=0.0,
    )
    baseline_runner.run_benchmark(selected_cases, resume=False)

    base_cache: Dict[str, Dict[str, object]] = {}
    for c in selected_cases:
        base_cache[f"case_{c.id}_ft"] = JudgeEvaluationOutput(
            analisis_comparativo="FT mock",
            omisiones_o_errores="Error FT",
            alucinacion_detectada=True,
            veredicto=ScoreCategory.INCORRECTA,
        ).model_dump(mode="json")
        base_cache[f"case_{c.id}_rag"] = JudgeEvaluationOutput(
            analisis_comparativo="RAG mock",
            omisiones_o_errores="Sin errores",
            alucinacion_detectada=False,
            veredicto=ScoreCategory.CORRECTA,
        ).model_dump(mode="json")
    (baseline_dir / "judge_evaluations_cache.json").write_text(
        json.dumps(base_cache, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    @dataclass
    class DummyResp:
        output_text: str
        status: str = "completed"

    captured_kwargs: List[Dict[str, object]] = []
    zs_judge_json = JudgeEvaluationOutput(
        analisis_comparativo="Falla por falta de manuales internos.",
        omisiones_o_errores="No conoce el flujo interno.",
        alucinacion_detectada=True,
        veredicto=ScoreCategory.PARCIAL,
    ).model_dump_json()

    def fake_create(**kwargs: object) -> DummyResp:
        captured_kwargs.append(kwargs)
        return DummyResp(output_text=zs_judge_json)

    scorer = OpenAIBenchmarkScorer(
        api_key="test-key",
        base_url="https://example.invalid/openai/v1",
        model_name="gpt-6.2-astra",
    )
    assert scorer._client is not None
    ablation_cache = ablation_dir / "ablation_judge_cache.json"

    with patch.object(scorer._client.responses, "create", side_effect=fake_create):
        eval_cases, ab_metrics = scorer.evaluate_single_arm(
            cases=selected_cases,
            candidate_outputs=zs_reused,
            cache_file_path=ablation_cache,
            modelo_base="gemini-4-hydrogen",
            cache_key_suffix="zeroshot",
            baseline_dir=baseline_dir,
            sleep_seconds=0.0,
        )
        assert len(captured_kwargs) == len(selected_cases)
        for call_kw in captured_kwargs:
            assert "temperature" not in call_kw
            prompt_text = str(call_kw.get("input", ""))
            assert "ZeroShot" not in prompt_text
            assert "Sipán-STAIR" not in prompt_text

        # Segunda pasada reutiliza caché sin nuevas llamadas
        eval_cached, ab_metrics_cached = scorer.evaluate_single_arm(
            cases=selected_cases,
            candidate_outputs=zs_reused,
            cache_file_path=ablation_cache,
            modelo_base="gemini-4-hydrogen",
            cache_key_suffix="zeroshot",
            baseline_dir=baseline_dir,
            sleep_seconds=0.0,
        )
        assert len(captured_kwargs) == len(selected_cases)

    assert len(eval_cases) == len(eval_cached) == len(selected_cases)
    assert ab_metrics.exactitud_zeroshot_pct == 50.0
    assert ab_metrics.exactitud_finetuned_pct == 0.0
    assert ab_metrics.exactitud_rag_pct == 100.0
    assert ab_metrics.ganancia_rag_sobre_mismo_modelo_pp == 50.0
    assert ab_metrics.ganancia_modelo_base_sin_rag_pp == 50.0
    assert ab_metrics_cached == ab_metrics

    # 5. Reportes Excel, gráficos 300 DPI y tabla Markdown aislados en tmp_path
    excel_file = ablation_dir / "matriz_ablacion_zeroshot.xlsx"
    generate_ablation_excel(eval_cases, ab_metrics, output_path=excel_file)
    assert excel_file.exists()

    acc_file = tmp_path / "reports" / "figures" / "ablacion_exactitud_comparada.png"
    lat_file = tmp_path / "reports" / "figures" / "ablacion_latencia_boxplots.png"
    tab_file = tmp_path / "reports" / "tables" / "tabla_ablacion_ceteris_paribus.md"

    generate_ablation_reports_and_charts(
        ab_metrics,
        eval_cases,
        accuracy_path=acc_file,
        latency_path=lat_file,
        table_path=tab_file,
        judge_name="gpt-6.2-astra (Azure OpenAI)",
    )
    assert acc_file.exists()
    assert lat_file.exists()
    assert tab_file.exists()
    md_text = tab_file.read_text(encoding="utf-8")
    assert "Descomposición Matemática" in md_text
    assert "+50.00 pp" in md_text


def test_heldout_25_schema_and_two_way_reporting(tmp_path: Path) -> None:
    from dataclasses import dataclass
    from typing import Dict, List
    from sipangpt_eval.clients.gemini_zeroshot import GeminiZeroShotClient
    from sipangpt_eval.core.runner import SingleModelRunner
    from sipangpt_eval.reporting.charts import generate_ablation_reports_and_charts
    from sipangpt_eval.reporting.excel_generator import generate_ablation_excel
    from sipangpt_eval.schemas.benchmark import ModuleCategory, TurnType

    heldout_path = Path("data/ground_truth/benchmark_heldout_25.jsonl")
    cases = load_local_benchmark_cases(heldout_path)
    assert len(cases) == 25

    mod_counts: Dict[ModuleCategory, int] = {}
    for c in cases:
        mod_counts[c.modulo] = mod_counts.get(c.modulo, 0) + 1
        assert c.conversacion_completa is not None
        assert c.conversacion_completa[0].role == "system"
    assert len(mod_counts) == 5
    assert all(cnt == 5 for cnt in mod_counts.values())
    assert sum(1 for c in cases if c.tipo == TurnType.MONOTURNO) == 17
    assert sum(1 for c in cases if c.tipo == TurnType.MULTITURNO) == 8

    # Seleccionar 1 caso por cada uno de los 5 módulos para validar flujo 2-vías en tmp_path
    sample_5 = [next(c for c in cases if c.modulo == mod) for mod in ModuleCategory]

    rag_dir = tmp_path / "heldout_mock"
    runner = BenchmarkRunner(
        LocalGemmaClient(api_url=""),
        SipanRAGClient(api_url=""),
        results_dir=rag_dir,
        inter_case_delay_s=0.0,
    )
    _, rag_outs = runner.run_benchmark(
        sample_5,
        resume=False,
        only_rag=True,
        allow_missing_gemma=True,
    )
    assert (rag_dir / "run_sipan_stair_rag.json").exists()
    assert not (rag_dir / "run_gemma4_finetuned.json").exists()

    zs_runner = SingleModelRunner(
        GeminiZeroShotClient(api_key="", model_name="gemini-4-hydrogen"),
        results_dir=rag_dir,
        output_filename="run_gemini_zeroshot.json",
        inter_case_delay_s=0.0,
    )
    zs_outs = zs_runner.run(sample_5, resume=False)

    @dataclass
    class DummyResp:
        output_text: str
        status: str = "completed"

    verdicts: List[str] = []
    for _ in sample_5:
        verdicts.append(
            JudgeEvaluationOutput(
                analisis_comparativo="Zero-Shot omite datos internos.",
                omisiones_o_errores="Faltan datos oficiales.",
                alucinacion_detectada=True,
                veredicto=ScoreCategory.INCORRECTA,
            ).model_dump_json()
        )
        verdicts.append(
            JudgeEvaluationOutput(
                analisis_comparativo="RAG cubre todo.",
                omisiones_o_errores="Ninguna.",
                alucinacion_detectada=False,
                veredicto=ScoreCategory.CORRECTA,
            ).model_dump_json()
        )

    scorer = OpenAIBenchmarkScorer(
        api_key="test-key",
        base_url="https://example.invalid/openai/v1",
        model_name="gpt-6.2-astra",
    )
    assert scorer._client is not None
    it = iter(verdicts)
    with patch.object(
        scorer._client.responses,
        "create",
        side_effect=lambda **_kw: DummyResp(output_text=next(it)),
    ):
        eval_cases, metrics = scorer.evaluate_heldout(
            cases=sample_5,
            zeroshot_outputs=zs_outs,
            rag_outputs=rag_outs,
            gemma_outputs=None,
            cache_file_path=rag_dir / "heldout_judge_cache.json",
            sleep_seconds=0.0,
        )

    assert metrics.exactitud_finetuned_pct is None
    assert metrics.exactitud_zeroshot_pct == 0.0
    assert metrics.exactitud_rag_pct == 100.0
    assert metrics.ganancia_rag_sobre_mismo_modelo_pp == 100.0

    excel_file = rag_dir / "matriz_heldout_ciego.xlsx"
    generate_ablation_excel(eval_cases, metrics, output_path=excel_file)
    assert excel_file.exists()

    acc_file = tmp_path / "figures" / "heldout_exactitud.png"
    lat_file = tmp_path / "figures" / "heldout_latencia.png"
    tab_file = tmp_path / "tables" / "tabla_heldout.md"
    generate_ablation_reports_and_charts(
        metrics,
        eval_cases,
        accuracy_path=acc_file,
        latency_path=lat_file,
        table_path=tab_file,
        judge_name="gpt-6.2-astra (Azure OpenAI)",
        title_prefix="Evaluación Ciega Held-Out por Módulo Académico",
    )
    assert acc_file.exists()
    assert lat_file.exists()
    assert tab_file.exists()
    md_text = tab_file.read_text(encoding="utf-8")
    assert "Evaluación Ciega *Held-Out* (2 Vías" in md_text
    assert "+100.00 pp" in md_text
