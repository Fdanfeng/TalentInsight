"""Alembic environment config — supports both autogenerate (sync) and async migration execution."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.config import settings
from app.models.base import Base

# Import ALL models so autogenerate detects every table
from app.models.user import User  # noqa: F401
from app.models.talent import (  # noqa: F401
    Talent,
    TalentEducation,
    TalentWorkExperience,
    TalentProjectExperience,
)
from app.models.tag import TagDimension, Tag, TalentTag  # noqa: F401
from app.models.score import ScoreDimension, TalentScore  # noqa: F401
from app.models.community import Community, CommunityMember  # noqa: F401
from app.models.notification import Notification, NotificationRecipient  # noqa: F401
from app.models.file import File  # noqa: F401

config = context.config

# Use sync URL for autogenerate (inspects DB schema synchronously)
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL_SYNC)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (generate SQL without a DB connection)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    """Execute migrations with a live connection."""
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode using a sync engine."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        do_run_migrations(connection)


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
