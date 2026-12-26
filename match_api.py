from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from match_models import Match, Ball

router = APIRouter(
    prefix="/api/matches",
    tags=["Live Matches"]
)


@router.get("")
def get_matches(db: Session = Depends(get_db)):
    matches = db.query(Match).all()

    return [
        {
            "id": match.id,
            "team_a": match.team_a,
            "team_b": match.team_b,
            "status": match.status
        }
        for match in matches
    ]


@router.get("/{match_id}/balls")
def get_balls(
    match_id: str,
    since: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == match_id,
            Ball.seq > since
        )
        .order_by(Ball.seq.asc())
        .all()
    )

    return {
        "balls": [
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
    }


@router.get("/{match_id}/scoreboard")
def get_scoreboard(
    match_id: str,
    db: Session = Depends(get_db)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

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