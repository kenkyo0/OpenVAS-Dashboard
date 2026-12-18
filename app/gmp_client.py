from __future__ import annotations

from contextlib import contextmanager

from gvm.connections import UnixSocketConnection
from gvm.protocols.gmp import Gmp

from app.config import Settings
from app.credentials import CredentialsService
from app.secret_provider import EnvSecretProvider


class GmpService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.secret_provider = EnvSecretProvider()

        if not settings.gvmd_username_secret:
            raise ValueError("GVMD_USERNAME_SECRET_NAME is not set")

        if not settings.gvmd_password_secret:
            raise ValueError("GVMD_PASSWORD_SECRET_NAME is not set")

        self.credentials_service = CredentialsService(
            secret_provider=self.secret_provider,
            username_secret=settings.gvmd_username_secret,
            password_secret=settings.gvmd_password_secret,
        )

    @contextmanager
    def _authenticated_gmp(self):
        credentials = self.credentials_service.get_gvmd_credentials()
        connection = UnixSocketConnection(path=self.settings.gvmd_socket_path)

        with Gmp(connection=connection) as gmp:
            gmp.authenticate(credentials.username, credentials.password)
            yield gmp

    def get_version(self) -> str:
        with self._authenticated_gmp() as gmp:
            response = gmp.get_version()
            return response

    def get_tasks(self):
        with self._authenticated_gmp() as gmp:
            return gmp.get_tasks()
