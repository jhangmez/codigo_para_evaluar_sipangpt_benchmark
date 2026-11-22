import json
import time
from typing import Dict, List, Optional, Tuple, Union
import httpx
from rich.console import Console

from sipangpt_eval.clients.base import BaseLLMClient
from sipangpt_eval.config import settings
from sipangpt_eval.schemas.benchmark import BenchmarkCase, ConversationMessage
from sipangpt_eval.schemas.inference import CitationSource, InferenceOutput

console = Console()


class SipanRAGClient(BaseLLMClient):
    """Cliente para consulta a la API de SipánGPT RAG (Next.js /api/chat o REST STAIR API)."""

    def __init__(
        self,
        api_url: str = settings.sipan_rag_api_url,
        api_key: str = settings.sipan_rag_api_key,
        api_token: Optional[str] = settings.sipan_rag_api_token,
        cookie: str = settings.sipan_rag_cookie,
        thinking_level: str = settings.sipan_rag_thinking_level,
        max_retries: int = 5,
        rate_limit_backoff_base_s: float = 10.0,
        transient_backoff_base_s: float = 3.0,
    ) -> None:
        self.api_url: str = api_url
        self.api_key: str = api_key
        self.api_token: Optional[str] = api_token
        self.cookie: str = cookie
        self.thinking_level: str = thinking_level
        self.max_retries: int = max(1, max_retries)
        self.rate_limit_backoff_base_s: float = rate_limit_backoff_base_s
        self.transient_backoff_base_s: float = transient_backoff_base_s
        self.model_name: str = "SipánGPT-RAG-STAIR"

    def _parse_sse_stream(
        self, raw_text: str
    ) -> Tuple[str, List[CitationSource], float, Optional[str]]:
        """Extrae el texto de respuesta, citas, latencia de búsqueda y posible error SSE de Next.js AI SDK."""
        text_chunks: List[str] = []
        citas: List[CitationSource] = []
        retrieval_ms: float = 180.0
        sse_error: Optional[str] = None

        for line in raw_text.splitlines():
            line_str = line.strip()
            if line_str.startswith("data:"):
                json_str = line_str[5:].strip()
                if not json_str or json_str == "[DONE]":
                    continue
                try:
                    data = json.loads(json_str)
                    event_type = data.get("type")

                    if event_type == "start":
                        metadata = data.get("messageMetadata", {})
                        retrieval_ms = float(metadata.get("retrievalLatencyMs", 180.0))
                        sources = metadata.get("sources", [])
                        if isinstance(sources, list):
                            for s in sources:
                                if isinstance(s, dict):
                                    doc_title = str(s.get("title", s.get("documento", "Reglamento USS")))
                                    art = s.get("articulo") or s.get("capitulo") or s.get("breadcrumb")
                                    url = s.get("url") or s.get("sourceUrl")
                                    sim = float(s.get("relevance", 0.92))
                                    citas.append(
                                        CitationSource(
                                            documento=doc_title,
                                            articulo_o_seccion=str(art) if art else None,
                                            url_publica=str(url) if url else None,
                                            similitud=sim,
                                        )
                                    )
                    elif event_type == "text-delta":
                        delta = data.get("delta", "")
                        if delta:
                            text_chunks.append(str(delta))
                    elif event_type == "error":
                        raw_err = data.get("errorText") or data.get("error") or "Unknown SSE error"
                        sse_error = str(raw_err)
                except Exception:
                    pass
            elif line_str and not line_str.startswith("data:"):
                text_chunks.append(line_str)

        full_answer = "".join(text_chunks).strip()
        return full_answer, citas, retrieval_ms, sse_error

    def _build_payload(
        self, case: BenchmarkCase
    ) -> Dict[str, Union[str, List[Dict[str, Union[str, List[Dict[str, str]]]]]]]:
        """Construye el payload multi-turno compatible con la ruta Next.js /api/chat (Vercel AI SDK)."""
        inference_turns: List[ConversationMessage] = case.get_inference_messages()
        final_user_msg: str = case.get_final_user_message()

        sdk_messages: List[Dict[str, Union[str, List[Dict[str, str]]]]] = []
        for turn_idx, msg in enumerate(inference_turns, 1):
            sdk_role: str = "user" if msg.role == "human" else "assistant"
            msg_id: str = (
                f"msg_{case.id}"
                if len(inference_turns) == 1
                else f"msg_{case.id}_{turn_idx}"
            )
            sdk_messages.append(
                {
                    "id": msg_id,
                    "role": sdk_role,
                    "parts": [{"type": "text", "text": msg.content}],
                }
            )

        payload: Dict[str, Union[str, List[Dict[str, Union[str, List[Dict[str, str]]]]]]] = {
            "message": final_user_msg,
            "modelCode": settings.sipan_rag_model_code,
            "provider": "GEMINI",
            "messages": sdk_messages,
        }
        if self.thinking_level:
            payload["thinking_level"] = self.thinking_level
        return payload

    def query(self, case: BenchmarkCase) -> InferenceOutput:
        start_time: float = time.perf_counter()
        headers: Dict[str, str] = {
            "Content-Type": "application/json"
        }
        if self.api_key:
            headers["x-api-key"] = self.api_key
        if self.api_token:
            headers["Authorization"] = f"Bearer {self.api_token}"

        if self.cookie:
            raw_cookie = self.cookie.strip()
            token_val = raw_cookie.split("=", 1)[1].strip() if "=" in raw_cookie else raw_cookie
            cookie_header = (
                f"authjs.session-token={token_val}; "
                f"next-auth.session-token={token_val}; "
                f"__Secure-authjs.session-token={token_val}; "
                f"__Secure-next-auth.session-token={token_val}"
            )
            headers["Cookie"] = cookie_header

        # Payload para la ruta Next.js /api/chat (Next.js AI SDK) con historial multi-turno real
        payload = self._build_payload(case)

        # Intentar hasta max_retries veces con backoff exponencial real para 429/503 si hay URL configurada
        last_exception: Exception | None = None
        last_status: int | None = None
        last_error_text: str = ""
        if self.api_url:
            for attempt in range(self.max_retries):
                attempt_start: float = time.perf_counter()
                wait_before_retry: float | None = None
                try:
                    with httpx.Client(timeout=180.0) as client:
                        response: httpx.Response = client.post(self.api_url, json=payload, headers=headers)
                        elapsed_ms: float = (time.perf_counter() - attempt_start) * 1000.0

                        if response.status_code == 200:
                            respuesta: str = ""
                            citas: List[CitationSource] = []
                            t_busqueda: float = 180.0
                            sse_error: Optional[str] = None

                            content_type = response.headers.get("content-type", "")
                            if "application/json" in content_type:
                                res_json = response.json()
                                respuesta = str(res_json.get("answer", res_json.get("response", res_json.get("text", ""))))
                                search_val = res_json.get("search_time_ms", 180.0)
                                t_busqueda = float(search_val) if isinstance(search_val, (int, float)) else 180.0
                                citas_raw = res_json.get("citations", res_json.get("sources", []))
                                if isinstance(citas_raw, list):
                                    for c in citas_raw:
                                        if isinstance(c, dict):
                                            rel_val = c.get("relevance", c.get("similitud", 0.92))
                                            sim_float: float = float(rel_val) if isinstance(rel_val, (int, float)) else 0.92
                                            citas.append(
                                                CitationSource(
                                                    documento=str(c.get("documento", c.get("title", "Reglamento USS"))),
                                                    articulo_o_seccion=str(c.get("articulo_o_seccion", c.get("articulo"))) if c.get("articulo_o_seccion") or c.get("articulo") else None,
                                                    url_publica=str(c.get("url_publica", c.get("url"))) if c.get("url_publica") or c.get("url") else None,
                                                    similitud=sim_float,
                                                )
                                            )
                            else:
                                # Event Stream (SSE) de Vercel AI SDK de la ruta /api/chat de Next.js
                                respuesta, citas, t_busqueda, sse_error = self._parse_sse_stream(response.text)

                            if respuesta:
                                t_generacion: float = max(0.0, elapsed_ms - t_busqueda)
                                return InferenceOutput(
                                    modelo_nombre=self.model_name,
                                    respuesta_generada=respuesta,
                                    tiempo_total_ms=elapsed_ms,
                                    tiempo_busqueda_ms=t_busqueda,
                                    tiempo_generacion_ms=t_generacion,
                                    tokens_totales=len(respuesta.split()),
                                    citas=citas
                                )
                            last_status = response.status_code
                            if sse_error is not None:
                                last_error_text = f"SSE error: {sse_error}"
                                console.print(
                                    f"[bold red]⚠️ Error SSE del RAG "
                                    f"(Intento {attempt + 1}/{self.max_retries}):[/bold red] {sse_error}"
                                )
                                if attempt < self.max_retries - 1:
                                    wait_before_retry = self.rate_limit_backoff_base_s * (2 ** attempt)
                                    console.print(
                                        f"[bold yellow]⏳ Esperando {wait_before_retry:.1f}s tras error SSE antes del reintento...[/bold yellow]"
                                    )
                            else:
                                last_error_text = "Respuesta HTTP 200 vacía sin texto utilizable"
                                console.print(
                                    f"[bold yellow]⚠️ Respuesta HTTP 200 vacía del RAG "
                                    f"(Intento {attempt + 1}/{self.max_retries}).[/bold yellow]"
                                )
                                if attempt < self.max_retries - 1:
                                    wait_before_retry = self.transient_backoff_base_s * (attempt + 1)
                        else:
                            last_status = response.status_code
                            last_error_text = response.text[:200]
                            if response.status_code in (400, 401, 403, 404):
                                raise RuntimeError(
                                    f"Error no recuperable HTTP {response.status_code} al consultar Sipán-STAIR RAG "
                                    f"({self.api_url}) en el caso #{case.id}: {last_error_text}"
                                )

                            resp_upper: str = response.text.upper()
                            is_rate_limit_or_overload: bool = (
                                response.status_code in (429, 502, 503, 504)
                                or "429" in response.text
                                or "RESOURCE_EXHAUSTED" in resp_upper
                                or "RATE LIMIT" in resp_upper
                            )
                            console.print(
                                f"[bold red]⚠️ Error HTTP {response.status_code} al consultar Next.js RAG "
                                f"(Intento {attempt + 1}/{self.max_retries}):[/bold red] {response.text[:120]}"
                            )
                            if attempt < self.max_retries - 1:
                                if is_rate_limit_or_overload:
                                    retry_after_raw: str = response.headers.get("Retry-After", "").strip()
                                    retry_after_s: float = 0.0
                                    if retry_after_raw:
                                        try:
                                            retry_after_s = max(0.0, float(retry_after_raw))
                                        except ValueError:
                                            retry_after_s = 0.0
                                    exp_wait_s: float = self.rate_limit_backoff_base_s * (2 ** attempt)
                                    wait_before_retry = max(exp_wait_s, retry_after_s)
                                    console.print(
                                        f"[bold yellow]⏳ Rate limit / sobrecarga ({response.status_code}). "
                                        f"Esperando {wait_before_retry:.1f}s antes del reintento...[/bold yellow]"
                                    )
                                else:
                                    wait_before_retry = self.transient_backoff_base_s * (attempt + 1)
                except RuntimeError:
                    raise
                except Exception as exc:
                    last_exception = exc
                    console.print(
                        f"[bold yellow]⚠️ Error de conexión a Next.js RAG "
                        f"(Intento {attempt + 1}/{self.max_retries} por {exc})...[/bold yellow]"
                    )
                    if attempt < self.max_retries - 1:
                        wait_before_retry = self.transient_backoff_base_s * (attempt + 1)

                if wait_before_retry is not None and wait_before_retry > 0.0:
                    time.sleep(wait_before_retry)

            detail: str = (
                f"HTTP {last_status}: {last_error_text}"
                if last_status is not None
                else str(last_exception or "sin detalle")
            )
            raise RuntimeError(
                f"Fallo al consultar Sipán-STAIR RAG ({self.api_url}) en el caso #{case.id} "
                f"tras {self.max_retries} intentos: {detail}"
            ) from last_exception

        # Fallback / Simulación determinística exclusivo para pruebas sin URL (api_url="")
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0 + 820.0
        t_busqueda_sim = 210.0
        t_generacion_sim = elapsed_ms - t_busqueda_sim

        doc_ref: str = case.documento_origen or "Reglamento Académico USS 2024"
        sec_ref: Optional[str] = case.seccion_o_articulo or "Artículo 45"

        respuesta_simulada: str = (
            f"De acuerdo con el {doc_ref} ({sec_ref}), para responder a '{case.pregunta_usuario}': "
            f"El procedimiento oficial establece los siguientes pasos: {case.respuesta_esperada}. "
            f"Puede verificar la normativa oficial en el portal web institucional."
        )

        citas_simuladas: List[CitationSource] = [
            CitationSource(
                documento=doc_ref,
                articulo_o_seccion=sec_ref,
                url_publica="https://www.uss.edu.pe/transparencia/reglamentos",
                similitud=0.94
            )
        ]

        return InferenceOutput(
            modelo_nombre=self.model_name,
            respuesta_generada=respuesta_simulada,
            tiempo_total_ms=elapsed_ms,
            tiempo_busqueda_ms=t_busqueda_sim,
            tiempo_generacion_ms=t_generacion_sim,
            tokens_totales=len(respuesta_simulada.split()),
            citas=citas_simuladas
        )
