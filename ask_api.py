from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from database import get_db
from match_models import Match, Ball
from ai_service import generate_match_answer

router = APIRouter(
    prefix="/api/ask",
    tags=["Ask the Match"]
)


class AskData(BaseModel):
    match_id: str = Field(min_length=1, max_length=50)
    question: str = Field(min_length=1, max_length=300)


@router.post("/")
def ask_match(
    data: AskData,
    db: Session = Depends(get_db)
):
    match = db.get(Match, data.match_id)

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    latest_ball = (
        db.query(Ball)
        .filter(Ball.match_id == data.match_id)
        .order_by(Ball.seq.desc())
        .first()
    )

    innings = latest_ball.innings if latest_ball else 1

    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == data.match_id,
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

    question = data.question.lower()

    if any(word in question for word in ["score", "runs"]):
        answer = (
            f"{match.team_a} vs {match.team_b}: "
            f"Current innings score is {runs}/{wickets} "
            f"in {overs} overs."
        )

    elif "wicket" in question:
        answer = f"Current innings has {wickets} wickets."

    elif "over" in question:
        answer = f"Current innings overs: {overs}."

    elif any(word in question for word in ["run rate", "rr"]):
        answer = f"Current run rate is {run_rate}."

    elif "batter" in question or "batting" in question:
        batter = latest_ball.batter if latest_ball else "Not available"
        answer = f"Latest recorded batter: {batter}."

    elif "bowler" in question or "bowling" in question:
        bowler = latest_ball.bowler if latest_ball else "Not available"
        answer = f"Latest recorded bowler: {bowler}."

    else:
        answer = (
            "I can answer questions about the current score, "
            "runs, wickets, overs, run rate, batter and bowler."
        )

    match_context = (
        f"{match.team_a} vs {match.team_b}. "
        f"Current score: {runs}/{wickets} in {overs} overs. "
        f"Run rate: {run_rate}. "
        f"Latest batter: {latest_ball.batter if latest_ball else 'Not available'}. "
        f"Latest bowler: {latest_ball.bowler if latest_ball else 'Not available'}."
    )

    ai_answer = generate_match_answer(
        data.question,
        match_context
    )

    return {
        "match_id": data.match_id,
        "question": data.question,
        "answer": answer,
        "assistant_response": ai_answer,
        "source": "live match database"
    }