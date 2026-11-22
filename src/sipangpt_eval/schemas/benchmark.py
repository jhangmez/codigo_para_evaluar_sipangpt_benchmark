from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class TurnType(str, Enum):
    MONOTURNO = "monoturno"
    MULTITURNO = "multiturno"


class ModuleCategory(str, Enum):
    PAGOS = "Pagos y Cobranzas"
    CAMPUS_VIRTUAL = "Campus Virtual y Aprendizaje"
    MATRICULA = "Matrícula y Registros"
    NORMATIVA = "Normativa y Trámites"
    BIBLIOTECA = "Biblioteca Virtual"


class ConversationMessage(BaseModel):
    role: str = Field(..., description="'system', 'human' o 'gpt'")
    content: str


class BenchmarkCase(BaseModel):
    id: int
    modulo: ModuleCategory
    tipo: TurnType
    pregunta_usuario: str
    respuesta_esperada: str
    documento_origen: Optional[str] = None
    seccion_o_articulo: Optional[str] = None
    conversacion_completa: Optional[List[ConversationMessage]] = None

    def get_dialogue_turns(self) -> List[ConversationMessage]:
        """Devuelve los turnos conversacionales sin prompts de sistema ni prefijos heredados no humanos."""
        if not self.conversacion_completa:
            return [
                ConversationMessage(role="human", content=self.pregunta_usuario),
                ConversationMessage(role="gpt", content=self.respuesta_esperada),
            ]

        turns: List[ConversationMessage] = []
        seen_human: bool = False
        for msg in self.conversacion_completa:
            role_norm: str = msg.role.strip().lower()
            if role_norm == "system":
                continue
            is_human: bool = role_norm in ("human", "user")
            if not seen_human and not is_human:
                # Omite system prompts heredados guardados como 'gpt' antes del primer turno humano
                continue
            seen_human = True
            turns.append(
                ConversationMessage(
                    role="human" if is_human else "gpt",
                    content=msg.content,
                )
            )

        if not any(t.role == "human" for t in turns):
            return [
                ConversationMessage(role="human", content=self.pregunta_usuario),
                ConversationMessage(role="gpt", content=self.respuesta_esperada),
            ]
        return turns

    def get_inference_messages(self) -> List[ConversationMessage]:
        """Devuelve el historial de entrada hasta la última intervención del usuario (excluyendo el Ground Truth final)."""
        turns: List[ConversationMessage] = self.get_dialogue_turns()
        last_human_idx: int = -1
        for idx, msg in enumerate(turns):
            if msg.role == "human":
                last_human_idx = idx
        if last_human_idx < 0:
            return [ConversationMessage(role="human", content=self.pregunta_usuario)]
        return turns[: last_human_idx + 1]

    def get_final_user_message(self) -> str:
        """Retorna el último mensaje del usuario que debe responder el modelo."""
        inf_msgs: List[ConversationMessage] = self.get_inference_messages()
        if not inf_msgs:
            return self.pregunta_usuario
        return inf_msgs[-1].content

    def format_for_judge(self) -> str:
        """Formatea la consulta para el juez incluyendo historial previo cuando el caso es multiturno."""
        inf_msgs: List[ConversationMessage] = self.get_inference_messages()
        if len(inf_msgs) <= 1:
            return self.pregunta_usuario

        history_lines: List[str] = []
        for msg in inf_msgs[:-1]:
            speaker: str = "Usuario" if msg.role == "human" else "Asistente"
            history_lines.append(f"{speaker}: {msg.content}")

        history_block: str = "\n\n".join(history_lines)
        final_question: str = inf_msgs[-1].content
        return (
            "[Historial de Conversación Previo]\n"
            f"{history_block}\n\n"
            "[Consulta Final del Usuario a Responder]\n"
            f"{final_question}"
        )
