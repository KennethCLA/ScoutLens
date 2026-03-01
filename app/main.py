from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base
from app.logging_config import configure_logging
from app.middleware import ObservabilityMiddleware
from app.routers import teams, players, matches, stats
from app.routers import health

# Import models so SQLAlchemy registers them with Base
import app.models.team  # noqa: F401
import app.models.player  # noqa: F401
import app.models.match  # noqa: F401
import app.models.player_match_stat  # noqa: F401

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="ScoutLens",
    description="Football data platform for scouting and analytics",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(ObservabilityMiddleware)

app.include_router(health.router)
app.include_router(teams.router, prefix="/api/v1")
app.include_router(players.router, prefix="/api/v1")
app.include_router(matches.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse("app/static/index.html")


app.mount("/static", StaticFiles(directory="app/static"), name="static")
