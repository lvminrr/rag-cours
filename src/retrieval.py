from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

DB_DIR = str(Path(__file__).resolve().parent.parent / "chroma_db")

# Pour changer de modèle d'embeddings : modifie seulement MODEL_KEY,
# puis relance rebuild_index.py (l'index doit être refait avec le même modèle).
MODEL_KEY = "bge-m3"

MODELS = {
    "e5-small": {"name": "intfloat/multilingual-e5-small", "query": "query: ", "passage": "passage: ", "max_len": 512},
    "e5-base": {"name": "intfloat/multilingual-e5-base", "query": "query: ", "passage": "passage: ", "max_len": 512},
    "bge-m3": {"name": "BAAI/bge-m3", "query": "", "passage": "", "max_len": 1024},
}
CFG = MODELS[MODEL_KEY]
COLLECTION = f"cours_{MODEL_KEY}"

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(CFG["name"])
        _model.max_seq_length = CFG["max_len"]
    return _model


def build_index(chunks: list[dict]):
    """Calcule les embeddings des chunks et les stocke dans ChromaDB."""
    client = chromadb.PersistentClient(path=DB_DIR)
    try:
        client.delete_collection(COLLECTION)  # on repart de zéro à chaque indexation
    except Exception:
        pass
    collection = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

    texts = [CFG["passage"] + c["text"] for c in chunks]
    embeddings = get_model().encode(
        texts, batch_size=16, show_progress_bar=True, normalize_embeddings=True
    )
    collection.add(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[c["metadata"] for c in chunks],
        embeddings=embeddings.tolist(),
    )
    return collection


def search(question: str, k: int = 4) -> list[dict]:
    """Renvoie les k chunks les plus proches de la question."""
    client = chromadb.PersistentClient(path=DB_DIR)
    collection = client.get_collection(COLLECTION)

    q_emb = get_model().encode([CFG["query"] + question], normalize_embeddings=True)
    res = collection.query(query_embeddings=q_emb.tolist(), n_results=k)

    return [
        {"text": doc, "metadata": meta, "score": 1 - dist}
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]