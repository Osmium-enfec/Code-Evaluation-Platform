"""Generic single-database configuration."""
from alembic import context
from sqlalchemy import pool
import logging

# this is the Alembic Config object, which provides
# the values of the [alembic] section of the alembic.ini file.

config = context.config

# Alembic supports two modes of migration:
# "offline" mode (non-interactive)
# "online" mode (interactive)

logger = logging.getLogger('alembic.env')


def render_item(type_, obj, autogenerate, autoupdate, compare_type, compare_server_default):
    """Apply custom rendering for Alembic operations."""
    if type_ == "type" and compare_type:
        return True
    return False


config.set_main_option('sqlalchemy.echo', 'false')
config.sqlalchemy_echo = False

# Template
target_metadata = None
