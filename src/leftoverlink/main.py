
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
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://leftoverlink-ai-lw7lnksvp-tayyba-s-projects1.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)