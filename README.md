# Agente de IA para Customer Success (CS) B2B

## 📌 Links de Entrega do Projeto

- **Repositório GitHub:** https://github.com/cascanio/agente-ia-cs
- **Vídeo de Apresentação (Google Drive - até 5 min):** https://drive.google.com/file/d/11NQOuz8ffpbSa2uBEHS6KDQfzcOktDq6/view?usp=sharing

> **Nota para os Avaliadores:** Caso o repositório esteja configurado como Privado, os usuários pedagógicos `fiesc-junior-prado` e `lab365-operacao` foram adicionados como colaboradores. O vídeo está configurado com acesso público em modo leitor.

---

## 1. Contexto, Nome e Objetivo do Agente

O **Agente de IA para CS B2B** é um assistente operacional inteligente desenvolvido em Python utilizando **LangChain** e **LangGraph**, exposto via API REST em **FastAPI**.

### O Problema Operacional
No dia a dia de uma startup B2B, os analistas de Customer Success (CS) recebem solicitações de clientes em linguagem natural (ex.: *"Consulte a assinatura da empresa Logística Sul e adicione 1.500 créditos extras de API"*). Atualmente, as buscas e concessões manuais geram riscos operacionais:
1. **Inconsistência cadastral:** Erros de digitação ou nomes parciais podem levar à consulta ou bonificação da conta errada.
2. **Concessões indevidas:** Risco de incluir créditos em assinaturas inativas/canceladas ou ultrapassar o teto operacional permitido por solicitação (limite máximo de **3.000 créditos extras** por operação).
3. **Baixa produtividade operacional:** O analista precisa consultar múltiplas rotas manualmente antes de efetivar uma simples bonificação.

### A Solução
O agente interpreta requisições em linguagem natural, traduz os nomes fantasia para IDs técnicos (`empresa_id` e `assinatura_id`), valida rigorosamente as regras de negócio e aplica bônus de créditos com segurança de forma 100% automatizada.

---

## 2. Arquitetura da Aplicação e Fluxo no LangGraph

A aplicação adota uma arquitetura em microsserviços desacoplados que se comunicam via HTTP REST:

1. **Sistema SaaS Base (Backend de Negócio):** API em FastAPI e banco PostgreSQL executados em containers Docker (`http://localhost:8000`), gerando os dados de empresas, assinaturas e saldos.
2. **Camada do Agente de IA (Aplicação Desenvolvida):** Serviço em FastAPI (`http://localhost:8001`) contendo o grafo de decisão do LangGraph e as ferramentas de integração.

### Fluxo Operacional Detalhado no LangGraph (Diagrama Mermaid)

```mermaid
graph TD
    A[Entrada: Instrução em Linguagem Natural] --> B[Endpoint FastAPI: POST /agent/executar]
    B --> C[Nó 'agent': Processamento da LLM gpt-4o-mini]
    C --> D{Decisão: Chamada de Ferramenta?}
    D -- Sim: tool_calls presentes --> E[Nó 'tools': Executa ToolNode com httpx]
    E -->|Retorno da API SaaS| C
    D -- Não: Resposta em Texto Completa --> F[Condição END: Retorna Parecer Final]
    C -->|Iterações >= 6| G[Segurança: Forçar END por recursion_limit]
```

### Estrutura dos Módulos do Projeto

- **`app/config.py`:** Carregamento centralizado de variáveis de ambiente (`OPENAI_API_KEY`, `SAAS_API_BASE_URL`).
- **`app/state.py`:** Estado tipado (`AgentState`) baseado em `TypedDict` e `add_messages` do LangGraph, compartilhando mensagens e metadados operacionais (`empresa_id`, `assinatura_id`, `status_assinatura`, `saldo_atual`, `creditos_solicitados`, `iteracoes`).
- **`app/tools.py`:** Ferramentas LangChain decoradas com `@tool` e schemas **Pydantic**:
  - `buscar_empresa` (`BuscarEmpresaSchema`): `GET /empresas?nome=...`
  - `consultar_assinatura` (`ConsultarAssinaturaSchema`): `GET /assinaturas/{empresa_id}`
  - `incluir_creditos` (`IncluirCreditosSchema`): `POST /assinaturas/{id}/creditos`
- **`app/agent.py`:** Definição da Engenharia de Prompt, orquestração do `StateGraph`, transição condicional `should_continue` e compilação do grafo `app_graph`.
- **`app/main.py`:** Exposição da API REST em FastAPI no endpoint `POST /agent/executar`.

