"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import observability
from settings import settings

app = FastAPI(
    title="Dashboard API",
    description="Backend-for-frontend proxy for Jaeger Query API",
    version="0.1.0",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(
    observability.router,
    prefix="/api",
    tags=["observability"],
)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Dashboard API",
        "version": "0.1.0",
        "auth_mode": settings.auth_mode,
    }


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}

