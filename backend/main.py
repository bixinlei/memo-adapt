# Author: bixinlei
# Date: 2026-07-30
"""
MEmoAdapt Backend — FastAPI Application Entry Point.
Multimodal Emotion-Aware Adaptive Interaction Platform.
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.api.auth import router as auth_router
from app.api.emotion import router as emotion_router
from app.api.config import router as config_router
from app.api.community import router as community_router
from app.api.upload import router as upload_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: startup / shutdown."""
    # Startup: initialize database tables
    init_db()
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title=settings.APP_NAME,
    description="多模态情绪感知与自适应交互平台后端 API",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────
app.include_router(auth_router)
app.include_router(emotion_router)
app.include_router(config_router)
app.include_router(community_router)
app.include_router(upload_router)


# ── Static files ──────────────────────────────────────────────────────
# Serve uploaded files (avatars, etc.)
static_dir = Path(__file__).parent / "static"
if static_dir.is_dir():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")


# ── Root endpoint ─────────────────────────────────────────────────────

@app.get("/api")
def root():
    """API root — returns basic info."""
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "description": "多模态情绪感知与自适应交互平台",
        "endpoints": {
            "auth": {
                "register": "POST /api/auth/register",
                "login": "POST /api/auth/login",
                "profile": "GET /api/auth/profile",
                "update_profile": "PUT /api/auth/profile",
            },
            "emotion": {
                "analyze": "POST /api/emotion/analyze",
                "analyze_multi": "POST /api/emotion/analyze-multi",
                "websocket": "WS /api/emotion/ws",
                "history": "GET /api/emotion/history",
                "stats": "GET /api/emotion/history/stats",
                "trend": "GET /api/emotion/history/trend",
                "export": "GET /api/emotion/history/export",
                "delete_history": "DELETE /api/emotion/history",
            },
            "config": {
                "list": "GET /api/config",
                "update": "PUT /api/config",
                "defaults": "GET /api/config/defaults",
            },
            "community": {
                "create_post": "POST /api/community/posts",
                "list_posts": "GET /api/community/posts",
                "like_post": "POST /api/community/posts/{id}/like",
                "comments": "GET/POST /api/community/posts/{id}/comments",
                "checkin": "POST /api/community/checkin",
                "checkin_stats": "GET /api/community/checkin/stats",
                "hot_topics": "GET /api/community/hot-topics",
            },
        },
    }


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


# ── Direct run ────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
