
from pathlib import Path
import time
import re
import chromadb

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "vector_db"

# EZMBAI Retrieval Engine - Version 0.5.0

COLLECTION_NAME = "ezmbai_knowledge"
MAX_QUERIES = 8
RRF_K = 60


def get_collection():

    client = chromadb.PersistentClient(
        path=str(DB_DIR)
    )

    return client.get_collection(
        name=COLLECTION_NAME
    )


def retrieve_knowledge(query, top_k=5):

    if not query.strip():
        return []

    collection = get_collection()
    count = collection.count()

    if count == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(max(1, top_k), count),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    knowledge = []

    for doc_id, document, metadata, distance in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):

        metadata = metadata or {}

        knowledge.append({
            "id": doc_id,
            "text": document,
            "source": metadata.get("source", ""),
            "url": metadata.get(
                "source_url",
                metadata.get("url", "")
            ),
            "chunk": metadata.get("chunk", 0),
            "distance": float(distance)
        })

    return knowledge


def build_search_queries(problem, diagnostics=None):

    queries = []

    def add_query(query):

        query = " ".join(query.split()).strip()

        if not query:
            return

        query = query[:2000]

        if query.casefold() not in [
            item.casefold() for item in queries
        ]:

            queries.append(query)

    if problem.strip():
        add_query(problem)

    if diagnostics:

        for error in diagnostics.get(
            "error_lines", []
        ):

            message = error.get("message", "")
            lower = message.lower()

            # ECMWF Open Data retrieval errors

            if re.search(r"\b404\b", message):

                add_query(
                    "ECMWF Open Data HTTP 404 "
                    "forecast availability request "
                    "product date time step source"
                )

            # GRIB backend and dependency errors

            elif (
                "cfgrib" in lower
                or "unrecognized engine" in lower
            ):

                add_query(
                    "cfgrib xarray unrecognized engine "
                    "ecCodes installation backend "
                    "Python environment selfcheck"
                )

            # Network errors

            elif (
                "timed out" in lower
                or "timeout" in lower
                or "connection refused" in lower
                or "connection reset" in lower
            ):

                add_query(
                    "ECMWF data download network "
                    "connection timeout retry "
                    "HTTP troubleshooting"
                )

            # Permission errors

            elif (
                "permission denied" in lower
                or "permissionerror" in lower
                or "access denied" in lower
            ):

                add_query(
                    "Linux Python data download "
                    "permission denied output file "
                    "directory access troubleshooting"
                )

            # Authentication errors

            elif re.search(
                r"\b401\b|\b403\b",
                message
            ):

                add_query(
                    message + " authentication "
                    "authorization data access"
                )

            # Skip generic traceback headers

            elif lower.startswith("traceback"):
                continue

            # Other error messages

            else:
                add_query(message)

            if len(queries) >= MAX_QUERIES:
                break

    return queries[:MAX_QUERIES]


def retrieve_advanced(
    problem,
    diagnostics=None,
    top_k=8,
    per_query=4
):

    queries = build_search_queries(
        problem,
        diagnostics
    )

    if not queries:
        return []

    collection = get_collection()
    count = collection.count()

    if count == 0:
        return []

    # Execute multiple semantic searches

    results = collection.query(
        query_texts=queries,
        n_results=min(max(1, per_query), count),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    merged = {}

    # Reciprocal Rank Fusion

    for query_index, query in enumerate(queries):

        for rank, (
            doc_id,
            document,
            metadata,
            distance
        ) in enumerate(
            zip(
                results["ids"][query_index],
                results["documents"][query_index],
                results["metadatas"][query_index],
                results["distances"][query_index]
            ),
            start=1
        ):

            metadata = metadata or {}

            score = 1.0 / (RRF_K + rank)

            if doc_id not in merged:

                merged[doc_id] = {
                    "id": doc_id,
                    "text": document,
                    "source": metadata.get(
                        "source", ""
                    ),
                    "url": metadata.get(
                        "source_url",
                        metadata.get("url", "")
                    ),
                    "chunk": metadata.get(
                        "chunk", 0
                    ),
                    "distance": float(distance),
                    "relevance_score": 0.0,
                    "matched_queries": [],
                    "query_matches": 0
                }

            item = merged[doc_id]

            item["relevance_score"] += score

            item["distance"] = min(
                item["distance"],
                float(distance)
            )

            if query not in item["matched_queries"]:

                item["matched_queries"].append(
                    query
                )

                item["query_matches"] += 1

    # Rank and deduplicate results

    ranked = sorted(
        merged.values(),
        key=lambda item: (
            -item["relevance_score"],
            item["distance"]
        )
    )

    return ranked[:max(1, top_k)]


if __name__ == "__main__":

    print("=" * 60)
    print("EZMBAI - Advanced Retrieval Engine")
    print("Version 0.5.0")
    print("=" * 60)

    from scripts.diagnostics import analyze_diagnostics

    problem = """
ERROR: HTTP 404 Not Found
ECMWF Open Data request failed.
ValueError: unrecognized engine cfgrib
WARNING: Connection timed out
ERROR: Permission denied
"""

    diagnostics = analyze_diagnostics(problem)

    safe_problem = diagnostics["sanitized_text"]

    queries = build_search_queries(
        safe_problem,
        diagnostics
    )

    print("\nGENERATED SEARCH QUERIES")

    for index, query in enumerate(queries, 1):

        print(f"\nQuery {index}:")
        print(query)

    start = time.perf_counter()

    results = retrieve_advanced(
        safe_problem,
        diagnostics,
        top_k=8,
        per_query=4
    )

    duration = time.perf_counter() - start

    for index, result in enumerate(results, 1):

        print("\n" + "=" * 60)
        print(f"RESULT {index}")
        print(f"Source: {result['source']}")
        print(f"URL: {result['url']}")
        print(f"Chunk: {result['chunk']}")
        print(f"Distance: {result['distance']:.4f}")
        print(
            "Relevance score: "
            f"{result['relevance_score']:.6f}"
        )
        print(
            "Query matches: "
            f"{result['query_matches']}"
        )

        print("\nMatched queries:")

        for query in result["matched_queries"]:
            print(f"- {query}")

        print("-" * 60)
        print(result["text"])

    print("\n" + "=" * 60)
    print(f"Search queries: {len(queries)}")
    print(f"Retrieved chunks: {len(results)}")
    print(f"Retrieval time: {duration:.3f} seconds")
    print("=" * 60)
