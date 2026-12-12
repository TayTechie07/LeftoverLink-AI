
import sys
from pathlib import Path

# Add the src directory to Python's import path
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from leftoverlink.api.routes import router


app = FastAPI(
    title="LeftoverLink AI",
    description="AI-powered surplus food rescue platform",
    version="1.0.0",
)

# Read allowed frontend URLs from environment variables
cors_origins = os.getenv("CORS_ORIGINS", "")

allowed_origins = [
    origin.strip().rstrip("/")
    for origin in cors_origins.split(",")
    if origin.strip()
]

print("CORS ALLOWED ORIGINS:", allowed_origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)