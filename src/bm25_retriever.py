import os

from rank_bm25 import BM25Okapi


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
TOP_K = 3

_bm25 = None
_documents = []
_tokenized_documents = []


def _tokenize(text):
    """
    Convert text into lowercase tokens for BM25 matching.
    """

    return text.lower().split()


def load_bm25():
    """
    Load all .txt files from data/ and build a BM25 index.

    Returns:
        BM25Okapi
    """

    global _bm25
    global _documents
    global _tokenized_documents

    _documents = []
    _tokenized_documents = []

    for filename in sorted(os.listdir(DATA_DIR)):

        if filename.endswith(".txt"):

            file_path = os.path.join(
                DATA_DIR,
                filename
            )

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as f:

                content = f.read()

            document = {
                "source": filename,
                "content": content
            }

            _documents.append(document)
            _tokenized_documents.append(_tokenize(content))

    if not _documents:
        _bm25 = None
        return None

    _bm25 = BM25Okapi(_tokenized_documents)

    return _bm25


def bm25_retrieve(query):
    """
    Return the top 3 documents that best match the query.

    Parameters:
        query (str)

    Returns:
        list
    """

    global _bm25

    query = query.strip()

    if not query:
        return []

    # Build the index on first use if load_bm25() was not called earlier.
    if _bm25 is None:
        load_bm25()

    if _bm25 is None:
        return []

    query_tokens = _tokenize(query)
    scores = _bm25.get_scores(query_tokens)

    ranked_indexes = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    matches = []

    for index in ranked_indexes[:TOP_K]:

        matches.append(
            {
                "source": _documents[index]["source"],
                "content": _documents[index]["content"]
            }
        )

    return matches


# Example usage
if __name__ == "__main__":

    load_bm25()

    test_query = "forgot password"

    results = bm25_retrieve(test_query)

    print(f"\nResults for: {test_query}\n")

    for result in results:

        print(
            f"Source: {result['source']}"
        )

        print(
            f"Content: {result['content']}"
        )

        print("-" * 50)
