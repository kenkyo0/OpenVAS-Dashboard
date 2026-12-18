from app.config import Settings
from app.secret_provider import EnvSecretProvider
from app.credentials import CredentialsService


def main() -> None:
    settings = Settings.from_env()

    if not settings.gvmd_username_secret:
        raise ValueError("GVMD_USERNAME_SECRET_NAME is not set")

    if not settings.gvmd_password_secret:
        raise ValueError("GVMD_PASSWORD_SECRET_NAME is not set")

    provider = EnvSecretProvider()

    credentials_service = CredentialsService(
        secret_provider=provider,
        username_secret=settings.gvmd_username_secret,
        password_secret=settings.gvmd_password_secret,
    )

    credentials = credentials_service.get_gvmd_credentials()

    print("Credential resolution successful.")
    print(f"Username: {credentials.username}")
    print(f"Password length: {len(credentials.password)}")


if __name__ == "__main__":
    main()
