"""Read PDFs from data/, split them into chunks, and store them in ChromaDB."""
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions
from pypdf import PdfReader

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DB_DIR = str(ROOT / "chroma_db")
CHUNK_SIZE = 800      # characters per chunk
CHUNK_OVERLAP = 150   # characters shared between neighbouring chunks


def embedder():
    return embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")


def chunk_text(text):
    for start in range(0, len(text), CHUNK_SIZE - CHUNK_OVERLAP):
        yield text[start:start + CHUNK_SIZE]


def build():
    ids, docs, metas = [], [], []
    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        for page_num, page in enumerate(PdfReader(pdf).pages, start=1):
            text = " ".join((page.extract_text() or "").split())
            for i, chunk in enumerate(chunk_text(text)):
                ids.append(f"{pdf.stem}-p{page_num}-c{i}")
                docs.append(chunk)
                metas.append({"source": pdf.name, "page": page_num})
    if not ids:
        raise SystemExit("No text found. Put text-based (not scanned) guideline PDFs in data/.")

    client = chromadb.PersistentClient(path=DB_DIR)
    try:
        client.delete_collection("guidelines")  # start fresh, no duplicates
    except Exception:
        pass
    collection = client.create_collection("guidelines", embedding_function=embedder())
    for i in range(0, len(ids), 500):
        collection.add(ids=ids[i:i + 500], documents=docs[i:i + 500], metadatas=metas[i:i + 500])
    print(f"Indexed {len(ids)} chunks.")
    return collection


if __name__ == "__main__":
    build()
