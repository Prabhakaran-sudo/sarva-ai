"""Run once (and after editing documents/schemes.json):  python -m rag.ingest"""
from rag.pipeline import ingest

if __name__ == "__main__":
    print(f"Stored {ingest()} chunks in Qdrant.")
