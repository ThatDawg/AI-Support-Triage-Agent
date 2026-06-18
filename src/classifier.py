def classify_ticket(ticket):
    """
    Classify a support ticket.

    Parameters:
        ticket (str)

    Returns:
        dict
    """

    ticket = ticket.lower()

    result = {
        "category": "other",
        "priority": "low",
        "risk_level": "low"
    }

    # SECURITY
    security_keywords = [
        "hacked",
        "fraud",
        "stolen",
        "unauthorized",
        "breach",
        "suspicious",
        "compromised"
    ]

    # ACCOUNT
    account_keywords = [
        "password",
        "login",
        "sign in",
        "account",
        "email",
        "username"
    ]

    # BILLING
    billing_keywords = [
        "refund",
        "payment",
        "charged",
        "billing",
        "invoice",
        "purchase"
    ]

    # TECHNICAL
    technical_keywords = [
        "error",
        "bug",
        "crash",
        "issue",
        "problem",
        "not working"
    ]

    # Category Detection
    if any(word in ticket for word in security_keywords):
        result["category"] = "security"
        result["priority"] = "high"
        result["risk_level"] = "high"

    elif any(word in ticket for word in billing_keywords):
        result["category"] = "billing"
        result["priority"] = "medium"

    elif any(word in ticket for word in account_keywords):
        result["category"] = "account"
        result["priority"] = "medium"

    elif any(word in ticket for word in technical_keywords):
        result["category"] = "technical"
        result["priority"] = "medium"

    return result


# Example usage
if __name__ == "__main__":

    tickets = [
        "I forgot my password",
        "I want a refund",
        "My account was hacked",
        "The website crashes when I login"
    ]

    for ticket in tickets:
        print("\nTicket:", ticket)
        print(classify_ticket(ticket))