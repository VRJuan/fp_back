from logging.config import fileConfig
from sqlalchemy import pool
from alembic import context
from app.core.database import engine  # Importamos el engine desde nuestra configuración
from app.models.models_metadata import target_metadata  # Importamos los metadatos centralizados

# Configuración de logging
config = context.config
fileConfig(config.config_file_name)

def run_migrations_offline():
    """Ejecutar migraciones en modo offline."""
    context.configure(
        url=str(engine.url),  # Usa directamente la URL del engine
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Ejecutar migraciones en modo online."""
    connectable = engine  # Usa directamente el engine de SQLAlchemy

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
