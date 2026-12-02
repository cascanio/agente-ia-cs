import os
from pathlib import Path
from dotenv import load_dotenv

# Localiza o arquivo .env exatamente na raiz do projeto
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SAAS_API_BASE_URL = os.getenv("SAAS_API_BASE_URL", "http://localhost:8000")

# Teste para verificar no terminal se a chave foi carregada corretamente
if OPENAI_API_KEY:
    print(f"-> Chave carregada com sucesso: {OPENAI_API_KEY[:7]}...")
else:
    print("-> ATENÇÃO: Nenhuma chave foi encontrada no arquivo .env!")