"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db import create_db_and_tables
from routers import search, navigation, sidebyside, image, parts, sync, db_browser

app = FastAPI(
    title="Catalog API",
    description="FastAPI backend for John Deere Parts Catalog",
    version="0.1.0",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables on startup
@app.on_event("startup")
def on_startup():
    """Initialize database on startup."""
    create_db_and_tables()


# Include routers
app.include_router(search.router, prefix="/api/v1", tags=["search"])
app.include_router(navigation.router, prefix="/api/v1", tags=["navigation"])
app.include_router(sidebyside.router, prefix="/api/v1", tags=["diagrams"])
app.include_router(image.router, prefix="/api/v1", tags=["images"])
app.include_router(parts.router, prefix="/api/v1", tags=["parts"])
app.include_router(sync.router, prefix="/api/v1", tags=["sync"])
app.include_router(db_browser.router, prefix="/api/v1", tags=["database"])


@app.get("/")
def root():
    """Root endpoint."""
    return {"message": "Catalog API", "version": "0.1.0"}


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}

