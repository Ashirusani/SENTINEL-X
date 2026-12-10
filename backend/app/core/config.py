from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    # Application settings
    app_name: str = "SENTINEL-X"
    app_env: str = "development"
    debug: bool = False
    secret_key: str
    allowed_hosts: str = "127.0.0.1,localhost"
    # Windows integrity notification settings
    windows_integrity_source_ip: str = "192.168.19.129"
    windows_integrity_max_age: int = 300

    # Database settings
    db_host: str = "127.0.0.1"
    db_port: int = 5432
    db_name: str = "sentinelx_db"
    db_user: str = "sentinelx_user"
    db_password: str

    # Authentication settings
    access_token_expire_minutes: int = 30
    token_algorithm: str = "HS256"

    # Environment configuration
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def trusted_hosts(self) -> list[str]:
        return [
            host.strip()
            for host in self.allowed_hosts.split(",")
            if host.strip()
        ]


settings = Settings()
