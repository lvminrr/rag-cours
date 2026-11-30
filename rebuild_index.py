from src.corpus import list_courses, reindex
from src.retrieval import DB_DIR

courses = list_courses()
print(f"{len(courses)} PDF dans data/cours : " + ", ".join(p.name for p in courses))
result = reindex()
print("Index reconstruit :", result["n_chunks"], "chunks")
if result["empty"]:
    print("Aucun texte extrait de :", ", ".join(result["empty"]),
          "(PDF scanné ? il faudrait d'abord le passer à l'OCR)")
print("Dossier de l'index :", DB_DIR)
