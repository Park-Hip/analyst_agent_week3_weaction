# src/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.logger import get_logger
from src.api.routes import query
from src.agent.graph import get_graph

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Executes on server startup before accepting traffic."""
    logger.info("Initializing Agent Graph into cache...")
    
    graph = get_graph()
    
    yield
    logger.info("Shutting down API gracefully...")


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

origins = [
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["Monitoring"])
async def health_check():
    return {"status": "ok", "agent": "ready"}

app.include_router(query.router, tags=["Response"])




