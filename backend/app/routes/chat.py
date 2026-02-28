import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from agents import Runner, SQLiteSession
from agents.stream_events import RawResponsesStreamEvent
from openai.types.responses import ResponseTextDeltaEvent
from app.models import ChatRequest
import app.agent as agent_module

router = APIRouter()


async def stream_response(message: str, session_id: str):
    if agent_module.pubmed_agent is None:
        yield "data: " + json.dumps({"error": "Agent not initialized"}) + "\n\n"
        return

    session = SQLiteSession(session_id, "sessions.db")
    result = Runner.run_streamed(
        starting_agent=agent_module.pubmed_agent,
        input=message,
        session=session,
    )

    async for event in result.stream_events():
        if isinstance(event, RawResponsesStreamEvent):
            data = event.data
            if isinstance(data, ResponseTextDeltaEvent):
                yield "data: " + json.dumps({"delta": data.delta}) + "\n\n"

    yield "data: [DONE]\n\n"


@router.post("/chat")
async def chat(req: ChatRequest):
    return StreamingResponse(
        stream_response(req.message, req.session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
