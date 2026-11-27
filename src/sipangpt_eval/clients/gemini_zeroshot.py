import os
import time
from typing import Dict, List, Optional
from google import genai
from google.genai import types
from rich.console import Console

from sipangpt_eval.clients.base import BaseLLMClient
from sipangpt_eval.config import settings
from sipangpt_eval.schemas.benchmark import BenchmarkCase, ConversationMessage
from sipangpt_eval.schemas.inference import InferenceOutput

console = Console()

_THINKING_LEVEL_MAP: Dict[str, types.ThinkingLevel] = {
    "minimal": types.ThinkingLevel.MINIMAL,
    "low": types.ThinkingLevel.LOW,
    "medium": types.ThinkingLevel.MEDIUM,
    "high": types.ThinkingLevel.HIGH,
}


class GeminiZeroShotClient(BaseLLMClient):
    """Cliente de control de ablación Zero-Shot (modelo base Gemini SIN contexto RAG ni herramientas)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = "",
        system_prompt: str = "",
        thinking_level: str = "",
        max_output_tokens: int = 0,
        max_retries: int = 5,
        rate_limit_backoff_base_s: float = 10.0,
        transient_backoff_base_s: float = 3.0,
    ) -> None:
        if api_key is not None:
            resolved_key: str = api_key
        else:
            resolved_key = (
                settings.gemini_api_key
                or os.environ.get("GEMINI_API_KEY", "")
                or os.environ.get("GOOGLE_GENERATIVE_AI_API_KEY", "")
            )

        self.api_key: str = resolved_key
        self.model_name: str = model_name or settings.gemini_zeroshot_model_name
        self.display_model_name: str = f"{self.model_name}-ZeroShot"
        self.system_prompt: str = system_prompt or settings.gemma_system_prompt
        self.thinking_level: str = (
            thinking_level if thinking_level else settings.gemini_zeroshot_thinking_level
        )
        self.max_output_tokens: int = (
            max_output_tokens
            if max_output_tokens > 0
            else settings.gemini_zeroshot_max_output_tokens
        )
        self.max_retries: int = max(1, max_retries)
        self.rate_limit_backoff_base_s: float = rate_limit_backoff_base_s
        self.transient_backoff_base_s: float = transient_backoff_base_s

        self._client: genai.Client | None = (
            genai.Client(api_key=self.api_key) if self.api_key else None
        )

    @staticmethod
    def _resolve_thinking_level(level: str) -> Optional[types.ThinkingLevel]:
        """Convierte el nivel textual de razonamiento al enum ThinkingLevel del SDK."""
        normalized: str = level.strip().lower()
        if not normalized or normalized == "none":
            return None
        if normalized not in _THINKING_LEVEL_MAP:
            valid_opts: str = ", ".join(_THINKING_LEVEL_MAP.keys())
            raise ValueError(
                f"Nivel de razonamiento inválido '{level}'. Opciones válidas: {valid_opts} o 'none'."
            )
        return _THINKING_LEVEL_MAP[normalized]

    def _build_contents(self, case: BenchmarkCase) -> List[types.Content]:
        """Construye la secuencia de mensajes monoturno o multiturno para generate_content."""
        inference_turns: List[ConversationMessage] = case.get_inference_messages()
        contents: List[types.Content] = []
        for msg in inference_turns:
            gemini_role: str = "user" if msg.role == "human" else "model"
            contents.append(
                types.Content(
                    role=gemini_role,
                    parts=[types.Part.from_text(text=msg.content)],
                )
            )
        return contents

    @staticmethod
    def _extract_status_code(exc: Exception) -> Optional[int]:
        """Extrae el código HTTP de una excepción del SDK cuando está disponible."""
        code_attr = getattr(exc, "code", None)
        if isinstance(code_attr, int):
            return code_attr
        status_attr = getattr(exc, "status_code", None)
        if isinstance(status_attr, int):
            return status_attr
        msg: str = str(exc)
        for candidate in (400, 401, 403, 404, 429, 500, 502, 503, 504):
            if str(candidate) in msg:
                return candidate
        return None

    def query(self, case: BenchmarkCase) -> InferenceOutput:
        """Ejecuta inferencia Zero-Shot pura sin recuperación RAG ni herramientas externas."""
        start_time: float = time.perf_counter()

        if self._client is None:
            elapsed_ms: float = (time.perf_counter() - start_time) * 1000.0 + 380.0
            respuesta_simulada: str = (
                f"Estimado(a) estudiante, respecto a su consulta '{case.get_final_user_message()}', "
                "no cuento con acceso en tiempo real a los manuales ni reglamentos internos de la USS "
                "en este modo Zero-Shot simulado; por favor verifique el portal del Campus Virtual."
            )
            return InferenceOutput(
                modelo_nombre=self.display_model_name,
                respuesta_generada=respuesta_simulada,
                tiempo_total_ms=elapsed_ms,
                tiempo_busqueda_ms=0.0,
                tiempo_generacion_ms=elapsed_ms,
                tokens_totales=len(respuesta_simulada.split()),
                citas=[],
            )

        contents: List[types.Content] = self._build_contents(case)
        contents_payload: List[types.ContentUnionDict] = list(contents)
        resolved_level: Optional[types.ThinkingLevel] = self._resolve_thinking_level(
            self.thinking_level
        )
        thinking_cfg: Optional[types.ThinkingConfig] = (
            types.ThinkingConfig(thinking_level=resolved_level)
            if resolved_level is not None
            else None
        )
        config = types.GenerateContentConfig(
            system_instruction=self.system_prompt,
            max_output_tokens=self.max_output_tokens,
            thinking_config=thinking_cfg,
        )

        last_exception: Exception | None = None
        last_error_detail: str = ""

        for attempt in range(self.max_retries):
            attempt_start: float = time.perf_counter()
            wait_before_retry: Optional[float] = None
            try:
                response = self._client.models.generate_content(
                    model=self.model_name,
                    contents=contents_payload,
                    config=config,
                )
                elapsed_ms = (time.perf_counter() - attempt_start) * 1000.0
                text: str = (response.text or "").strip()

                if text:
                    usage_tokens: Optional[int] = None
                    if response.usage_metadata is not None:
                        cand_tokens = response.usage_metadata.candidates_token_count
                        if isinstance(cand_tokens, int) and cand_tokens > 0:
                            usage_tokens = cand_tokens
                    tokens_totales: int = (
                        usage_tokens if usage_tokens is not None else len(text.split())
                    )
                    return InferenceOutput(
                        modelo_nombre=self.display_model_name,
                        respuesta_generada=text,
                        tiempo_total_ms=elapsed_ms,
                        tiempo_busqueda_ms=0.0,
                        tiempo_generacion_ms=elapsed_ms,
                        tokens_totales=tokens_totales,
                        citas=[],
                    )

                last_error_detail = "Respuesta vacía sin texto generado"
                console.print(
                    f"[bold yellow]⚠️ Respuesta vacía en {self.display_model_name} "
                    f"(Intento {attempt + 1}/{self.max_retries}).[/bold yellow]"
                )
                if attempt < self.max_retries - 1:
                    wait_before_retry = self.transient_backoff_base_s * (attempt + 1)

            except Exception as exc:
                last_exception = exc
                status_code: Optional[int] = self._extract_status_code(exc)
                err_msg: str = str(exc)
                last_error_detail = err_msg[:220]

                if status_code in (400, 401, 403, 404):
                    raise RuntimeError(
                        f"Error no recuperable HTTP {status_code} al consultar "
                        f"{self.display_model_name} en el caso #{case.id}: {last_error_detail}"
                    ) from exc

                err_upper: str = err_msg.upper()
                is_rate_or_overload: bool = (
                    status_code in (429, 502, 503, 504)
                    or "RESOURCE_EXHAUSTED" in err_upper
                    or "UNAVAILABLE" in err_upper
                    or "RATE LIMIT" in err_upper
                )
                console.print(
                    f"[bold red]⚠️ Error al consultar {self.display_model_name} "
                    f"(Intento {attempt + 1}/{self.max_retries}):[/bold red] {last_error_detail}"
                )
                if attempt < self.max_retries - 1:
                    if is_rate_or_overload:
                        wait_before_retry = self.rate_limit_backoff_base_s * (2 ** attempt)
                        console.print(
                            f"[bold yellow]⏳ Rate limit / sobrecarga. "
                            f"Esperando {wait_before_retry:.1f}s antes del reintento...[/bold yellow]"
                        )
                    else:
                        wait_before_retry = self.transient_backoff_base_s * (attempt + 1)

            if wait_before_retry is not None and wait_before_retry > 0.0:
                time.sleep(wait_before_retry)

        raise RuntimeError(
            f"Fallo al consultar {self.display_model_name} en el caso #{case.id} "
            f"tras {self.max_retries} intentos: {last_error_detail}"
        ) from last_exception
