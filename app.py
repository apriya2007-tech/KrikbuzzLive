import asyncio
from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    Request,
    WebSocket,
    WebSocketDisconnect
)

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import Base, engine, SessionLocal
from match_models import Match, Ball

import models
import match_models

from auth import router as auth_router
from simulator import simulate_ball
from match_api import router as match_router
from predictions_api import router as predictions_router
from chat_api import router as chat_router
from ask_api import router as ask_router
from commentary_api import router as commentary_router



# Create database tables
Base.metadata.create_all(bind=engine)


# Frontend templates
templates = Jinja2Templates(directory="templates")


# Background cricket simulator
async def run_simulator():
    while True:
        await asyncio.to_thread(simulate_ball)
        await asyncio.sleep(3)


# Get live scoreboard
def get_live_scoreboard(match_id):
    db = SessionLocal()

    try:
        match = db.get(Match, match_id)

        if not match:
            return None

        latest_ball = (
            db.query(Ball)
            .filter(Ball.match_id == match_id)
            .order_by(Ball.seq.desc())
            .first()
        )

        innings = latest_ball.innings if latest_ball else 1

        balls = (
            db.query(Ball)
            .filter(
                Ball.match_id == match_id,
                Ball.innings == innings
            )
            .all()
        )

        runs = sum(ball.runs for ball in balls)
        wickets = sum(ball.wicket for ball in balls)
        legal_balls = sum(ball.legal for ball in balls)

        overs = f"{legal_balls // 6}.{legal_balls % 6}"

        run_rate = (
            round(runs * 6 / legal_balls, 2)
            if legal_balls else 0
        )

        return {
            "match_id": match_id,
            "team_a": match.team_a,
            "team_b": match.team_b,
            "innings": innings,
            "runs": runs,
            "wickets": wickets,
            "overs": overs,
            "run_rate": run_rate
        }

    finally:
        db.close()


# Get new balls after the last sequence number
def get_new_balls(match_id, last_seq):
    db = SessionLocal()

    try:
        balls = (
            db.query(Ball)
            .filter(
                Ball.match_id == match_id,
                Ball.seq > last_seq
            )
            .order_by(Ball.seq.asc())
            .all()
        )

        return [
            {
                "seq": ball.seq,
                "innings": ball.innings,
                "over": ball.over_number,
                "runs": ball.runs,
                "wicket": ball.wicket,
                "legal": ball.legal,
                "batter": ball.batter,
                "bowler": ball.bowler
            }
            for ball in balls
        ]

    finally:
        db.close()


# Start and stop simulator with application
@asynccontextmanager
async def lifespan(app: FastAPI):

    task = asyncio.create_task(run_simulator())

    yield

    task.cancel()

    try:
        await task
    except asyncio.CancelledError:
        pass


# Create FastAPI application
app = FastAPI(
    title="Krikbuzz Live",
    description="AI-Powered Live Cricket Match Centre",
    version="1.0.0",
    lifespan=lifespan
)


# Connect static CSS and JavaScript
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# Connect frontend homepage
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Authentication routes
app.include_router(auth_router)


# Cricket match API routes
app.include_router(match_router)


# Predictions API routes
app.include_router(predictions_router)

app.include_router(chat_router)

app.include_router(ask_router)

app.include_router(commentary_router)


# Health check
@app.get("/api/health")
def health_check():
    return {"status": "ok"}


# WebSocket live cricket updates
@app.websocket("/ws/live/{match_id}")
async def live_score(
    websocket: WebSocket,
    match_id: str,
    since: int = 0
):

    await websocket.accept()

    # Check whether match exists
    scoreboard = await asyncio.to_thread(
        get_live_scoreboard,
        match_id
    )

    if scoreboard is None:
        await websocket.send_json({
            "error": "Match not found"
        })

        await websocket.close(code=1008)
        return

    last_seq = since

    try:

        while True:

            new_balls = await asyncio.to_thread(
                get_new_balls,
                match_id,
                last_seq
            )

            for ball in new_balls:

                await websocket.send_json({
                    "type": "ball",
                    "data": ball
                })

                last_seq = ball["seq"]

            if new_balls:

                scoreboard = await asyncio.to_thread(
                    get_live_scoreboard,
                    match_id
                )

                await websocket.send_json({
                    "type": "scoreboard",
                    "data": scoreboard
                })

            await asyncio.sleep(1)

    except WebSocketDisconnect:

        print(f"Client disconnected from {match_id}")