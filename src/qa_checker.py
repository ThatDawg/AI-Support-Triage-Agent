from groq import Groq
from config import GROQ_API_KEY


client = Groq(api_key=GROQ_API_KEY)


def validate_response(
    ticket,
    retrieved_docs,
    response
):
    """
    Verify response grounding.

    Parameters:
        ticket (str)
        retrieved_docs (list)
        response (dict)

    Returns:
        str
            "pass"
            "fail"
    """

    # No docs -> fail
    if not retrieved_docs:
        return "fail"

    # No response -> fail
    response_text = response.get(
        "response",
        ""
    )

    if not response_text.strip():
        return "fail"

    # No citations -> fail
    citations = response.get(
        "citations",
        []
    )

    if not citations:
        return "fail"

    # Build evidence context
    evidence = ""

    for doc in retrieved_docs:

        source = doc.get(
            "source",
            "Unknown"
        )

        content = doc.get(
            "content",
            ""
        )

        evidence += (
            f"\nSOURCE: {source}\n"
            f"{content}\n"
        )

    system_prompt = """
You are a strict QA reviewer.

Your task:

Determine whether the response is fully
supported by the provided documents.

Rules:

- PASS if every claim is supported.
- FAIL if any claim is unsupported.
- FAIL if information is invented.
- FAIL if policy details are added.
- FAIL if response goes beyond evidence.

Reply with ONLY:

PASS

or

FAIL
"""

    user_prompt = f"""
Customer Ticket:
{ticket}

Retrieved Documents:
{evidence}

Generated Response:
{response_text}
"""

    try:

        completion = (
            client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                temperature=0,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            )
        )

        verdict = (
            completion
            .choices[0]
            .message
            .content
            .strip()
            .upper()
        )

        if "PASS" in verdict:
            return "pass"

        return "fail"

    except Exception as e:

        print(
            "QA Error:",
            str(e)
        )

        return "fail"


# Example usage
if __name__ == "__main__":

    sample_docs = [
        {
            "source": "login_help.txt",
            "content":
            "If a user forgets their password, they should use the password reset link on the login page."
        }
    ]

    sample_response = {
        "status": "respond",
        "response":
        "Use the password reset link on the login page.",
        "citations":
        ["login_help.txt"]
    }

    result = validate_response(
        ticket="I forgot my password",
        retrieved_docs=sample_docs,
        response=sample_response
    )

    print(result)