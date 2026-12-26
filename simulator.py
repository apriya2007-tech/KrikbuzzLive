import random
from match_models import Match, Ball
from database import SessionLocal


def simulate_ball():
    db = SessionLocal()

    try:
        match = db.get(Match, "demo")

        if not match:
            match = Match(
                id="demo",
                team_a="India",
                team_b="Australia",
                status="live"
            )
            db.add(match)
            db.commit()

        last_ball = (
            db.query(Ball)
            .filter(Ball.match_id == "demo")
            .order_by(Ball.seq.desc())
            .first()
        )

        seq = last_ball.seq + 1 if last_ball else 1

        innings = (seq - 1) // 120 + 1
        over_number = ((seq - 1) % 120) // 6 + 1

        outcome = random.choice(
            [0, 1, 1, 2, 3, 4, 6, "W"]
        )

        ball = Ball(
            match_id="demo",
            seq=seq,
            innings=innings,
            over_number=over_number,
            runs=0 if outcome == "W" else outcome,
            wicket=1 if outcome == "W" else 0,
            legal=1,
            batter="Player A",
            bowler="Player B"
        )

        db.add(ball)
        db.commit()
        db.refresh(ball)

        return {
            "type": "ball",
            "seq": ball.seq,
            "innings": ball.innings,
            "over": ball.over_number,
            "runs": ball.runs,
            "wicket": ball.wicket
        }

    finally:
        db.close()