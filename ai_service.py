def generate_match_answer(question, match_context):
    """
    Temporary fallback for the AI match assistant.
    Uses verified match information without an external LLM.
    """

    question = question.strip()

    if not question:
        return "Please enter a cricket question."

    return (
        "Match Assistant: "
        f"{match_context} "
        "Ask me about the score, wickets, overs, "
        "run rate, batter or bowler."
    )


def generate_commentary(ball):
    """Generate a basic commentary fallback from a ball event."""

    runs = ball.get("runs", 0)
    wicket = ball.get("wicket", 0)

    if wicket:
        return "A wicket has fallen! The match gets more exciting."

    if runs == 6:
        return "Six! What a powerful shot!"

    if runs == 4:
        return "Four! Beautifully played!"

    return f"{runs} run(s) from the latest ball."