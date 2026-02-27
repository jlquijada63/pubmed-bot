from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.agent import start_agent, stop_agent
from app.routes.chat import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await start_agent()
    yield
    await stop_agent()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
