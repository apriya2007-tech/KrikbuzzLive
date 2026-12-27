from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from database import get_db
from models import User, ChatMessage
from match_models import Match
from auth import current_user
from ai_service import moderate_fan_message

router = APIRouter(
    prefix="/api/chat",
    tags=["Fan Chat"]
)


class ChatData(BaseModel):
    match_id: str = Field(min_length=1, max_length=50)
    message: str = Field(min_length=1, max_length=500)


@router.post("/")
def send_message(
    data: ChatData,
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

    message_text = data.message.strip()

    if not message_text:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    moderation_result = moderate_fan_message(message_text)

    if not moderation_result["approved"]:
        raise HTTPException(
            status_code=400,
            detail=moderation_result["reason"]
        )

    chat = ChatMessage(
        user_id=user.id,
        match_id=data.match_id,
        message=message_text
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return {
        "message": "Chat message sent successfully",
        "chat_id": chat.id,
        "user_name": user.name,
        "match_id": chat.match_id,
        "chat_message": chat.message,
        "moderation": "approved",
        "created_at": chat.created_at
    }


@router.get("/{match_id}")
def get_messages(
    match_id: str,
    db: Session = Depends(get_db)
):
    messages = (
        db.query(ChatMessage, User.name)
        .join(User, ChatMessage.user_id == User.id)
        .filter(ChatMessage.match_id == match_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": chat.id,
            "user_name": user_name,
            "message": chat.message,
            "created_at": chat.created_at
        }
        for chat, user_name in messages
    ]