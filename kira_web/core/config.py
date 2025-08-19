from dotenv import load_dotenv
import os

# Carrega as variáveis do arquivo .env
load_dotenv()

# Depuração: Verificar se a variável foi carregada
print("OPENAI_API_KEY:", os.getenv("OPENAI_API_KEY"))

# Configurações globais
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("A chave da API do OpenAI não foi configurada. Verifique a variável de ambiente 'OPENAI_API_KEY'.")

DEFAULT_PILOT_ID = os.getenv("DEFAULT_PILOT_ID", "pilot_001")
LOGGING_LEVEL = os.getenv("LOGGING_LEVEL", "INFO")