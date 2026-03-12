from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import engine, Base
import api

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables
    Base.metadata.create_all(bind=engine)
    yield
    # Cleanup on shutdown

app = FastAPI(
    title="Helmsman",
    description="Self-Healing Multi-Tenant Deployment Platform",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(api.router)

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/")
def read_root():
    return {"message": "Welcome to Helmsman API. Try /docs for Swagger UI."}
