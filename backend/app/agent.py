import os
from agents import Agent
from agents.mcp import MCPServerStdio, MCPServerStdioParams
from agents.extensions.models.litellm_model import LitellmModel
from app.config import settings

PUBMED_MCP_PARAMS: MCPServerStdioParams = {
    "command": "npx",
    "args": ["@cyanheads/pubmed-mcp-server"],
    "env": {
        **os.environ,
        "MCP_LOG_LEVEL": "debug",
        "MCP_TRANSPORT_TYPE": "stdio",
        "NCBI_API_KEY": settings.ncbi_api_key,
    },
}

_mcp_server: MCPServerStdio | None = None
pubmed_agent: Agent | None = None


async def start_agent() -> None:
    global _mcp_server, pubmed_agent

    _mcp_server = MCPServerStdio(
        params=PUBMED_MCP_PARAMS,
        cache_tools_list=True,
        name="pubmed-mcp-server",
        client_session_timeout_seconds=60,
    )
    await _mcp_server.connect()

    pubmed_agent = Agent(
        name="PubMed Assistant",
        model=LitellmModel(model="openai/gpt-5-mini", api_key=settings.openai_api_key),
        instructions=(
            "You are a biomedical research assistant with access to PubMed, "
            "the largest database of biomedical literature. "
            "Help users search for, summarize, and analyze scientific articles. "
            "Always cite article titles, authors, and PMIDs when referencing specific papers."
        ),
        mcp_servers=[_mcp_server],
    )


async def stop_agent() -> None:
    global _mcp_server, pubmed_agent
    if _mcp_server is not None:
        await _mcp_server.cleanup()
        _mcp_server = None
    pubmed_agent = None
