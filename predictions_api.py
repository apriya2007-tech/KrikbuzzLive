from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel, Field

from database import get_db
from models import User, Prediction
from match_models import Match
from auth import current_user

router = APIRouter(
    prefix="/api/predictions",
    tags=["Predictions"]
)


class PredictionData(BaseModel):
    match_id: str = Field(min_length=1, max_length=50)
    predicted_winner: str = Field(min_length=1, max_length=100)


@router.post("/")
def submit_prediction(
    data: PredictionData,
    user: User = Depends(current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(
        Match.id == data.match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    if match.status != "live":
        raise HTTPException(
            status_code=400,
            detail="Predictions are closed for this match"
        )

    if data.predicted_winner not in [match.team_a, match.team_b]:
        raise HTTPException(
            status_code=400,
            detail="Choose one of the teams in this match"
        )

    existing = db.query(Prediction).filter(
        Prediction.user_id == user.id,
        Prediction.match_id == data.match_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="You have already predicted for this match"
        )

    prediction = Prediction(
        user_id=user.id,
        match_id=data.match_id,
        predicted_winner=data.predicted_winner,
        points=0
    )

    db.add(prediction)
    db.commit()
    db.refresh(prediction)

    return {
        "message": "Prediction submitted successfully",
        "prediction_id": prediction.id,
        "match_id": prediction.match_id,
        "predicted_winner": prediction.predicted_winner,
        "points": prediction.points
    }


@router.get("/my")
def my_predictions(
    user: User = Depends(current_user),
    db: Session = Depends(get_db)
):
    predictions = db.query(Prediction).filter(
        Prediction.user_id == user.id
    ).order_by(Prediction.created_at.desc()).all()

    return [
        {
            "id": item.id,
            "match_id": item.match_id,
            "predicted_winner": item.predicted_winner,
            "points": item.points,
            "created_at": item.created_at
        }
        for item in predictions
    ]


@router.get("/leaderboard")
def leaderboard(db: Session = Depends(get_db)):
    results = (
        db.query(
            User.id.label("user_id"),
            User.name.label("name"),
            func.coalesce(
                func.sum(Prediction.points), 0
            ).label("total_points")
        )
        .join(Prediction, User.id == Prediction.user_id)
        .group_by(User.id, User.name)
        .order_by(func.sum(Prediction.points).desc(), User.name.asc())
        .all()
    )

    return [
        {
            "rank": index,
            "user_id": row.user_id,
            "name": row.name,
            "total_points": row.total_points
        }
        for index, row in enumerate(results, start=1)
    ]