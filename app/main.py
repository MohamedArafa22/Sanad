from fastapi import FastAPI

from app.api.routes.tickets import router as tickets_router
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router


app = FastAPI(
    title="Sanad API",
    description="AI Customer Support & Service Desk Intelligence",
    version="1.0.0"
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