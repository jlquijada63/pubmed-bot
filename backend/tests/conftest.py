import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture
def mock_pubmed_agent():
    agent = MagicMock()
    with patch("app.agent.pubmed_agent", agent):
        yield agent


@pytest.fixture
def client():
    """TestClient with lifespan mocked to prevent MCP subprocess."""
    with patch("app.agent.start_agent", new_callable=AsyncMock), \
         patch("app.agent.stop_agent", new_callable=AsyncMock):
        from app.main import app
        from fastapi.testclient import TestClient
        with TestClient(app, raise_server_exceptions=False) as c:
            yield c
