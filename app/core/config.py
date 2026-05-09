from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv(override=True)


def get_env(*names: str, default: str | None = None) -> str | None:
    for name in names:
        value = os.getenv(name)
        if value is not None and value != "":
            return value
    return default

class Config:
    #APP CONFIG
    APP_NAME: str = os.getenv("APP_NAME", "default_app")
    # DATABASE CONFIG
    DATABASE_USER: str = os.getenv("DATABASE_USER")
    DATABASE_PASSWORD: str = os.getenv("DATABASE_PASSWORD")
    DATABASE_HOST: str = os.getenv("DATABASE_HOST")
    DATABASE_PORT: str = os.getenv("DATABASE_PORT")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME")
    DATABASE_DRIVER: str = os.getenv("DATABASE_DRIVER")
    #JWT CONFIG
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "secret")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

    # init db / system owner
    SYSTEM_OWNER_EMAIL = get_env(
        "SYSTEM_OWNER_EMAIL",
        "DB_INIT_SYSTEM_OWNER_EMAIL",
        "DB_INIT_SUPERADMIN_EMAIL",
    )
    SYSTEM_OWNER_PASSWORD = get_env(
        "SYSTEM_OWNER_PASSWORD",
        "DB_INIT_SYSTEM_OWNER_PASSWORD",
        "SUPERADMIN_PASSWORD",
    )

    # Email configuration
    EMAIL_PASS_APP_PASSWORD = get_env(
        "EMAIL_PASS_APP_PASSWORD",
        "email_pass_app_password",
    )

# Instancia única para importar fácilmente en otros módulos
config = Config()
