import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient


def make_stream_event(delta: str):
    from agents.stream_events import RawResponsesStreamEvent
    from openai.types.responses import ResponseTextDeltaEvent

    raw = MagicMock(spec=ResponseTextDeltaEvent)
    raw.delta = delta
    event = MagicMock(spec=RawResponsesStreamEvent)
    event.data = raw
    return event


async def fake_stream_events(deltas: list[str]):
    from agents.stream_events import RawResponsesStreamEvent
    from openai.types.responses import ResponseTextDeltaEvent

    for delta in deltas:
        raw = MagicMock(spec=ResponseTextDeltaEvent)
        raw.delta = delta
        event = RawResponsesStreamEvent(data=raw)
        yield event


def test_chat_returns_200_streaming(client, mock_pubmed_agent):
    mock_result = MagicMock()

    async def _stream():
        from agents.stream_events import RawResponsesStreamEvent
        from openai.types.responses import ResponseTextDeltaEvent
        raw = MagicMock(spec=ResponseTextDeltaEvent)
        raw.delta = "Hello"
        event = RawResponsesStreamEvent(data=raw)
        yield event

    mock_result.stream_events = _stream

    with patch("app.routes.chat.Runner") as MockRunner, \
         patch("app.routes.chat.SQLiteSession"):
        MockRunner.run_streamed.return_value = mock_result

        response = client.post(
            "/api/chat",
            json={"session_id": "test-session", "message": "What is CRISPR?"},
            headers={"Accept": "text/event-stream"},
        )

    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]


def test_chat_streams_delta_and_done(client, mock_pubmed_agent):
    mock_result = MagicMock()

    async def _stream():
        from agents.stream_events import RawResponsesStreamEvent
        from openai.types.responses import ResponseTextDeltaEvent
        for text in ["Hi", " there"]:
            raw = MagicMock(spec=ResponseTextDeltaEvent)
            raw.delta = text
            yield RawResponsesStreamEvent(data=raw)

    mock_result.stream_events = _stream

    with patch("app.routes.chat.Runner") as MockRunner, \
         patch("app.routes.chat.SQLiteSession"):
        MockRunner.run_streamed.return_value = mock_result

        response = client.post(
            "/api/chat",
            json={"session_id": "s1", "message": "hello"},
        )

    body = response.text
    assert "data: " in body
    assert "[DONE]" in body
    lines = [l for l in body.splitlines() if l.startswith("data: ") and "[DONE]" not in l]
    payloads = [json.loads(l[len("data: "):]) for l in lines]
    assert any("delta" in p for p in payloads)


def test_chat_missing_message_returns_422(client):
    response = client.post("/api/chat", json={"session_id": "s1"})
    assert response.status_code == 422


def test_chat_missing_session_id_returns_422(client):
    response = client.post("/api/chat", json={"message": "hello"})
    assert response.status_code == 422


def test_chat_empty_body_returns_422(client):
    response = client.post("/api/chat", json={})
    assert response.status_code == 422


def test_chat_agent_not_initialized_streams_error(client):
    with patch("app.agent.pubmed_agent", None), \
         patch("app.routes.chat.SQLiteSession"):
        response = client.post(
            "/api/chat",
            json={"session_id": "s1", "message": "hello"},
        )

    assert response.status_code == 200
    assert "error" in response.text
