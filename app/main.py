from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from app.agent import app_graph

app = FastAPI(
    title="API Agente de IA CS",
    description="Agente orquestrado em LangGraph para suporte a operações de CS B2B",
    version="1.0.0"
)

class RequestPayload(BaseModel):
    instrucao: str

class ResponsePayload(BaseModel):
    parecer: str

@app.post("/agent/executar", response_model=ResponsePayload)
def executar_agente(payload: RequestPayload):
    try:
        inputs = {
            "messages": [HumanMessage(content=payload.instrucao)],
            "iteracoes": 0
        }
        
        # Execução com limite explícito de recursão (recursion_limit)
        result = app_graph.invoke(inputs, config={"recursion_limit": 25})
        ultima_mensagem = result["messages"][-1].content
        
        return ResponsePayload(parecer=ultima_mensagem)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar requisição: {str(e)}")