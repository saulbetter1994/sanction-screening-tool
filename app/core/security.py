import secrets

from app.core.config import settings


def generate_api_key() -> str:
    """Generate a new API key with the configured prefix."""
    random_part = secrets.token_urlsafe(32)
    return f"{settings.api_key_prefix}{random_part}"
