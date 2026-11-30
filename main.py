import argparse
import re
from pathlib import Path

from src.generation import answer
from src.ingestion import load_chunks
from src.retrieval import DB_DIR, build_index

# L'index n'est construit que s'il n'existe pas encore.
# Pour le reconstruire (après avoir changé les PDF ou l'ingestion),
# supprime le dossier chroma_db.
if not Path(DB_DIR).exists():
    chunks = load_chunks()
    print(f"{len(chunks)} chunks à indexer...")
    build_index(chunks)
    print("Index créé.\n")

parser = argparse.ArgumentParser()
parser.add_argument("--llm", default=None,
                    help="modèle de réponse : un modèle Ollama (qwen2.5:7b) ou Claude (claude-opus-5-5)")
args = parser.parse_args()

print("Pose une question sur tes cours (tape 'q' pour quitter).")
while True:
    question = input("\n> ").strip()

    # On ignore tout caractère non alphanumérique (espaces, caractères invisibles...)
    clean = re.sub(r"\W", "", question.lower())
    if clean in ("q", "quit", "exit"):
        break
    if not clean:
        continue

    try:
        result = answer(question, model=args.llm)
    except ConnectionError:
        print("Ollama ne répond pas : lance l'application Ollama (ou `ollama serve`) puis réessaie.")
        continue
    except Exception as e:  # clé API absente ou invalide, quota...
        print(f"Erreur du modèle de réponse : {e}")
        continue
    print("\n" + result["answer"])

    if result["cited"]:
        print("\nSources citées :")
        hits = result["cited"]
    else:
        print("\nPassages consultés (aucune citation dans la réponse) :")
        hits = result["sources"]
    for hit in hits:
        m = hit["metadata"]
        print(f"  - {m['source']}, p.{m['page']}")