import importlib.util
import os
import sys
from pathlib import Path

import mongomock
import pytest
import pymongo

ROOT_DIR = Path(__file__).resolve().parents[1]
APP_MODULE_PATH = ROOT_DIR / "app.py"

pymongo.MongoClient = mongomock.MongoClient

_cached_module = None


def load_app_module():
    global _cached_module
    if _cached_module is not None:
        return _cached_module

    os.environ.setdefault("MONGO_URI", "mongodb://mongo:27017/pollsdb")
    os.environ.setdefault("BASE_URL", "http://localhost:8081")
    os.environ.setdefault("CORS_ORIGINS", "http://localhost:8081")

    spec = importlib.util.spec_from_file_location("app", APP_MODULE_PATH)
    if not spec or not spec.loader:
        raise ImportError("Unable to import app module for tests")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.modules.setdefault("app", module)
    _cached_module = module
    return module


@pytest.fixture
def app(monkeypatch):
    module = load_app_module()

    mongo_uri = os.environ["MONGO_URI"]
    base_url = os.environ["BASE_URL"]
    cors_origins = os.environ["CORS_ORIGINS"]

    monkeypatch.setenv("MONGO_URI", mongo_uri)
    monkeypatch.setenv("BASE_URL", base_url)
    monkeypatch.setenv("CORS_ORIGINS", cors_origins)

    flask_app = module.create_app()
    flask_app.config.update({
        "TESTING": True,
    })
    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_poll_payload():
    return {
        "question": "Favorite editor?",
        "options": ["VS Code", "Vim", "Emacs"],
        "is_public": True,
    }


@pytest.fixture
def create_poll(client):
    def _create(payload):
        response = client.post("/api/polls", json=payload)
        assert response.status_code == 201
        data = response.get_json()
        assert {"poll_id", "admin_secret", "share_url"} <= data.keys()
        return data

    return _create
