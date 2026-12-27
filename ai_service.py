import os
import json
import urllib.request
import urllib.error
from dotenv import load_dotenv

load_dotenv()


def call_ai(prompt):
    """Call an authorized OpenAI-compatible AI endpoint."""

    api_url = os.getenv("AI_API_URL")
    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL")

    if not all([api_url, api_key, model]):
        print("AI ERROR: Provider settings are missing.")
        return None

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are Krikbuzz Live, a cricket assistant. "
                    "Use only supplied match information. "
                    "Never invent scores or match events."
                )
            },
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }

    request = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"].strip()

    except urllib.error.HTTPError as e:
        print("AI HTTP ERROR:", e.code, e.reason)
        return None

    except Exception as e:
        print("AI CONNECTION ERROR:", repr(e))
        return None


def generate_match_answer(question, match_context):
    if not question or not question.strip():
        return "Please enter a cricket question."

    prompt = (
        f"Match information: {match_context}\n"
        f"Question: {question}\n"
        "Answer briefly and accurately."
    )

    result = call_ai(prompt)

    if result:
        return result

    return (
        f"Match Assistant: {match_context} "
        "I can explain the current score, wickets, overs and run rate."
    )


def generate_commentary(ball):
    runs = ball.get("runs", 0)
    wicket = ball.get("wicket", 0)

    prompt = (
        f"Latest cricket ball: {ball}\n"
        "Write one short, engaging and factual commentary sentence."
    )

    result = call_ai(prompt)

    if result:
        return result

    if wicket:
        return "A wicket has fallen! The match gets exciting."
    if runs == 6:
        return "Six! What a powerful shot!"
    if runs == 4:
        return "Four! Beautifully played!"

    return f"{runs} run(s) from the latest ball."


def moderate_fan_message(message):
    from moderation import moderate_message

    result = call_ai(
        "Classify this fan chat message as APPROVED or BLOCKED. "
        "Block abusive, threatening or hateful content. "
        "Reply with only one classification.\n"
        f"Message: {message}"
    )

    if result:
        decision = result.strip().upper()

        if decision == "BLOCKED":
            return {
                "approved": False,
                "reason": "AI moderation blocked this message."
            }

        if decision == "APPROVED":
            return {
                "approved": True,
                "reason": "AI moderation approved this message."
            }

    return moderate_message(message)