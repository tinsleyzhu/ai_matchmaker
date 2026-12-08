"""
Configuration module - Environment-specific settings
"""
import hmac
import os
from dotenv import load_dotenv

# Load environment file
load_dotenv()

# Core settings
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
IS_STAGING = ENVIRONMENT == "staging"
IS_PRODUCTION = ENVIRONMENT == "production"

# Twilio settings
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER")
SKIP_TWILIO_VALIDATION = os.getenv("SKIP_TWILIO_VALIDATION", "false").lower() in ("1", "true")

# OpenAI settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Database settings
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

# Redis (onboarding state, media batching)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Voice API settings
VOICE_API_BASE_URL = os.getenv("VOICE_API_BASE_URL", "http://localhost:8002")
# Public https base URL where Twilio reaches the voice service
# (e.g. https://voice.example.com or an ngrok URL). Used for the call
# webhook, status callback and the wss:// media stream.
VOICE_PUBLIC_URL = (os.getenv("VOICE_PUBLIC_URL") or "").rstrip("/")
# Shared secret required to trigger outbound calls (/call-user and the
# /voice/call-user proxy). Callers send it as the X-Call-Token header.
CALL_API_TOKEN = os.getenv("CALL_API_TOKEN")

# Voice services
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# Build URLs
TWILIO_MESSAGING_URL = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages.json"
DATABASE_URL = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

def call_api_headers() -> dict:
    """Headers internal callers send when asking the voice service to place a call."""
    return {"X-Call-Token": CALL_API_TOKEN} if CALL_API_TOKEN else {}


def is_valid_call_token(token) -> bool:
    """Fail closed: with no CALL_API_TOKEN configured, no one may trigger calls."""
    if not CALL_API_TOKEN or not token:
        return False
    return hmac.compare_digest(str(token), CALL_API_TOKEN)


def get_required_env(key: str) -> str:
    """Get required environment variable, fail fast if missing"""
    value = os.getenv(key)
    if not value:
        raise ValueError(f"Required environment variable {key} is not set")
    return value