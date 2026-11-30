from typing import Annotated, TypedDict, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    empresa_id: str | None
    assinatura_id: str | None
    status_assinatura: str | None
    saldo_atual: int | None
    creditos_solicitados: int | None
    iteracoes: int