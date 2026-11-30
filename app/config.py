import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SAAS_API_BASE_URL = os.getenv("SAAS_API_BASE_URL", "http://localhost:8000")