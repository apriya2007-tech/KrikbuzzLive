from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base


class Match(Base):
    __tablename__ = "matches"

    id = Column(String(50), primary_key=True)
    team_a = Column(String(100), nullable=False)
    team_b = Column(String(100), nullable=False)
    status = Column(String(20), default="live")


class Ball(Base):
    __tablename__ = "balls"

    id = Column(Integer, primary_key=True)
    match_id = Column(String(50), ForeignKey("matches.id"),
                      nullable=False, index=True)
    seq = Column(Integer, nullable=False)
    innings = Column(Integer, nullable=False)
    over_number = Column(Integer, nullable=False)
    runs = Column(Integer, default=0)
    wicket = Column(Integer, default=0)
    legal = Column(Integer, default=1)
    batter = Column(String(100), nullable=False)
    bowler = Column(String(100), nullable=False)