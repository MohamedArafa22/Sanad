
from contextlib import asynccontextmanager

from fastapi import FastAPI
from langgraph.checkpoint.postgres import PostgresSaver

from app.database.connection import DATABASE_URL

from app.api.routes.tickets import router as tickets_router
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router

from app.agents.graph import build_agent_graph


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Convert SQLAlchemy URL to psycopg-compatible URL
    checkpoint_db_url = DATABASE_URL.replace(
        "postgresql+psycopg://",
        "postgresql://",
        1
    )

    # Keep the checkpointer connection alive during application runtime
    with PostgresSaver.from_conn_string(checkpoint_db_url) as checkpointer:

        # Create checkpoint tables if they do not exist
        checkpointer.setup()

        # Build the LangGraph Agent
        agent_graph = build_agent_graph(
            checkpointer=checkpointer
        )

        # Make both available to API routes
        app.state.checkpointer = checkpointer
        app.state.agent_graph = agent_graph

        yield


app = FastAPI(
    title="Sanad API",
    description="AI Customer Support & Service Desk Intelligence",
    version="1.0.0",
    lifespan=lifespan
)


# Register API Routers
app.include_router(tickets_router)
app.include_router(auth_router)
app.include_router(users_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Sanad API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Sanad Backend"
    }
