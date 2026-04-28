"""FastAPI application entrypoint for Voiceover Studio."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import SETTINGS, ensure_dirs
from .db import init_db
from .routers import audios, tts, voices


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_dirs()
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Voiceover Studio", version="1.0.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(tts.router, prefix="/api/tts", tags=["tts"])
    app.include_router(audios.router, prefix="/api/audios", tags=["audios"])
    app.include_router(voices.router, prefix="/api/voices", tags=["voices"])

    app.mount("/files", StaticFiles(directory=str(SETTINGS.outputs_dir)), name="files")

    if SETTINGS.frontend_dist.exists():
        assets_dir = SETTINGS.frontend_dist / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/", include_in_schema=False)
        async def _index() -> FileResponse:
            return FileResponse(SETTINGS.frontend_dist / "index.html")

        @app.get("/{path:path}", include_in_schema=False)
        async def _spa(path: str) -> FileResponse:
            candidate = SETTINGS.frontend_dist / path
            if candidate.is_file():
                return FileResponse(candidate)
            return FileResponse(SETTINGS.frontend_dist / "index.html")

    else:
        @app.get("/", include_in_schema=False)
        async def _missing_frontend() -> dict:
            return {
                "status": "ok",
                "frontend": "missing",
                "message": (
                    "Frontend has not been built. Run `npm install && npm run build` "
                    "inside voiceover_studio/frontend, then restart the server."
                ),
            }

    return app


app = create_app()
