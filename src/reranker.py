import json
from groq import Groq
from config import GROQ_API_KEY


client = Groq(api_key=GROQ_API_KEY)


def rerank_documents(
    query,
    documents,
    top_k=3
):
    """
    Rank documents by relevance.

    Parameters:
        query (str)
        documents (list)
        top_k (int)

    Returns:
        list
    """

    if not documents:
        return []

    if len(documents) <= top_k:
        return documents

    # Build document list for the LLM
    document_text = ""

    for i, doc in enumerate(documents):

        source = doc.get("source", "Unknown")
        content = doc.get("content", "")

        document_text += (
            f"\nDOCUMENT {i}\n"
            f"SOURCE: {source}\n"
            f"CONTENT:\n{content}\n"
        )

    system_prompt = """
You are a retrieval reranker.

Given:
- A user query
- Multiple retrieved documents

Task:
Rank documents from MOST relevant
to LEAST relevant.

Return ONLY valid JSON.

Example:

{
  "ranking": [2, 0, 1]
}

Do not explain.
Do not return anything except JSON.
"""

    user_prompt = f"""
QUERY:
{query}

DOCUMENTS:
{document_text}

Return ranking JSON.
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

        result = (
            completion
            .choices[0]
            .message
            .content
            .strip()
        )

        ranking = json.loads(result)["ranking"]

        ranked_docs = []

        for idx in ranking:

            if (
                isinstance(idx, int)
                and idx < len(documents)
            ):
                ranked_docs.append(
                    documents[idx]
                )

        return ranked_docs[:top_k]

    except Exception as e:

        print(
            "Reranker Error:",
            str(e)
        )

        # fallback
        return documents[:top_k]


# Example usage
if __name__ == "__main__":

    sample_docs = [

        {
            "source": "refund_policy.txt",
            "content":
            "Refund requests must be submitted within 30 days."
        },

        {
            "source": "login_help.txt",
            "content":
            "Use the password reset link."
        },

        {
            "source": "account_help.txt",
            "content":
            "Users can update email settings."
        }
    ]

    results = rerank_documents(
        query="I forgot my password",
        documents=sample_docs,
        top_k=2
    )

    print("\nTop Documents:\n")

    for doc in results:

        print(
            "-",
            doc["source"]
        )