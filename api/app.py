#!/usr/bin/env python3
"""
Simple API for PhishGuard AI
Author: Nitin Dhurve
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import asyncio
from typing import Optional

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from phishguard import PhishGuardAI

app = FastAPI(title="PhishGuard AI API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize PhishGuard
phishguard = PhishGuardAI()

class URLRequest(BaseModel):
    url: str
    deep_scan: bool = False

@app.get("/")
async def root():
    return {"message": "PhishGuard AI API", "status": "running"}

@app.get("/api/v1/health")
async def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "stats": phishguard.get_stats()
    }

@app.post("/api/v1/analyze")
async def analyze(request: URLRequest):
    try:
        result = await phishguard.analyze_url(request.url, request.deep_scan)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
