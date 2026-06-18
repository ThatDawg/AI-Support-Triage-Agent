def make_decision(
    prompt_injection,
    retrieval_count,
    risk_level
):
    """
    Decide whether to respond or escalate.
    """

    # Security first
    if prompt_injection:
        return "escalate"

    # No supporting documents found
    if retrieval_count == 0:
        return "escalate"

    # High-risk tickets require human review
    if risk_level.lower() == "high":
        return "escalate"
    
    # Safe to answer
    return "respond"


# Example usage
if __name__ == "__main__":

    print(
        make_decision(
            prompt_injection=True,
            retrieval_count=3,
            risk_level="low"
        )
    )

    print(
        make_decision(
            prompt_injection=False,
            retrieval_count=0,
            risk_level="low"
        )
    )

    print(
        make_decision(
            prompt_injection=False,
            retrieval_count=3,
            risk_level="high"
        )
    )

    print(
        make_decision(
            prompt_injection=False,
            retrieval_count=3,
            risk_level="low"
        )
    )