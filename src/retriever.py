import os
import chromadb
from chromadb.utils import embedding_functions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")

# Create/load local Chroma database
client = chromadb.PersistentClient(path="./chroma_db")

# Use a sentence-transformers embedding model
embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Create or load collection
collection = client.get_or_create_collection(
    name="support_docs",
    embedding_function=embedding_function
)


def load_documents():
    """
    Load all .txt files from the data folder
    and add them to ChromaDB.
    """

    existing_docs = collection.count()

    # Avoid duplicate loading
    if existing_docs > 0:
        print(f"Collection already contains {existing_docs} documents.")
        return

    documents = []
    ids = []
    metadatas = []

    for filename in os.listdir(DATA_DIR):
        if filename.endswith(".txt"):

            file_path = os.path.join(DATA_DIR, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            documents.append(content)
            ids.append(filename)
            metadatas.append({"source": filename})

    if documents:
        collection.add(
            documents=documents,
            ids=ids,
            metadatas=metadatas
        )

        print(f"Loaded {len(documents)} documents into ChromaDB.")
    else:
        print("No .txt files found.")


def retrieve(query, top_k=3):
    """
    Search for relevant documents.

    Args:
        query (str): User query
        top_k (int): Number of results

    Returns:
        List of matching documents
    """

    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )

    matches = []

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]

    for doc, meta in zip(docs, metas):
        matches.append(
            {
                "source": meta["source"],
                "content": doc
            }
        )

    return matches


# Run directly for testing
if __name__ == "__main__":

    load_documents()

    query = "forgot password"

    results = retrieve(query)

    print("\nResults:\n")

    for i, result in enumerate(results, start=1):
        print(f"{i}. {result['source']}")
        print(result["content"])
        print("-" * 50)
