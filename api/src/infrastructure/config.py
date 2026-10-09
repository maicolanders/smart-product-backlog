from cryptography.fernet import Fernet
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:postgres_password@localhost:5432/smart_backlog_db"

    jwt_secret_key: str = "dev-only-insecure-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    cors_origins: str = "http://localhost:3000"

    # Ruta local donde se guardan los archivos/audios cargados. En Docker
    # apunta a un volumen persistente; en el futuro un FileStorageInterface
    # respaldado por S3 (u otro) puede reemplazar LocalFileStorage sin tocar
    # los casos de uso que lo consumen.
    storage_root: str = "./storage"
    max_upload_size_mb: int = 50

    # Clave Fernet para cifrar api_key en agent_config. Obligatoria y sin
    # valor por defecto: una clave en el código sería un secreto versionado.
    # Genérala con `make setup-env` (o `sh scripts/setup-env.sh`).
    agent_config_encryption_key: str

    # Tamaño del modelo de faster-whisper usado para transcribir audio
    # localmente (tiny/base/small/medium/large-v3): a mayor tamaño, mejor
    # precisión pero más lento y más RAM. Se descarga una vez desde
    # Hugging Face Hub y queda cacheado en disco.
    whisper_model_size: str = "base"

    @field_validator("agent_config_encryption_key")
    @classmethod
    def _validate_fernet_key(cls, value: str) -> str:
        """Falla al arrancar (no en la primera petición) si la clave es inválida."""
        try:
            Fernet(value.encode("utf-8"))
        except (ValueError, TypeError) as exc:
            raise ValueError(
                "AGENT_CONFIG_ENCRYPTION_KEY no es una clave Fernet válida "
                "(32 bytes en base64 url-safe). Genera una con `make setup-env`."
            ) from exc
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
