import pytest
from trustds.config import Settings
from trustds.services.application import Application
from scripts.datasets import retail


@pytest.fixture
def app(tmp_path):
    service = Application(
        Settings(storage_root=tmp_path, llm_provider="offline", isolated_workers=False)
    )
    yield service
    service.pool.shutdown(wait=True)


@pytest.fixture
def dataset(app):
    return app.upload(retail(n=60).to_csv(index=False).encode(), "retail.csv")
