from alembic import command
from alembic.config import Config


def test_migrations_downgrade_y_upgrade():
    config = Config("alembic.ini")
    command.downgrade(config, "base")
    command.upgrade(config, "head")
