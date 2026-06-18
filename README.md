# AI Support Triage Agent

## Overview

AI Support Triage Agent is a terminal-based customer support system that automatically analyzes support tickets, retrieves relevant documentation using a hybrid retrieval pipeline combining semantic search (ChromaDB), keyword search (BM25), and exact matching, generates grounded responses, verifies answer quality, and escalates risky or unsupported cases to human agents.

The system is designed to minimize hallucinations by using retrieval-augmented generation (RAG), deterministic decision-making, and a dedicated verification layer.

---

## Features

### Security & Guardrails

* Prompt Injection Detection
* Sensitive Request Detection
* Empty Ticket Detection
* Deterministic Escalation Rules

### Ticket Processing

* Ticket Classification
* Risk Assessment
* Priority Assignment

### Retrieval System

* ChromaDB Semantic Retrieval
* BM25 Keyword Retrieval
* Exact Search for IDs, Codes, and Keywords
* Hybrid Retrieval Pipeline

### AI Components

* Groq-Powered Response Generation
* Grounded Responses Using Retrieved Documents Only
* Groq-Based QA Verification Layer

### Monitoring

* Interaction Logging
* Terminal-Based Rich UI
* Citation Tracking
* Response Latency Tracking
* Automated Evaluation with Pass Rate

---

## Architecture

```text
Ticket
 ↓
Guardrails
 ↓
Groq Classifier
 ↓
Hybrid Retrieval
(ChromaDB + BM25 + Exact Search)
 ↓
Document Reranker
 ↓
Decision Gate
 ↓
Groq Responder
 ↓
Groq QA Reviewer
 ↓
Logger
 ↓
Response
```

---

## Project Structure

```text
support-agent-template/

├── data/
│   ├── login_help.txt
│   ├── account_help.txt
│   └── refund_policy.txt
│
├── logs/
│   └── agent_logs.txt
│
├── src/
│   ├── main.py
│   ├── guardrails.py
│   ├── classifier.py
│   ├── classifier_llm.py
│   ├── retriever.py
│   ├── bm25_retriever.py
│   ├── exact_search.py
│   ├── decision_gate.py
│   ├── responder.py
|   ├── reranker.py
│   ├── qa_checker.py
│   ├── evaluate.py
│   ├── logger.py
│   └── config.py
│
├── README.md
└── requirements.txt
```

---

## Installation

### Clone Repository

```bash
git clone <repository-url>
cd support-agent-template
```

### Create Virtual Environment

```bash
python -m venv myenv
```

### Activate Environment

Windows:

```bash
myenv\Scripts\activate
```

Linux / macOS:

```bash
source myenv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

or

```bash
pip install chromadb groq rich sentence-transformers rank-bm25
```

---

## Configuration

Create a file named:

```text
src/config.py
```

Add your Groq API key:""

```python
GROQ_API_KEY = "your_api_key_here"
```

---

## Usage

Run:

```bash
python src/main.py
```

Example:

```text
Enter Support Ticket:
I forgot my password
```

---

## Example Output


```text
Ticket:
I forgot my password

[1] Running Guardrails...
Prompt Injection: False
Sensitive Request: True

[2] Classifying Ticket...
Category: account
Priority: medium
Risk Level: low

[3] Retrieving Documents...
Documents Found: 3
Semantic Matches: 3
BM25 Matches: 3
Exact Matches: 0
Total Documents: 3
- login_help.txt
- account_help.txt
- refund_policy.txt

[4] Decision Gate...
Decision: respond
Response Time: 2.1 sec

[5] Generating Response...

[6] Running QA Check...
QA Result: pass

FINAL RESPONSE

To reset your password, please use the password reset link on the login page.               

Citations:
- login_help.txt
```

---

## Escalation Rules

The system escalates tickets when:

* Prompt injection is detected
* Retrieval returns no evidence
* Risk level is high
* QA verification fails
* Response cannot be grounded in retrieved documents

---

## Logging

Every interaction is stored in:

```text
logs/agent_logs.txt
```

Including:

* Timestamp
* Ticket
* Classification
* Decision
* Retrieved Documents
* Generated Response
* QA Result

---

## Technologies Used

* Python
* ChromaDB
* Rank-BM25
* Groq API
* Llama 3.3 70B Versatile
* Rich
* Regular Expressions (Regex)

---

## Future Improvements

* Retrieval Confidence Scoring
* Automated Benchmark Suite
* Multi-Language Support
* Streamlit Web Interface
* Advanced Threat Detection
* Knowledge Base Expansion
* Conversation Memory
* Multi-Language Support
* Web Interface
* Conversation Memory
* Advanced Threat Detection
* Automated Evaluation Suite
* Multi-Agent Architecture Experiments

---

## Design Principles

* Grounded Generation
* Retrieval-Augmented Generation (RAG)
* Deterministic Safety Controls
* Human Escalation When Uncertain
* Explainable Responses with Citations
* Production-Oriented Architecture

---

## License

This project is intended for educational, experimentation, and hackathon purposes.
