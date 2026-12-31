
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool

from app.database.base import Base
from app.database.session import engine

# Import all models so SQLAlchemy registers their tables.
from app.database import models  # noqa: F401


# Alembic configuration
config = context.config

# Configure logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# SQLAlchemy metadata
target_metadata = Base.metadata


def run_migrations_offline():

    """Run migrations without creating a database connection."""

    database_url = engine.url.render_as_string(
        hide_password=True
    )

    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():

    """Run migrations using an active database connection."""

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
