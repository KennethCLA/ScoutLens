from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine, Base
from app.routers import teams, players, matches, stats

# Import models so SQLAlchemy registers them with Base
import app.models.team  # noqa: F401
import app.models.player  # noqa: F401
import app.models.match  # noqa: F401
import app.models.player_match_stat  # noqa: F401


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

app.include_router(teams.router, prefix="/api/v1")
app.include_router(players.router, prefix="/api/v1")
app.include_router(matches.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "service": "ScoutLens"}
