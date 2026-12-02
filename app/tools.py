import httpx
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.config import SAAS_API_BASE_URL

# Schemas de validação Pydantic (Critério 6)
class BuscarEmpresaSchema(BaseModel):
    nome: str = Field(description="Nome fantasia da empresa a ser consultada")

class ConsultarAssinaturaSchema(BaseModel):
    empresa_id: str = Field(description="ID técnico da empresa")

class IncluirCreditosSchema(BaseModel):
    assinatura_id: str = Field(description="ID técnico da assinatura")
    quantidade: int = Field(
        description="Quantidade de créditos extras (máximo 3000)",
        gt=0,
        le=3000)
    motivo: str = Field(description="Motivo ou justificativa obrigatória para a inclusão dos créditos")
    
    

@tool(args_schema=BuscarEmpresaSchema)
def buscar_empresa(nome: str) -> str:
    """Busca empresa pelo nome fantasia na API SaaS (GET /empresas?nome=...)."""
    try:
        with httpx.Client(base_url=SAAS_API_BASE_URL, timeout=10.0) as client:
            response = client.get("/empresas", params={"nome": nome})
            if response.status_code == 200:
                data = response.json()
                if not data:
                    return f"Erro: Nenhuma empresa encontrada com o nome '{nome}'."
                if len(data) > 1:
                    return f"Ambiguidade: Múltiplas empresas encontradas ({len(data)} resultados). Forneça o nome exato."
                return str(data)
            return f"Erro na API SaaS ({response.status_code}): {response.text}"
    except Exception as e:
        return f"Falha de conexão com a API SaaS: {str(e)}"

@tool(args_schema=ConsultarAssinaturaSchema)
def consultar_assinatura(empresa_id: str) -> str:
    """Consulta a assinatura e saldo pelo empresa_id (GET /assinaturas/{empresa_id})."""
    try:
        with httpx.Client(base_url=SAAS_API_BASE_URL, timeout=10.0) as client:
            response = client.get(f"/assinaturas/{empresa_id}")
            if response.status_code == 200:
                return str(response.json())
            return f"Erro ao buscar assinatura ({response.status_code}): {response.text}"
    except Exception as e:
        return f"Falha de conexão com a API SaaS: {str(e)}"

@tool(args_schema=IncluirCreditosSchema)
def incluir_creditos(assinatura_id: str, quantidade: int, motivo: str) -> str:
    """Inclui créditos extras na assinatura ativa (POST /assinaturas/{id}/creditos). Limite máximo de 3000."""
    if quantidade > 3000 or quantidade <= 0:
        return "Operação recusada: A quantidade de créditos deve ser maior que 0 e de no máximo 3.000 créditos por operação."

    try:
        with httpx.Client(base_url=SAAS_API_BASE_URL, timeout=10.0) as client:
            response = client.post(f"/assinaturas/{assinatura_id}/creditos", json={"quantidade": quantidade, "motivo": motivo})
            if response.status_code in [200, 201]:
                return f"Sucesso: {quantidade} créditos incluídos com sucesso! Resposta: {response.json()}"
            return f"Erro ao incluir créditos ({response.status_code}): {response.text}"
    except Exception as e:
        return f"Falha de conexão com a API SaaS: {str(e)}"

tools = [buscar_empresa, consultar_assinatura, incluir_creditos]