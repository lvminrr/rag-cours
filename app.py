import re
import time
from pathlib import Path

import chromadb
import ollama
import pymupdf
import streamlit as st

import src.generation as gen
from src.retrieval import COLLECTION, DB_DIR, MODEL_KEY, search

ROOT = Path(__file__).resolve().parent
COURS_DIR = ROOT / "data" / "cours"

st.set_page_config(page_title="RAG Cours", page_icon="📚", layout="wide")


# ---------- fonctions utilitaires ----------

def index_ready() -> bool:
    """Vrai si l'index vectoriel existe (créé par rebuild_index.py)."""
    try:
        chromadb.PersistentClient(path=DB_DIR).get_collection(COLLECTION)
        return True
    except Exception:
        return False


def installed_models() -> list[str]:
    """Liste les modèles Ollama installés (sans les modèles d'embeddings)."""
    try:
        names = [m.get("model") or m.get("name") for m in ollama.list()["models"]]
        names = [n for n in names if n and "embed" not in n]
    except Exception:
        names = []
    return names or ["qwen2.5:3b", "qwen2.5:7b"]


@st.cache_data(show_spinner=False)
def slide_image(source: str, page: int):
    """Image PNG de la slide, ou None si le PDF n'est pas disponible."""
    path = COURS_DIR / source
    if not path.exists():
        return None
    with pymupdf.open(path) as doc:
        return doc[page - 1].get_pixmap(dpi=110).tobytes("png")


def cited_numbers(text: str, n_hits: int) -> list[int]:
    """Numéros [1], [2]... cités dans la réponse du modèle."""
    return sorted({int(n) for n in re.findall(r"\[(\d+)\]", text) if 1 <= int(n) <= n_hits})


def show_sources(hits: list[dict], cited: list[int], show_images: bool):
    """Affiche la correspondance numéro -> slide, avec l'image des slides citées."""
    if not hits:
        return
    st.markdown("**Sources**")
    for i, hit in enumerate(hits, start=1):
        meta = hit["metadata"]
        is_cited = i in cited
        label = f"[{i}] {meta['source']}, p.{meta['page']}" + ("  ✅ citée" if is_cited else "")
        with st.expander(label, expanded=False):
            image = slide_image(meta["source"], meta["page"]) if show_images else None
            if image:
                st.image(image)
            else:
                st.text(hit["text"][:1200])


def render_item(item: dict, show_images: bool):
    with st.chat_message("user"):
        st.write(item["question"])
    with st.chat_message("assistant"):
        st.write(item["answer"])
        st.caption(f"{item['model']} · {item['seconds']:.0f} s")
        show_sources(item["hits"], item["cited"], show_images)


# ---------- barre latérale ----------

st.sidebar.header("Réglages")
models = installed_models()
default_index = models.index(gen.MODEL) if gen.MODEL in models else 0
model = st.sidebar.selectbox("Modèle de réponse (Ollama)", models, index=default_index)
k = st.sidebar.slider("Nombre de slides données au modèle", 2, 6, 4)
show_images = st.sidebar.checkbox("Afficher les slides sources en image", value=True)
if st.sidebar.button("Vider la conversation"):
    st.session_state.history = []
st.sidebar.caption(
    f"Embeddings : {MODEL_KEY}. Le modèle 7B est plus fiable mais plus lent "
    "(20 à 40 s par réponse sur CPU) ; le 3B est plus rapide mais refuse parfois à tort."
)

# ---------- page principale ----------

st.title("📚 RAG Cours")
st.caption(
    "Pose une question sur tes cours, en français ou en anglais. "
    "La réponse cite ses sources ([1], [2]...) ; si l'information n'est pas dans les cours, "
    "l'assistant doit le dire."
)

if not index_ready():
    st.error("Index introuvable. Lance d'abord `python rebuild_index.py`, puis relance l'application.")
    st.stop()

if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    render_item(item, show_images)

question = st.chat_input("Ta question sur les cours...")
if question:
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        t0 = time.time()
        with st.spinner("Recherche des slides pertinentes..."):
            hits = search(question, k=k)

        messages = [
            {"role": "system", "content": gen.SYSTEM_PROMPT},
            {"role": "user", "content": gen.build_user_message(question, hits)},
        ]

        def token_stream():
            for part in ollama.chat(
                model=model, messages=messages, stream=True, options={"temperature": 0.1}
            ):
                yield part["message"]["content"]

        # Le premier appel est plus lent : Ollama charge le modèle en mémoire.
        answer_text = st.write_stream(token_stream())
        seconds = time.time() - t0
        cited = cited_numbers(answer_text, len(hits))
        st.caption(f"{model} · {seconds:.0f} s")
        show_sources(hits, cited, show_images)

    st.session_state.history.append({
        "question": question,
        "answer": answer_text,
        "hits": hits,
        "cited": cited,
        "model": model,
        "seconds": seconds,
    })