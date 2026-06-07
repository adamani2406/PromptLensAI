OLLAMA_API_URL = 'http://127.0.0.1:11434/api/chat'

# hardcoded for now - in the future we can pull this dynamically from Ollama or a config file
MODEL_CONTEXT_WINDOWS = {
    "llama3.2": 131072,
}

DEFAULT_MODEL = "llama3.2"

SYSTEM_PROMPT = "You are a helpful assistant."

DATABASE_PATH = "promptlens.db"