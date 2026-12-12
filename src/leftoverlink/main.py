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

# Read allowed origins from the CORS_ORIGINS environment variable.
# You can put one URL, or several separated by commas. No trailing slash.
cors_origins_env = os.getenv("CORS_ORIGINS", "")
env_origins = [
    o.strip().rstrip("/")
    for o in cors_origins_env.split(",")
    if o.strip()
]

allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
] + env_origins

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
        "version": "cors-fix-2",
        "allowed_origins": allowed_origins,
        "cors_origins_env": cors_origins_env,
    }