import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")


def exact_search(query):
    """
    Search all text files for an exact match.

    Parameters:
        query (str)

    Returns:
        list
    """

    matches = []

    query = query.strip()

    if not query:
        return matches

    for filename in os.listdir(DATA_DIR):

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

                if query.lower() in content.lower():

                    matches.append(
                        {
                            "source": filename,
                            "content": content
                        }
                    )

    return matches


# Example usage
if __name__ == "__main__":

    test_query = "password"

    results = exact_search(test_query)

    print(f"\nResults for: {test_query}\n")

    if not results:
        print("No matches found.")

    for result in results:

        print(
            f"Source: {result['source']}"
        )

        print(
            f"Content: {result['content']}"
        )

        print("-" * 50)