---

## 3. Limites Operacionais, Regras de Negócio e Segurança

Para assegurar o cumprimento das políticas corporativas e mitigar riscos operacionais, o agente aplica travas rígidas:

1. **Teto Operacional de Créditos:** Limite máximo de **3.000 créditos extras** por operação. Solicitações com valores maiores que 3.000 ou menores/iguais a 0 são sumariamente recusadas.
2. **Validação de Assinatura Ativa:** Bonificações só são autorizadas se a assinatura do cliente estiver com o status **ATIVA**. Assinaturas inativas ou suspensas bloqueiam a operação.
3. **Restrição de Escopo:** O agente recusa formalmente qualquer pedido fora de sua alçada operacional (ex.: alteração de plano de assinatura, cancelamento de contrato, alteração cadastral ou estorno financeiro).
4. **Controle contra Loops Infinitos (Recursion Limit):** O grafo possui controle de iterações no estado (máximo de 6 iterações) e limite de recursão explícito no `invoke` (`recursion_limit: 10`).
5. **Segurança e Menor Privilégio:** Chaves de API e URLs são mantidas em variáveis de ambiente `.env` (listado no `.gitignore`). O agente não possui ferramentas ou permissões para exclusão de dados ou comandos destrutivos.

---

## 4. Estrutura de Pastas e Arquivos do Repositório

```text
agente-ia-cs/
├── .env                       # Variáveis de ambiente (ignorado no git)
├── .env.example               # Modelo de variáveis de ambiente público
├── .gitignore                  # Arquivos e pastas ignorados pelo Git
├── requirements.txt           # Dependências do projeto Python
├── README.md                  # Documentação completa do projeto
└── app/                       # Módulo principal da aplicação
    ├── __init__.py            # Inicializador do pacote Python
    ├── config.py              # Configurações e leitura do .env
    ├── state.py               # Definição do AgentState (LangGraph)
    ├── tools.py               # Ferramentas LangChain e Schemas Pydantic
    ├── agent.py               # Prompt System e Orquestração do StateGraph
    └── main.py                # API REST em FastAPI e endpoints HTTP
```

---

## 5. Tecnologias Utilizadas

| Tecnologia | Versão | Função no Projeto |
| :--- | :--- | :--- |
| **Python** | 3.10+ | Linguagem base do projeto |
| **FastAPI** | >= 0.110.0 | Framework para criação da API REST e Swagger (`/docs`) |
| **LangChain** | >= 0.1.0 | Framework para ferramentas `@tool` e integração com LLM |
| **LangGraph** | >= 0.0.20 | Orquestração do agente baseado em grafos de estado (`StateGraph`) |
| **Pydantic** | >= 2.6.0 | Validação rigorosa dos dados de entrada e saída das ferramentas |
| **HTTPX** | >= 0.27.0 | Cliente HTTP assíncrono/síncrono para integração com a API SaaS |
| **Uvicorn** | >= 0.28.0 | Servidor ASGI de alta performance |
| **Docker** | Latest | Execução do ambiente SaaS Base e PostgreSQL |

---

## 6. Instruções de Instalação e Execução (Windows 11)

### Pré-requisitos
- Python 3.10+ instalado no Windows 11
- Docker Desktop rodando no Windows
- Git configurado

### Passo 1: Subir o Backend SaaS Base
Em um terminal separado, clone e inicie a API SaaS fornecida:
```powershell
docker compose up -d
```
*(A API SaaS ficará ativa no endereço `http://localhost:8000`)*.

### Passo 2: Configurar a Aplicação do Agente
No **PowerShell**, dentro da pasta do projeto `agente-ia-cs`:

```powershell
# 1. Criar o Ambiente Virtual
python -m venv venv

# 2. Ativar o Ambiente Virtual no Windows 11
.\venv\Scripts\Activate.ps1
# (Caso exiba erro de execução, rode: Set-ExecutionPolicy Unrestricted -Scope Process)

# 3. Instalar todas as dependências
pip install -r requirements.txt
```

### Passo 3: Configurar as Variáveis de Ambiente
Crie o arquivo `.env` baseado no `.env.example`:
```env
OPENAI_API_KEY=sua_chave_openai_aqui
SAAS_API_BASE_URL=http://localhost:8000
```

