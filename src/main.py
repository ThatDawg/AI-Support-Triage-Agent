import time
from retriever import load_documents, retrieve
from bm25_retriever import (
    load_bm25,
    bm25_retrieve
)
from decision_gate import make_decision
from responder import generate_response
from qa_checker import validate_response
from logger import log_interaction
from exact_search import exact_search
from guardrails import (is_empty, contains_prompt_injection, detect_sensitive_request)
from rich.console import Console
from rich.panel import Panel
from classifier_llm import classify_ticket
from reranker import rerank_documents

console = Console()


def _with_latency(result, start):
    """
    Add pipeline latency to a result dictionary.
    """

    result["latency"] = time.time() - start

    return result


def run_pipeline(ticket):
    """
    Run the support ticket pipeline and return structured results.
    """

    start = time.time()

    if is_empty(ticket):
        return _with_latency({
            "decision": "escalate",
            "qa_result": "not_run",
            "response": None,
            "reason": "empty_ticket",
            "classification": None,
            "prompt_injection": False,
            "sensitive_request": False,
            "retrieved_docs": [],
            "bm25_docs": [],
            "exact_docs": [],
            "all_docs": []
        }, start)

    prompt_injection = contains_prompt_injection(ticket)
    sensitive_request = detect_sensitive_request(ticket)

    classification = classify_ticket(ticket)

    retrieved_docs = retrieve(ticket)
    bm25_docs = bm25_retrieve(ticket)
    exact_docs = exact_search(ticket)
    all_docs = []

    for source_list in [
        retrieved_docs,
        bm25_docs,
        exact_docs
    ]:

        for doc in source_list:

            if doc not in all_docs:
                all_docs.append(doc)
    all_docs = rerank_documents(ticket,all_docs,top_k=3)

    decision = make_decision(
        prompt_injection=prompt_injection,
        retrieval_count=len(all_docs),
        risk_level=classification["risk_level"]
    )

    if decision == "escalate":
        return _with_latency({
            "decision": decision,
            "qa_result": "not_run",
            "response": None,
            "reason": "decision_gate",
            "classification": classification,
            "prompt_injection": prompt_injection,
            "sensitive_request": sensitive_request,
            "retrieved_docs": retrieved_docs,
            "bm25_docs": bm25_docs,
            "exact_docs": exact_docs,
            "all_docs": all_docs
        }, start)

    response = generate_response(
        ticket,
        all_docs
    )

    qa_result = validate_response(
        ticket,
        all_docs,
        response
    )

    if qa_result == "fail":
        return _with_latency({
            "decision": "escalate",
            "qa_result": qa_result,
            "response": response,
            "reason": "qa_failed",
            "classification": classification,
            "prompt_injection": prompt_injection,
            "sensitive_request": sensitive_request,
            "retrieved_docs": retrieved_docs,
            "bm25_docs": bm25_docs,
            "exact_docs": exact_docs,
            "all_docs": all_docs
        }, start)

    log_interaction(
        ticket=ticket,
        classification=classification,
        decision=decision,
        retrieved_docs=all_docs,
        response=response,
        qa_result=qa_result
    )

    return _with_latency({
        "decision": decision,
        "qa_result": qa_result,
        "response": response,
        "reason": "completed",
        "classification": classification,
        "prompt_injection": prompt_injection,
        "sensitive_request": sensitive_request,
        "retrieved_docs": retrieved_docs,
        "bm25_docs": bm25_docs,
        "exact_docs": exact_docs,
        "all_docs": all_docs
    }, start)


def process_ticket(ticket):
    """
    UI wrapper for running and printing the support ticket pipeline.
    """

    console.print(
        Panel.fit(
            "SUPPORT TRIAGE AGENT",
            title="AI Agent",
            border_style="green"
        )
    )

    console.print("\n[bold cyan]Ticket:[/bold cyan]")
    console.print(ticket)

    console.print("\n[bold yellow][1] Running Guardrails...[/bold yellow]")

    result = run_pipeline(ticket)

    if result["reason"] == "empty_ticket":
        print("Result: Empty Ticket")
        return result

    print("Prompt Injection:", result["prompt_injection"])
    print("Sensitive Request:", result["sensitive_request"])

    console.print("\n[bold yellow][2] Classifying Ticket...[/bold yellow]")

    classification = result["classification"]

    print("Category:", classification["category"])
    print("Priority:", classification["priority"])
    print("Risk Level:", classification["risk_level"])

    console.print("\n[bold yellow][3] Retrieving Documents...[/bold yellow]")

    all_docs = result["all_docs"]

    print("Documents Found:", len(all_docs))

    print("Semantic Matches:", len(result["retrieved_docs"]))
    print("BM25 Matches:", len(result["bm25_docs"]))
    print("Exact Matches:", len(result["exact_docs"]))
    print("Total Documents:", len(all_docs))

    for doc in all_docs:
        print("-", doc["source"])

    console.print("\n[bold yellow][4] Decision Gate...[/bold yellow]")

    console.print(f"[green]Decision:[/green] {result['decision']}")
    print(f"Response Time: {result['latency']:.1f} sec")

    if result["reason"] == "decision_gate":
        print("\nESCALATE TO HUMAN AGENT")
        return result

    console.print("\n[bold yellow][5] Generating Response...[/bold yellow]")

    response = result["response"]

    console.print("\n[bold yellow][6] Running QA Check...[/bold yellow]")

    console.print(f"[bold green]QA Result:[/bold green] {result['qa_result']}")

    if result["reason"] == "qa_failed":
        console.print("[bold red]ESCALATE TO HUMAN AGENT[/bold red]")
        return result

    console.print(
        Panel(
            response["response"],
            title="Final Response",
            border_style="green"
        )
    )

    print("\nCitations:")

    for citation in response["citations"]:
        print("-", citation)

    return result


if __name__ == "__main__":

    load_documents()
    load_bm25()
    console.print("[bold green]Documents Loaded Successfully[/bold green]")

    while True:

        print("\n")
        ticket = input(
            "Enter Support Ticket (type 'exit' to quit): "
        )

        if ticket.lower() == "exit":
            break

        process_ticket(ticket)


