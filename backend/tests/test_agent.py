import pytest
from app.agent import PUBMED_MCP_PARAMS


def test_pubmed_mcp_params_command():
    assert PUBMED_MCP_PARAMS["command"] == "npx"


def test_pubmed_mcp_params_args():
    assert "@cyanheads/pubmed-mcp-server" in PUBMED_MCP_PARAMS["args"]


def test_pubmed_mcp_params_env_has_ncbi_key():
    assert "NCBI_API_KEY" in PUBMED_MCP_PARAMS["env"]
    assert PUBMED_MCP_PARAMS["env"]["NCBI_API_KEY"]


def test_pubmed_mcp_params_env_has_transport():
    assert PUBMED_MCP_PARAMS["env"]["MCP_TRANSPORT_TYPE"] == "stdio"


@pytest.mark.asyncio
async def test_start_agent_sets_pubmed_agent(monkeypatch):
    import app.agent as agent_module
    from unittest.mock import AsyncMock, MagicMock

    mock_server = AsyncMock()
    mock_server.connect = AsyncMock()
    mock_server.cleanup = AsyncMock()
    mock_agent_instance = MagicMock()

    monkeypatch.setattr(agent_module, "MCPServerStdio", lambda **kw: mock_server)
    monkeypatch.setattr(agent_module, "LitellmModel", MagicMock())
    monkeypatch.setattr(agent_module, "Agent", lambda **kw: mock_agent_instance)
    monkeypatch.setattr(agent_module, "pubmed_agent", None)
    monkeypatch.setattr(agent_module, "_mcp_server", None)

    await agent_module.start_agent()

    assert agent_module.pubmed_agent is mock_agent_instance
    mock_server.connect.assert_awaited_once()

    await agent_module.stop_agent()
    assert agent_module.pubmed_agent is None


@pytest.mark.asyncio
async def test_stop_agent_cleans_up(monkeypatch):
    import app.agent as agent_module
    from unittest.mock import AsyncMock, MagicMock

    mock_server = AsyncMock()
    mock_server.connect = AsyncMock()
    mock_server.cleanup = AsyncMock()

    monkeypatch.setattr(agent_module, "MCPServerStdio", lambda **kw: mock_server)
    monkeypatch.setattr(agent_module, "LitellmModel", MagicMock())
    monkeypatch.setattr(agent_module, "Agent", lambda **kw: MagicMock())
    monkeypatch.setattr(agent_module, "pubmed_agent", None)
    monkeypatch.setattr(agent_module, "_mcp_server", None)

    await agent_module.start_agent()
    await agent_module.stop_agent()

    mock_server.cleanup.assert_awaited_once()
    assert agent_module._mcp_server is None
    assert agent_module.pubmed_agent is None