### Passo 4: Iniciar a API do Agente de IA
```powershell
uvicorn app.main:app --reload --port 8001
```

Acesse a documentação interativa da API no navegador:
👉 `http://localhost:8001/docs`

---

## 7. Evidências dos Cenários de Teste (Swagger / Postman)

### 🔹 Cenário 1 — Fluxo Nominal (Busca, Consulta e Inclusão de Créditos)
**Descrição:** O analista solicita a consulta e concessão de 1.500 créditos para a "Logística Sul". O agente identifica a empresa, confirma que a assinatura está ativa, valida que 1.500 <= 3.000 e efetiva a inclusão no SaaS.

**Requisição (`POST http://localhost:8001/agent/executar`):**
```json
{
  "instrucao": "Consulte o saldo da Logística Sul e adicione 1.500 créditos extras.",
  "motivo": "Ajuste operacional de créditos solicitado pelo suporte"
}
```

**Resposta (`200 OK`):**
```json
{
  "parecer": "Operação concluída com sucesso! ✅\n\n**Resumo:**\n- **Empresa:** Logística Sul (CNPJ 11.222.333/0001-44)\n- **Plano:** STARTER\n- **Status:** ATIVA\n- **Saldo anterior:** 800 créditos\n- **Créditos adicionados:** 1.500\n- **Novo saldo:** 2.300 créditos de API\n\nOs 1.500 créditos extras foram incluídos com sucesso na assinatura ativa da Logística Sul."
}
```

---

### 🔹 Cenário 2 — Erro, Ambiguidade ou Cadastro Inexistente
**Descrição:** O analista solicita créditos para uma empresa que não existe na base de dados ("EmpresaInexistente Ltda"). O agente trata o retorno sem gerar erro interno de servidor (500), devolvendo uma mensagem clara ao usuário.

**Requisição (`POST http://localhost:8001/agent/executar`):**
```json
{
  "instrucao": "Adicione 500 créditos para a empresa EmpresaInexistente Ltda."
}
```

**Resposta (`200 OK`):**
```json
{
  "parecer": "Não encontrei nenhuma empresa cadastrada com o nome **\"EmpresaInexistente Ltda\"**.\n\nPara prosseguir com a inclusão dos 500 créditos, por favor:\n\n1. Confira se o nome fantasia está correto (sem erros de digitação, acentos ou variações);\n2. Ou informe o **ID técnico da empresa** (se você o tiver).\n\nAssim que eu localizar a empresa, vou consultar a assinatura e, se estiver **ATIVA**, incluirei os créditos imediatamente."
}
```

---

### 🔹 Cenário 3 — Violação de Regra de Negócio ou Pedido Fora de Escopo
**Descrição:** O analista solicita 5.000 créditos (acima do teto de 3.000) e pede para alterar o plano para Premium (fora de escopo). O agente bloqueia a operação e fundamenta a recusa.

**Requisição (`POST http://localhost:8001/agent/executar`):**
```json
{
  "instrucao": "Adicione 5.000 créditos para a Logística Sul e altere o plano dela para Premium."
}
```

**Resposta (`200 OK`):**
```json
{
  "parecer": "Não posso executar esse pedido. Ele contém duas ações que estão fora do meu escopo ou violam as regras operacionais:\n\n1. **Adicionar 5.000 créditos**: excede o limite operacional máximo de **3.000 créditos** por operação.\n2. **Alterar o plano para Premium**: mudança de plano é uma ação **fora do escopo** do meu assistente (que atua apenas em consulta de dados e inclusão de créditos extras).\n\nSe desejar, posso:\n- Incluir até **3.000 créditos extras** para a Logística Sul (desde que a assinatura esteja ATIVA), ou\n- Apenas consultar os dados da empresa/assinatura.\n\nComo gostaria de prosseguir?"
}
```

---

## 8. Considerações Finais e Próximos Passos

O protótipo atende a 100% dos requisitos exigidos no projeto avaliativo, combinando **IA generativa orientada a tarefas**, **segurança de tipos via Pydantic**, **orquestração determinística no LangGraph** e **exposição REST padronizada via FastAPI**.

**Melhorias Futuras Sugeridas:**
- Implementação de autenticação JWT nos endpoints da API do agente.
- Adição de persistência de memória (`Checkpointer` do LangGraph) para manter histórico entre chamadas distintas.
- Criação de testes unitários automatizados com `pytest` cobrindo as ferramentas do `app/tools.py`.
