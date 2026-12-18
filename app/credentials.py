from dataclasses import dataclass
from app.secret_provider import SecretProvider


@dataclass(slots=True)
class GvmdCredentials:
    username: str
    password: str


class CredentialsService:
    def __init__(
        self,
        secret_provider: SecretProvider,
        username_secret: str,
        password_secret: str,
    ) -> None:
        self.secret_provider = secret_provider
        self.username_secret_name = username_secret
        self.password_secret_name = password_secret

    def get_gvmd_credentials(self) -> GvmdCredentials:
        username = self.secret_provider.get_secret(self.username_secret_name)
        if not username:
            raise ValueError("GVMD username secret resolved to an empty value")

        password = self.secret_provider.get_secret(self.password_secret_name)
        if not password:
            raise ValueError("GVMD password secret resolved to an empty value")

        return GvmdCredentials(
            username=username,
            password=password,
        )
