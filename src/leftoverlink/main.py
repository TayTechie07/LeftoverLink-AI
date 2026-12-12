import sys
from pathlib import Path

# Add the src directory to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from leftoverlink.api.routes import router


app = FastAPI(
    title="LeftoverLink AI",
    description="AI-powered surplus food rescue platform",
    version="1.0.0",
)

# Read the frontend URL from the environment (no trailing slash)
frontend_url = os.getenv("FRONTEND_URL", "").strip().rstrip("/")

allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]
if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    # Also allows your Vercel preview deployments of the frontend
    allow_origin_regex=r"https://leftoverlink-ai(-[a-z0-9-]+)?\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def health():
    return {"status": "ok"}


# TEMPORARY: delete this endpoint after testing
@app.get("/debug-cors")
def debug_cors():
    return {
        "version": "cors-fix-1",
        "allowed_origins": allowed_origins,
        "frontend_url": frontend_url,
    }