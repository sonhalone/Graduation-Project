import sys
from pathlib import Path
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# Add project root to path so backend package is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.config import settings
from backend.app.database.connection import Base

# Import all models so Alembic can detect them for autogenerate
import backend.app.models.constructor       # noqa: F401
import backend.app.models.driver            # noqa: F401
import backend.app.models.session           # noqa: F401
import backend.app.models.lap               # noqa: F401
import backend.app.models.telemetry         # noqa: F401
import backend.app.models.pit_stop          # noqa: F401
import backend.app.models.race_result       # noqa: F401
import backend.app.models.qualifying_result # noqa: F401
import backend.app.models.driver_standing   # noqa: F401
import backend.app.models.constructor_standing # noqa: F401
import backend.app.models.simulation        # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Override sqlalchemy.url from settings so the .env file is the single source of truth
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
