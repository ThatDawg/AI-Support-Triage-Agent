import os
from datetime import datetime


def log_interaction(
    ticket,
    classification,
    decision,
    retrieved_docs,
    response,
    qa_result
):
    """
    Log one complete interaction.
    """

    # Create logs folder if it doesn't exist
    logs_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "logs"
    )

    os.makedirs(logs_dir, exist_ok=True)

    log_file = os.path.join(
        logs_dir,
        "agent_logs.txt"
    )

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(log_file, "a", encoding="utf-8") as f:

        f.write("\n" + "=" * 60 + "\n")
        f.write(f"Timestamp: {timestamp}\n")

        f.write("\nTICKET:\n")
        f.write(f"{ticket}\n")

        f.write("\nCLASSIFICATION:\n")
        f.write(f"{classification}\n")

        f.write("\nDECISION:\n")
        f.write(f"{decision}\n")

        f.write("\nRETRIEVED DOCS:\n")

        for doc in retrieved_docs:
            f.write(
                f"- {doc.get('source', 'Unknown')}\n"
            )

        f.write("\nRESPONSE:\n")
        f.write(
            str(response.get("response", ""))
        )
        f.write("\n")

        f.write("\nCITATIONS:\n")
        f.write(
            str(response.get("citations", []))
        )
        f.write("\n")

        f.write("\nQA RESULT:\n")
        f.write(f"{qa_result}\n")

        f.write("=" * 60 + "\n")


# Example usage
if __name__ == "__main__":

    sample_ticket = "I forgot my password"

    sample_classification = {
        "category": "account",
        "priority": "medium",
        "risk_level": "low"
    }

    sample_docs = [
        {
            "source": "login_help.txt",
            "content": "Use password reset link."
        }
    ]

    sample_response = {
        "status": "respond",
        "response": "Use the password reset link.",
        "citations": ["login_help.txt"]
    }

    log_interaction(
        ticket=sample_ticket,
        classification=sample_classification,
        decision="respond",
        retrieved_docs=sample_docs,
        response=sample_response,
        qa_result="pass"
    )

    print("Log written successfully.")