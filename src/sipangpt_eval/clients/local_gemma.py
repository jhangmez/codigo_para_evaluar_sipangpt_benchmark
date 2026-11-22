import time
from typing import Dict, List, Optional, Union
import httpx

from sipangpt_eval.clients.base import BaseLLMClient
from sipangpt_eval.config import settings
from sipangpt_eval.schemas.benchmark import BenchmarkCase, ConversationMessage
from sipangpt_eval.schemas.inference import InferenceOutput


class LocalGemmaClient(BaseLLMClient):
    """Cliente para inferencia en modelo local Gemma-4 Fine-Tuned (LM Studio / Ollama / llama.cpp)."""

    def __init__(
        self,
        api_url: str = settings.gemma_api_url,
        model_name: str = settings.gemma_model_name,
        system_prompt: str = settings.gemma_system_prompt,
    ) -> None:
        self.api_url: str = api_url
        self.model_name: str = model_name
        self.system_prompt: str = system_prompt

    def _build_payload(
        self,
        case: BenchmarkCase,
        is_openai_format: bool,
        is_ollama_chat: bool,
    ) -> Dict[str, Union[str, float, bool, List[Dict[str, str]]]]:
        """Construye el payload monoturno o multiturno según el tipo de endpoint de Gemma-4."""
        inference_turns: List[ConversationMessage] = case.get_inference_messages()

        if is_openai_format or is_ollama_chat:
            api_messages: List[Dict[str, str]] = [
                {"role": "system", "content": self.system_prompt}
            ]
            for msg in inference_turns:
                api_role: str = "user" if msg.role == "human" else "assistant"
                api_messages.append({"role": api_role, "content": msg.content})

            if is_openai_format:
                return {
                    "model": self.model_name,
                    "messages": api_messages,
                    "temperature": 0.3,
                }
            return {
                "model": self.model_name,
                "messages": api_messages,
                "stream": False,
            }

        if len(inference_turns) <= 1:
            prompt_text: str = case.get_final_user_message()
        else:
            transcript_parts: List[str] = []
            for msg in inference_turns:
                speaker: str = "Usuario" if msg.role == "human" else "Asistente"
                transcript_parts.append(f"{speaker}: {msg.content}")
            prompt_text = "\n\n".join(transcript_parts) + "\n\nAsistente:"

        return {
            "model": self.model_name,
            "system": self.system_prompt,
            "prompt": prompt_text,
            "stream": False,
        }

    def query(self, case: BenchmarkCase) -> InferenceOutput:
        start_time: float = time.perf_counter()

        # Determinar si es un endpoint OpenAI-compatible (/v1/chat/completions), Ollama Chat (/api/chat) o Ollama Generate (/api/generate)
        is_openai_format: bool = "v1/chat/completions" in self.api_url
        is_ollama_chat: bool = self.api_url.rstrip("/").endswith("/api/chat")
        target_url: str = self.api_url
        if not is_openai_format and not is_ollama_chat and not target_url.endswith("/api/generate"):
            target_url = f"{target_url.rstrip('/')}/api/generate"

        payload = self._build_payload(
            case=case,
            is_openai_format=is_openai_format,
            is_ollama_chat=is_ollama_chat,
        )

        # Intentar hasta 3 veces con timeout de 180s para Gemma-4 local si hay URL configurada
        last_exception: Exception | None = None
        last_status: int | None = None
        last_error_text: str = ""
        if self.api_url:
            for attempt in range(3):
                try:
                    with httpx.Client(timeout=180.0) as client:
                        response: httpx.Response = client.post(target_url, json=payload)
                        elapsed_ms: float = (time.perf_counter() - start_time) * 1000.0

                        if response.status_code == 200:
                            data = response.json()
                            respuesta: str = ""

                            if is_openai_format:
                                choices = data.get("choices", [])
                                if choices and isinstance(choices, list):
                                    first_choice = choices[0]
                                    if isinstance(first_choice, dict):
                                        msg = first_choice.get("message", {})
                                        if isinstance(msg, dict):
                                            respuesta = str(msg.get("content", ""))
                            elif is_ollama_chat:
                                msg_obj = data.get("message", {})
                                if isinstance(msg_obj, dict):
                                    respuesta = str(msg_obj.get("content", ""))
                            else:
                                respuesta = str(data.get("response", ""))

                            if respuesta:
                                tokens: int = len(respuesta.split())
                                return InferenceOutput(
                                    modelo_nombre=self.model_name,
                                    respuesta_generada=respuesta,
                                    tiempo_total_ms=elapsed_ms,
                                    tiempo_busqueda_ms=0.0,
                                    tiempo_generacion_ms=elapsed_ms,
                                    tokens_totales=tokens,
                                    citas=[]
                                )
                            last_status = response.status_code
                            last_error_text = "Respuesta HTTP 200 vacía sin contenido generado"
                        else:
                            last_status = response.status_code
                            last_error_text = response.text[:200]
                except Exception as exc:
                    last_exception = exc
                    time.sleep(2.0 * (attempt + 1))

            detail: str = (
                f"HTTP {last_status}: {last_error_text}"
                if last_status is not None
                else str(last_exception or "sin detalle")
            )
            raise RuntimeError(
                f"Fallo al consultar Gemma-4 Fine-Tuned ({target_url}) en el caso #{case.id} tras 3 intentos: {detail}"
            ) from last_exception

        # Fallback / Simulación determinística exclusivo para pruebas sin URL (api_url="")
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0 + 450.0
        respuesta_simulada: str = (
            f"Estimado(a) estudiante, es un gusto saludarle. Respecto a su consulta sobre '{case.pregunta_usuario}', "
            f"según los reglamentos institucionales de la Universidad Señor de Sipán (USS), debe ingresar al portal "
            f"del Campus Virtual y registrar su solicitud formal en la sección correspondiente."
        )
        tokens_simulados: int = len(respuesta_simulada.split())

        return InferenceOutput(
            modelo_nombre=self.model_name,
            respuesta_generada=respuesta_simulada,
            tiempo_total_ms=elapsed_ms,
            tiempo_busqueda_ms=0.0,
            tiempo_generacion_ms=elapsed_ms,
            tokens_totales=tokens_simulados,
            citas=[]
        )
