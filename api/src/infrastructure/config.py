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

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
