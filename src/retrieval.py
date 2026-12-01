import math
import re
import threading
import unicodedata
from collections import Counter
from pathlib import Path

import chromadb

from src.paths import DB_DIR as _DB_PATH

DB_DIR = str(_DB_PATH)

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

# "dense" : embeddings seuls ; "hybrid" : embeddings + BM25 fusionnés par RRF.
SEARCH_MODE = "dense"
RRF_K = 60          # constante classique de la fusion Reciprocal Rank Fusion
CANDIDATES = 20     # nombre de résultats pris dans chaque liste avant la fusion

_model = None
_collection = None
_bm25 = None


_model_lock = threading.Lock()


def get_model():
    """Charge l'outil qui lit les cours une seule fois, même si plusieurs demandes arrivent en même temps.

    sentence_transformers est importé ici et non en haut du fichier : son import prend 20 à 50 secondes,
    ce qui retardait l'ouverture de la fenêtre de l'application."""
    global _model
    with _model_lock:
        if _model is None:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer(CFG["name"])
            model.max_seq_length = CFG["max_len"]
            _model = model
    return _model


def get_collection():
    """Ouvre la collection une seule fois (au lieu d'un client par question)."""
    global _collection
    if _collection is None:
        _collection = chromadb.PersistentClient(path=DB_DIR).get_collection(COLLECTION)
    return _collection


def clear_index():
    """Supprime l'index (par exemple quand il n'y a plus aucun cours)."""
    global _collection, _bm25
    try:
        chromadb.PersistentClient(path=DB_DIR).delete_collection(COLLECTION)
    except Exception:
        pass
    _collection, _bm25 = None, None


def indexed_sources() -> set[str]:
    """Noms des fichiers PDF présents dans l'index (vide s'il n'y a pas d'index)."""
    try:
        metas = get_collection().get(include=["metadatas"])["metadatas"]
    except Exception:
        return set()
    return {m["source"] for m in metas}


def build_index(chunks: list[dict]):
    """Calcule les embeddings des chunks et les stocke dans ChromaDB."""
    global _collection, _bm25
    clear_index()  # on repart de zéro à chaque indexation
    if not chunks:
        return None
    client = chromadb.PersistentClient(path=DB_DIR)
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
    _collection, _bm25 = collection, None  # les caches doivent suivre le nouvel index
    return collection


# ---------- recherche lexicale (BM25) ----------

STOPWORDS = set("""
le la les un une des du de d l et ou en est sont a au aux ce ces cet cette que qui quoi
quel quelle quels quelles dans par pour sur avec sans ne pas plus se sa son ses on il elle
ils elles y the a an of to in is are and or for on with what which how why does do be by
""".split())


def tokenize(text: str) -> list[str]:
    """Minuscules, accents retirés, mots de 2 lettres ou plus hors mots vides.
    Les symboles isolés (α, μ, σ) sont gardés : ils comptent beaucoup en statistique."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return [t for t in re.findall(r"\w+", text) if (len(t) > 1 or not t.isascii()) and t not in STOPWORDS]


class BM25:
    """BM25 Okapi minimal : assez pour une centaine de slides, sans dépendance."""

    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in docs]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = sum(self.lens) / max(len(self.lens), 1)
        df = Counter(term for tf in self.tfs for term in tf)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> list[float]:
        terms = [t for t in tokenize(query) if t in self.idf]
        out = []
        for tf, length in zip(self.tfs, self.lens):
            s = 0.0
            for t in terms:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg_len))
            out.append(s)
        return out


def get_bm25():
    """Construit l'index BM25 à partir des textes déjà stockés dans ChromaDB."""
    global _bm25
    if _bm25 is None:
        data = get_collection().get(include=["documents", "metadatas"])
        _bm25 = (BM25(data["documents"]), data)
    return _bm25


# ---------- recherche ----------

def dense_search(question: str, n: int) -> list[dict]:
    q_emb = get_model().encode([CFG["query"] + question], normalize_embeddings=True)
    res = get_collection().query(query_embeddings=q_emb.tolist(), n_results=n)
    return [
        {"id": id_, "text": doc, "metadata": meta, "score": 1 - dist}
        for id_, doc, meta, dist in zip(
            res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]


def bm25_search(question: str, n: int) -> list[dict]:
    bm25, data = get_bm25()
    scores = bm25.scores(question)
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    return [
        {"id": data["ids"][i], "text": data["documents"][i],
         "metadata": data["metadatas"][i], "score": scores[i]}
        for i in order[:n] if scores[i] > 0
    ]


def search(question: str, k: int = 4, mode: str | None = None) -> list[dict]:
    """Renvoie les k chunks les plus pertinents pour la question.
    En mode hybride, le score renvoyé est le score RRF (pas une similarité cosinus)."""
    mode = mode or SEARCH_MODE
    if mode == "dense":
        return dense_search(question, k)
    if mode != "hybrid":
        raise ValueError(f"mode de recherche inconnu : {mode}")

    fused: dict[str, dict] = {}
    for results in (dense_search(question, CANDIDATES), bm25_search(question, CANDIDATES)):
        for rank, hit in enumerate(results, start=1):
            entry = fused.setdefault(hit["id"], {**hit, "score": 0.0})
            entry["score"] += 1 / (RRF_K + rank)
    return sorted(fused.values(), key=lambda h: h["score"], reverse=True)[:k]
