import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.room_manager import room_manager
from app.storage import storage


@pytest.fixture
def client() -> TestClient:
    storage.reset()
    room_manager.reset()
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_state() -> None:
    storage.reset()
    room_manager.reset()
