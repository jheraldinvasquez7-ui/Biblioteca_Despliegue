import os

import pytest
from alembic import command
from alembic.config import Config

from app.core.config import Settings, get_settings

settings = Settings()
test_url = settings.test_database_url
if not test_url or not test_url.rsplit("/", 1)[-1].split("?", 1)[0].endswith("_test"):
    raise RuntimeError("Configure TEST_DATABASE_URL con una base desechable terminada en _test")
os.environ["DATABASE_URL"] = test_url
get_settings.cache_clear()

alembic_cfg = Config("alembic.ini")
command.upgrade(alembic_cfg, "head")

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.database import engine
from app.core.dependencies import get_db
from app.main import app
from app.routes.auth import limiter


@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db):
    def override_get_db():
        yield db
    app.dependency_overrides[get_db] = override_get_db
    limiter.reset()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
