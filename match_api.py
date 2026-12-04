"""Run D's API independently until the team's main API is ready."""

from fastapi import FastAPI

from src.match_routes import router

app = FastAPI(title="Movie Night: Two-viewer Match")
app.include_router(router)
