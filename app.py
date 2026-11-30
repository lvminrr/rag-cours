import time
from pathlib import Path

import chromadb
import ollama
import pymupdf
import streamlit as st

import src.generation as gen
from src.retrieval import COLLECTION, DB_DIR, MODEL_KEY, SEARCH_MODE, search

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


def installed_models() -> list[str] | None:
    """Liste les modèles Ollama installés (sans les modèles d'embeddings),
    ou None si Ollama ne répond pas."""
    try:
        names = [m.get("model") or m.get("name") for m in ollama.list()["models"]]
    except Exception:
        return None
    names = [n for n in names if n and "embed" not in n]
    return names or ["qwen2.5:3b", "qwen2.5:7b"]


@st.cache_data(show_spinner=False)
def slide_image(source: str, page: int):
    """Image PNG de la slide, ou None si le PDF n'est pas disponible."""
    path = COURS_DIR / source
    if not path.exists():
        return None
    with pymupdf.open(path) as doc:
        return doc[page - 1].get_pixmap(dpi=110).tobytes("png")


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
local_models = installed_models()  # None si Ollama ne répond pas
has_key = gen.claude_available()

PROVIDERS = ["Ollama (local)", "Claude (API)"]
# Par défaut : Ollama s'il tourne, sinon Claude si une clé est configurée.
default_provider = 1 if local_models is None and has_key else 0
provider = st.sidebar.radio("Fournisseur du modèle", PROVIDERS, index=default_provider)

model, unavailable = None, None
if provider == PROVIDERS[0]:
    if local_models is None:
        unavailable = ("Ollama ne répond pas. Lance l'application Ollama (ou `ollama serve`), "
                       "puis recharge la page, ou choisis Claude.")
    else:
        index = local_models.index(gen.MODEL) if gen.MODEL in local_models else 0
        model = st.sidebar.selectbox("Modèle Ollama", local_models, index=index)
        st.sidebar.caption("Tout reste sur ta machine. Le 7B est plus fiable mais plus lent "
                           "(20 à 40 s par réponse sur CPU) ; le 3B refuse parfois à tort.")
else:
    if not has_key:
        unavailable = ("Pas de clé API Anthropic. Ajoute la ligne `ANTHROPIC_API_KEY=sk-ant-...` "
                       "dans un fichier `.env` à la racine du projet, puis relance l'application, "
                       "ou choisis Ollama.")
    else:
        model = st.sidebar.selectbox("Modèle Claude", gen.CLAUDE_MODELS, index=0)
        st.sidebar.caption("Rapide et fiable, mais payant : la question et les extraits de cours "
                           "sont envoyés à l'API Anthropic.")
if unavailable:
    st.sidebar.warning(unavailable)
k = st.sidebar.slider("Nombre de slides données au modèle", 2, 6, 4)
show_images = st.sidebar.checkbox("Afficher les slides sources en image", value=True)
if st.sidebar.button("Vider la conversation"):
    st.session_state.history = []
st.sidebar.caption(f"Embeddings : {MODEL_KEY} (recherche {SEARCH_MODE}).")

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

if unavailable:
    st.info(unavailable)

# La zone de saisie reste visible mais désactivée tant qu'aucun modèle n'est utilisable.
question = st.chat_input("Ta question sur les cours...", disabled=model is None)
if question and model:
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        t0 = time.time()
        with st.spinner("Recherche des slides pertinentes..."):
            hits = search(question, k=k)

        # Le premier appel est plus lent : Ollama charge le modèle en mémoire.
        try:
            answer_text = st.write_stream(gen.stream_llm(gen.build_messages(question, hits), model=model))
        except Exception as e:  # Ollama arrêté, clé API invalide, quota dépassé...
            st.error(f"Le modèle {model} n'a pas pu répondre : {e}")
            st.stop()
        seconds = time.time() - t0
        cited = [hits.index(h) + 1 for h in gen.extract_cited(answer_text, hits)]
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