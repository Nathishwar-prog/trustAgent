from fastapi.testclient import TestClient
from backend.main import create_app


def test_http_body_limit(app):
    with TestClient(create_app(app)) as client:
        response = client.post(
            "/api/datasets/upload",
            content=b"ignored",
            headers={"Content-Length": str(30 * 1024**2)},
        )
        assert response.status_code == 413
