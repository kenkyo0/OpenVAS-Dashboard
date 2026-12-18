from dataclasses import dataclass
from typing import Optional
import os

@dataclass(slots=True)
class Settings:
    app_name: str
    database_url: str
    gvmd_socket_path: str    
    dashboard_host: str
    dashboard_port: int
    gvmd_username_secret: Optional[str]
    gvmd_password_secret: Optional[str]
    
    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            app_name=os.getenv("APP_NAME", "OpenVAS Dashboard"),
            database_url=os.getenv("DATABASE_URL", "sqlite:///./dashboard.db"), #sqlite:////app/data/dashboard.db
            gvmd_socket_path=os.getenv("GVMD_SOCKET_PATH", "/run/gvmd/gvmd.sock"),
            dashboard_host=os.getenv("DASHBOARD_HOST", "127.0.0.1"),
            dashboard_port=int(os.getenv("DASHBOARD_PORT", "8080")),
            gvmd_username_secret = os.getenv("GVMD_USERNAME_SECRET_NAME"),
            gvmd_password_secret = os.getenv("GVMD_PASSWORD_SECRET_NAME"),
        )

