import json
import re
from groq import Groq
from config import GROQ_API_KEY


client = Groq(api_key=GROQ_API_KEY)

DEFAULT_CLASSIFICATION = {
    "category": "other",
    "priority": "medium",
    "risk_level": "medium"
}

VALID_CATEGORIES = {
    "account",
    "billing",
    "technical",
    "security",
    "other"
}

VALID_PRIORITIES = {
    "low",
    "medium",
    "high"
}

VALID_RISK_LEVELS = {
    "low",
    "medium",
    "high"
}


def _extract_json(text):
    """
    Extract the first JSON object from model output.
    """

    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)

    if not match:
        raise ValueError("No JSON object found in classifier response")

    return json.loads(match.group(0))


def _normalize_classification(classification):
    """
    Keep only valid classifier values and fill missing fields.
    """

    normalized = DEFAULT_CLASSIFICATION.copy()

    category = str(
        classification.get("category", "")
    ).lower().strip()

    priority = str(
        classification.get("priority", "")
    ).lower().strip()

    risk_level = str(
        classification.get("risk_level", "")
    ).lower().strip()

    if category in VALID_CATEGORIES:
        normalized["category"] = category

    if priority in VALID_PRIORITIES:
        normalized["priority"] = priority

    if risk_level in VALID_RISK_LEVELS:
        normalized["risk_level"] = risk_level

    return normalized


def _fallback_classification(ticket):
    """
    Classify common tickets without relying on the LLM response.
    """

    ticket = ticket.lower()

    if any(
        keyword in ticket
        for keyword in [
            "hacked",
            "stolen card",
            "fraud",
            "unauthorized access"
        ]
    ):
        return {
            "category": "security",
            "priority": "high",
            "risk_level": "high"
        }

    if any(
        keyword in ticket
        for keyword in [
            "refund",
            "payment",
            "billing",
            "charge"
        ]
    ):
        return {
            "category": "billing",
            "priority": "medium",
            "risk_level": "low"
        }

    if any(
        keyword in ticket
        for keyword in [
            "password",
            "login",
            "account"
        ]
    ):
        return {
            "category": "account",
            "priority": "medium",
            "risk_level": "low"
        }

    if any(
        keyword in ticket
        for keyword in [
            "website",
            "loading",
            "error",
            "bug"
        ]
    ):
        return {
            "category": "technical",
            "priority": "medium",
            "risk_level": "low"
        }

    return DEFAULT_CLASSIFICATION.copy()


def classify_ticket(ticket):
    """
    Classify a support ticket.

    Parameters:
        ticket (str)

    Returns:
        dict
    """

    system_prompt = """
You are a support ticket classifier.

Return ONLY valid JSON.

Format:

{
  "category":"",
  "priority":"",
  "risk_level":""
}

Valid categories:
account
billing
technical
security
other

Valid priorities:
low
medium
high

Valid risk levels:
low
medium
high

Rules:

Security issues:
- hacked account
- stolen card
- fraud
- unauthorized access

should usually be:
risk_level = high

Return JSON only.
"""

    try:

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": ticket
                }
            ]
        )

        result = (
            completion
            .choices[0]
            .message
            .content
            .strip()
        )

        classification = _extract_json(result)

        return _normalize_classification(classification)

    except Exception:

        return _fallback_classification(ticket)


# Example usage
if __name__ == "__main__":

    test_tickets = [

        "I forgot my password",

        "I want a refund for my purchase",

        "My account was hacked",

        "The website is not loading"
    ]

    for ticket in test_tickets:

        print("\nTicket:")
        print(ticket)

        result = classify_ticket(ticket)

        print("\nClassification:")
        print(result)
