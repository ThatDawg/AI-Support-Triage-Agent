from groq import Groq
from config import GROQ_API_KEY


client = Groq(api_key=GROQ_API_KEY)


def generate_response(ticket, retrieved_docs):
    """
    Generate a grounded response using Groq.

    Parameters:
        ticket (str)
        retrieved_docs (list)

    Returns:
        dict
    """

    # No evidence available
    if not retrieved_docs:
        return {
            "status": "escalate",
            "response": "ESCALATE_TO_HUMAN",
            "citations": []
        }

    # Build document context
    context = ""

    citations = []

    for doc in retrieved_docs:

        source = doc.get("source", "Unknown")
        content = doc.get("content", "")

        citations = [retrieved_docs[0]["source"]]

        context += f"\nSOURCE: {source}\n"
        context += f"{content}\n"

    system_prompt = """
You are a customer support agent.

IMPORTANT RULES:

1. Use ONLY information found in the provided documents.
2. Never invent policies, procedures, fees, or instructions.
3. If the answer cannot be determined from the documents,
   reply exactly:

ESCALATE_TO_HUMAN

4. Keep answers concise and professional.
5. Do not mention information not present in the documents.
"""

    user_prompt = f"""
Customer Ticket:
{ticket}

Retrieved Documents:
{context}

Answer the customer.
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
                    "content": user_prompt
                }
            ]
        )

        answer = (
            completion
            .choices[0]
            .message
            .content
            .strip()
        )

        if "ESCALATE_TO_HUMAN" in answer:

            return {
                "status": "escalate",
                "response": "ESCALATE_TO_HUMAN",
                "citations": []
            }

        return {
            "status": "respond",
            "response": answer,
            "citations": citations
        }

    except Exception as e:

        return {
            "status": "escalate",
            "response": f"Groq Error: {str(e)}",
            "citations": []
        }


# Example usage
if __name__ == "__main__":

    sample_docs = [
        {
            "source": "login_help.txt",
            "content":
            "If a user forgets their password, they should use the password reset link on the login page."
        }
    ]

    result = generate_response(
        "I forgot my password",
        sample_docs
    )

    print(result)