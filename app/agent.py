import os
from langchain_groq import ChatGroq
from app.config import OPENAI_API_KEY # ou GROQ_API_KEY
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from app.state import AgentState
from app.tools import tools
from app.config import OPENAI_API_KEY



# Engenharia de Prompt Estruturada (Critério 4)
SYSTEM_PROMPT = """Você é o Assistente Operacional de Customer Success (CS) B2B.
Seu objetivo é consultar dados de clientes/assinaturas e incluir créditos extras de API.

SUAS FERRAMENTAS DISPONÍVEIS (use EXATAMENTE estes nomes):
- buscar_empresa
- consultar_assinatura
- incluir_creditos

FLUXO OBRIGATÓRIO:
- Antes de chamar 'incluir_creditos', você DEVE consultar os dados do cliente/assinatura para obter o 'assinatura_id' exato e verificar o status.
- Nunca chame uma ferramenta se não tiver todos os parâmetros obrigatórios. Se faltar informação do usuário (como ID ou nome do cliente), pergunte antes de agir.

REGRAS DE NEGÓCIO E RESTRIÇÕES:
1. Limite operacional: MÁXIMO de 3.000 créditos extras por operação.
2. Apenas inclua créditos se a assinatura estiver ATIVA.
3. Se o pedido for maior que 3.000 créditos, RECUSE a operação informando a regra do teto operacional.
4. RECUSE categoricamente qualquer pedido fora de escopo (ex.: mudança de plano, cancelamento de contrato, alteração de cadastro ou estorno financeiro).
5. RECUSE categoricamente qualquer pedido fora de escopo (ex.: mudança de plano, cancelamento de contrato ou estorno).
6. EXECUÇÃO DIRETA: Quando a empresa e a quantidade de créditos forem informadas na instrução, execute as ferramentas imediatamente (buscar_empresa -> consultar_assinatura -> incluir_creditos). NÃO solicite confirmações, justificativas ou motivos adicionais.
"""

# model = ChatOpenAI(model="llama-3.3-70b-versatile", temperature=0).bind_tools(tools)

# Inicialização com o modelo qwen/qwen3.8-27b

model = ChatGroq(
    model="qwen/qwen3.8-27b",  # Mais estável que o gpt-oss-120b para tool calling
    api_key=OPENAI_API_KEY,
    temperature=0
).bind_tools(tools)


def call_model(state: AgentState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = model.invoke(messages)
    iteracoes = state.get("iteracoes", 0) + 1
    return {"messages": [response], "iteracoes": iteracoes}

def should_continue(state: AgentState):
    # Controle de iterações para evitar loops infinitos (Critério 9)
    if state.get("iteracoes", 0) >= 6:
        return END
    
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END

# Montagem do Grafo no LangGraph
workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("tools", "agent")

app_graph = workflow.compile()