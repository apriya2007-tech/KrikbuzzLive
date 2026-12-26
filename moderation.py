import re

BLOCKED_WORDS = {
    "abuseword1",
    "abuseword2",
    "badword1",
    "badword2"
}


def moderate_message(message):
    """
    Basic rule-based chat moderation.
    Checks for configured blocked words.
    """

    cleaned_message = message.strip().lower()

    if not cleaned_message:
        return {
            "approved": False,
            "reason": "Message cannot be empty."
        }

    words = re.findall(r"\b\w+\b", cleaned_message)

    if any(word in BLOCKED_WORDS for word in words):
        return {
            "approved": False,
            "reason": "Message contains inappropriate language."
        }

    return {
        "approved": True,
        "reason": "Message approved."
    }