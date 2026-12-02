import pytest
from fastapi.testclient import TestClient
from trustds.config import Settings
from trustds.services.application import Application
from backend.main import create_app


def test_auth_guard(tmp_path):
    token = "x" * 40
    service = Application(
        Settings(storage_root=tmp_path, api_auth_token=token, isolated_workers=False)
    )
    with TestClient(create_app(service)) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/api/datasets").status_code == 401
        assert (
            client.get(
                "/api/datasets", headers={"Authorization": "Bearer wrong"}
            ).status_code
            == 401
        )
        assert (
            client.get(
                "/api/datasets", headers={"Authorization": "Bearer " + token}
            ).status_code
            == 200
        )


def test_production_refuses_unsecured_defaults():
    with pytest.raises(ValueError):
        Settings(app_env="production")
