from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from match_models import Match, Ball
from ai_service import generate_commentary

router = APIRouter(
    prefix="/api/commentary",
    tags=["Match Commentary"]
)


@router.get("/{match_id}")
def get_commentary(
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

    if not latest_ball:
        return {
            "match_id": match_id,
            "commentary": "Waiting for the first ball."
        }

    ball_data = {
        "runs": latest_ball.runs,
        "wicket": latest_ball.wicket,
        "batter": latest_ball.batter,
        "bowler": latest_ball.bowler,
        "over": latest_ball.over_number
    }

    commentary = generate_commentary(ball_data)

    return {
        "match_id": match_id,
        "teams": f"{match.team_a} vs {match.team_b}",
        "over": latest_ball.over_number,
        "batter": latest_ball.batter,
        "bowler": latest_ball.bowler,
        "commentary": commentary,
        "source": "match database"
    }