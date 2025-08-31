# alembic/env.py
import logging
import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import Engine

# Füge das Projektverzeichnis zum Python-Pfad hinzu
sys.path.append(os.getcwd())

# Importiere die deklarative Basis für Metadaten
try:
    from app.db.base import Base
except ImportError:
    raise ImportError(
        "Could not import 'Base' from app.db.base. Ensure the project structure is correct."
    )

# Ziel-Metadaten für Alembic
target_metadata = Base.metadata

# Konfiguriere das Logging
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

logger = logging.getLogger("alembic.env")

def get_database_url() -> str:
    """Holt die Datenbank-URL aus Umgebungsvariable oder Konfiguration."""
    return os.getenv("DATABASE_URL", config.get_main_option("sqlalchemy.url"))

def run_migrations_offline() -> None:
    """Führt Migrationen im Offline-Modus durch.
    
    Konfiguriert den Kontext mit der Datenbank-URL und führt Migrationen
    ohne Datenbankverbindung durch.
    """
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()
        logger.info("Offline migrations completed successfully")

def run_migrations_online() -> None:
    """Führt Migrationen im Online-Modus durch.
    
    Stellt eine Verbindung zur Datenbank her und führt Migrationen innerhalb
    einer Transaktion durch.
    """
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = get_database_url()
    
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, 
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()
            logger.info("Online migrations completed successfully")

# Entscheide den Migrationsmodus basierend auf dem Kontext
if context.is_offline_mode():
    logger.info("Running migrations in OFFLINE mode")
    run_migrations_offline()
else:
    logger.info("Running migrations in ONLINE mode")
    run_migrations_online()