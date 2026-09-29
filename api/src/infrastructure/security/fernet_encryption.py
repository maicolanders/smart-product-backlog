from cryptography.fernet import Fernet

from src.domain.services.encryption import EncryptionServiceInterface
from src.infrastructure.config import settings


class FernetEncryptionService(EncryptionServiceInterface):
    def __init__(self, key: str | None = None):
        self._fernet = Fernet((key or settings.agent_config_encryption_key).encode("utf-8"))

    def encrypt(self, plain_text: str) -> str:
        return self._fernet.encrypt(plain_text.encode("utf-8")).decode("utf-8")

    def decrypt(self, cipher_text: str) -> str:
        return self._fernet.decrypt(cipher_text.encode("utf-8")).decode("utf-8")
