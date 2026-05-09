from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import config

SQLALCHEMY_DATABASE_URL = (
    f"{config.DATABASE_DRIVER}://{config.DATABASE_USER}:{config.DATABASE_PASSWORD}"
    f"@{config.DATABASE_HOST}:{config.DATABASE_PORT}/{config.DATABASE_NAME}?charset=utf8mb4"
)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    connect_args={"charset": "utf8mb4", "use_unicode": True}
)

Base = declarative_base()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
 