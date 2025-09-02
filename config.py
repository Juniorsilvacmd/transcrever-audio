"""
Configurações do sistema de transcrição de áudio do WhatsApp
"""

import os

# Configurações da Uazapi
UAZAPI_BASE_URL = os.getenv("UAZAPI_BASE_URL", "https://megafibra.uazapi.com")
UAZAPI_TOKEN = os.getenv("UAZAPI_TOKEN", "fccca085-091a-43e5-bb1c-03c80ff33360")

# Configurações do serviço de transcrição
TRANSCRIPTION_URL = os.getenv("TRANSCRIPTION_URL", "http://154.38.176.17:3434")

# Configurações do servidor webhook
WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "0.0.0.0")
WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "5000"))
WEBHOOK_DEBUG = os.getenv("WEBHOOK_DEBUG", "True").lower() == "true"

# Configurações de logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Configurações de timeout
DOWNLOAD_TIMEOUT = int(os.getenv("DOWNLOAD_TIMEOUT", "30"))
TRANSCRIPTION_TIMEOUT = int(os.getenv("TRANSCRIPTION_TIMEOUT", "60"))
SEND_TIMEOUT = int(os.getenv("SEND_TIMEOUT", "10"))

# Configurações de retry
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY = int(os.getenv("RETRY_DELAY", "1"))

# Configurações de validação
MIN_AUDIO_SIZE = int(os.getenv("MIN_AUDIO_SIZE", "1000"))  # bytes
MAX_AUDIO_SIZE = int(os.getenv("MAX_AUDIO_SIZE", "10485760"))  # 10MB
MAX_TRANSCRIPTION_LENGTH = int(os.getenv("MAX_TRANSCRIPTION_LENGTH", "1000"))  # caracteres

# Configurações do sistema de chat (seu sistema existente)
CHAT_SYSTEM_URL = os.getenv("CHAT_SYSTEM_URL", "http://localhost:8000")  # URL do seu sistema de chat
CHAT_SYSTEM_TOKEN = os.getenv("CHAT_SYSTEM_TOKEN", "")  # Token se necessário
