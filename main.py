import argparse
import re
import sys

from src.corpus import index_is_stale, list_courses, reindex
from src.generation import answer

if not list_courses():
    sys.exit("Aucun cours : dépose tes PDF dans data/cours/ (ou importe-les depuis l'appli web).")

# L'index est (re)construit automatiquement si les PDF de data/cours ont changé.
if index_is_stale():
    print("Les cours ont changé : construction de l'index...")
    result = reindex()
    print(f"Index créé : {result['n_chunks']} chunks.\n")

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