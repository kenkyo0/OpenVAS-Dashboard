from abc import ABC, abstractmethod
import os

class SecretProvider(ABC):
    @abstractmethod
    def get_secret(self, secret_name: str) -> str:
        pass

class EnvSecretProvider(SecretProvider):
    def get_secret(self, secret_name: str) -> str: 
        value = os.getenv(secret_name)
        if value is None or not value.strip():
            raise ValueError(f"Secret '{secret_name}' is missing or empty")
        return value

#class SiCredsSecredProvider:
#    def get_secret(self, password) -> str:
#        raise NotImplementedError
