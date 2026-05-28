from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import engine, Base
from app.routes import analyze, rank, history
from app.utils.logger import setup_logger

logger = setup_logger("main")

# Automatically generate database tables
logger.info("Initializing SQLite database tables...")
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified/created successfully.")
except Exception as e:
    logger.error(f"Failed to initialize database: {e}")
    raise e

app = FastAPI(
    title="AI Resume Analyzer & ATS Scoring System",
    description="An AI-powered system that segments resumes, checks weighted skill matches, evaluates impact metrics, and calculates semantic cosine similarity scores.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS setup for frontend integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Supports direct dev local access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(analyze.router)
app.include_router(rank.router)
app.include_router(history.router)

@app.get("/")
def read_root():
    """Service health status check."""
    return {
        "status": "online",
        "service": "AI Resume Analyzer & ATS Scoring API",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting uvicorn server locally...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
