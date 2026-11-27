
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

import chromadb
from pypdf import PdfReader

# EZMBAI Knowledge Engine
# Version 0.3.0

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
DB_DIR = BASE_DIR / "vector_db"
MANIFEST_PATH = KNOWLEDGE_DIR / "sources.json"

SUPPORTED_FORMATS = {
    ".txt", ".md", ".rst", ".pdf"
}

FALLBACK_SOURCES = {
    "cfgrib.rst":
        "https://github.com/ecmwf/cfgrib",
    "eccodes.md":
        "https://github.com/ecmwf/eccodes"
}

# Load source manifest

if MANIFEST_PATH.exists():
    manifest = json.loads(
        MANIFEST_PATH.read_text(encoding="utf-8")
    )
else:
    manifest = {}

# Connect to ChromaDB

client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_or_create_collection(
    name="ezmbai_knowledge"
)

# Document extraction

def extract_document(file):

    if file.suffix.lower() == ".pdf":

        reader = PdfReader(str(file))

        return [
            (page.extract_text() or "", number)
            for number, page in enumerate(
                reader.pages, 1
            )
        ]

    return [
        (
            file.read_text(
                encoding="utf-8",
                errors="replace"
            ),
            0
        )
    ]


# Document chunking

def chunk_text(text, size=1200, overlap=200):

    chunks = []

    for start in range(
        0, len(text), size - overlap
    ):

        chunk = text[start:start + size].strip()

        if chunk:
            chunks.append(chunk)

        if start + size >= len(text):
            break

    return chunks


# Import statistics

imported = 0
skipped = 0
failed = 0
total_new_chunks = 0

print("=" * 60)
print("EZMBAI Knowledge Engine")
print("Version 0.3.0")
print("=" * 60)

# Process documents

for file in sorted(KNOWLEDGE_DIR.iterdir()):

    if not file.is_file():
        continue

    if file.suffix.lower() not in SUPPORTED_FORMATS:
        continue

    print(f"\nProcessing: {file.name}")

    try:

        checksum = hashlib.sha256(
            file.read_bytes()
        ).hexdigest()

        source_info = manifest.get(file.name, {})

        source_url = source_info.get(
            "source_url",
            FALLBACK_SOURCES.get(file.name, "")
        )

        # Check existing document

        existing = collection.get(
            where={"source": file.name},
            include=["metadatas"]
        )

        old_ids = existing["ids"]

        old_metadata = existing["metadatas"] or []

        if old_metadata and all(
            item.get("checksum") == checksum
            and item.get("source_url") == source_url
            and item.get("index_version") == "0.3.0"
            for item in old_metadata
        ):

            skipped += 1
            print("Status: UNCHANGED")
            continue

        # Extract and prepare chunks

        documents = []
        metadata = []
        ids = []

        for text, page in extract_document(file):

            for chunk in chunk_text(text):

                index = len(documents)

                documents.append(chunk)

                ids.append(
                    f"{file.name}_{checksum}_{index}"
                )

                metadata.append({
                    "source": file.name,
                    "source_url": source_url,
                    "chunk": index,
                    "page": page,
                    "checksum": checksum,
                    "index_version": "0.3.0",
                    "downloaded_at": source_info.get(
                        "downloaded_at", ""
                    ),
                    "indexed_at": datetime.now(
                        timezone.utc
                    ).isoformat()
                })

        if not documents:
            raise ValueError("No readable text found")

        # Index new document version

        for start in range(0, len(ids), 100):

            end = start + 100

            collection.upsert(
                ids=ids[start:end],
                documents=documents[start:end],
                metadatas=metadata[start:end]
            )

        # Remove outdated chunks

        new_ids = set(ids)

        outdated = [
            item for item in old_ids
            if item not in new_ids
        ]

        if outdated:
            collection.delete(ids=outdated)

        imported += 1
        total_new_chunks += len(documents)

        print("Status: INDEXED")
        print(f"Chunks: {len(documents)}")
        print(f"Source: {source_url}")

    except Exception as error:

        failed += 1

        print("Status: FAILED")
        print(f"Error: {error}")

# Final report

print("\n" + "=" * 60)
print("EZMBAI Knowledge Base Summary")
print("=" * 60)

print(f"Imported documents: {imported}")
print(f"Unchanged documents: {skipped}")
print(f"Failed documents: {failed}")
print(f"New indexed chunks: {total_new_chunks}")
print(f"Total database chunks: {collection.count()}")

print("\nKnowledge ingestion completed.")
