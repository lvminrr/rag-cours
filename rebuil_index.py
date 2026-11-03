import chromadb

from src.ingestion import load_chunks
from src.retrieval import COLLECTION, DB_DIR, build_index

chunks = load_chunks()
print(f"{len(chunks)} chunks à indexer...")
build_index(chunks)

col = chromadb.PersistentClient(path=DB_DIR).get_collection(COLLECTION)
doc = col.get(ids=["Tests_hypotheses_1_un_parametre_p20_c0"])["documents"][0]
print("Index reconstruit :", col.count(), "chunks")
print("Vérification p.20 :", doc[:60].replace("\n", " | "))
print("Dossier de l'index :", DB_DIR)