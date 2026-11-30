"""Gestion des cours : liste des PDF, ajout, suppression et réindexation."""
from pathlib import Path

import pymupdf

from src.ingestion import COURS_DIR, load_chunks
from src.retrieval import build_index, indexed_sources


def list_courses(cours_dir: Path = COURS_DIR) -> list[Path]:
    return sorted(cours_dir.glob("*.pdf")) if cours_dir.exists() else []


def save_course(name: str, data: bytes, cours_dir: Path = COURS_DIR) -> Path:
    """Enregistre un PDF importé. Lève ValueError si le fichier n'est pas un PDF lisible."""
    filename = Path(name).name  # pas de chemin : le fichier reste dans data/cours
    if not filename.lower().endswith(".pdf"):
        raise ValueError(f"{filename} n'est pas un fichier PDF.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            n_pages = doc.page_count
    except Exception:
        raise ValueError(f"{filename} n'est pas un PDF lisible.") from None
    if n_pages == 0:
        raise ValueError(f"{filename} ne contient aucune page.")
    cours_dir.mkdir(parents=True, exist_ok=True)
    path = cours_dir / filename
    path.write_bytes(data)
    return path


from src.paths import TRASH_DIR


def delete_course(filename: str, cours_dir: Path = COURS_DIR, trash_dir: Path = TRASH_DIR):
    """Retire un cours. Le PDF est déplacé dans data/corbeille, pas effacé :
    on peut l'annuler avec restore_course."""
    path = cours_dir / Path(filename).name
    if path.exists():
        trash_dir.mkdir(parents=True, exist_ok=True)
        path.replace(trash_dir / path.name)


def restore_course(filename: str, cours_dir: Path = COURS_DIR, trash_dir: Path = TRASH_DIR) -> bool:
    """Remet dans data/cours un cours retiré par delete_course."""
    path = trash_dir / Path(filename).name
    if not path.exists():
        return False
    cours_dir.mkdir(parents=True, exist_ok=True)
    path.replace(cours_dir / path.name)
    return True


def index_is_stale(cours_dir: Path = COURS_DIR) -> bool:
    """Vrai si les PDF du dossier ne correspondent plus à ceux de l'index."""
    return {p.name for p in list_courses(cours_dir)} != indexed_sources()


def reindex(cours_dir: Path = COURS_DIR) -> dict:
    """Reconstruit l'index à partir de tous les PDF du dossier.
    Renvoie le nombre de chunks et les PDF sans texte exploitable (ex. scans)."""
    chunks = load_chunks(cours_dir)
    build_index(chunks)
    sources = {c["metadata"]["source"] for c in chunks}
    empty = [p.name for p in list_courses(cours_dir) if p.name not in sources]
    return {"n_chunks": len(chunks), "empty": empty}


def pretty_name(filename: str) -> str:
    """'Tests_hypotheses_1_un_parametre.pdf' -> 'Tests hypotheses 1 un parametre'."""
    name = Path(filename).stem.replace("_", " ").replace("-", " ")
    name = " ".join(name.split())
    return name[:1].upper() + name[1:]


def page_count(path: Path) -> int:
    try:
        with pymupdf.open(path) as doc:
            return doc.page_count
    except Exception:
        return 0


def course_topics(limit: int = 3) -> list[str]:
    """Quelques titres de slides de l'index, pour proposer des questions d'exemple.
    On garde des titres de longueur raisonnable, répartis entre les cours."""
    from src.retrieval import get_collection
    try:
        data = get_collection().get(include=["documents", "metadatas"])
    except Exception:
        return []
    by_course: dict[str, list[str]] = {}
    seen = set()
    for doc, meta in sorted(zip(data["documents"], data["metadatas"]),
                            key=lambda x: (x[1]["source"], x[1]["page"])):
        title = doc.split("\n")[0].strip().rstrip(":").strip()
        letters = sum(ch.isalpha() for ch in title)
        if not (12 <= len(title) <= 60) or letters < len(title) * 0.6 or title.lower() in seen:
            continue
        seen.add(title.lower())
        by_course.setdefault(meta["source"], []).append(title)
    # on prend les titres au milieu de chaque cours (le début est souvent un plan)
    picks = []
    pools = [titles[len(titles) // 4:] or titles for titles in by_course.values()]
    step = 0
    while len(picks) < limit and any(step < len(p) for p in pools):
        for pool in pools:
            idx = step * 5
            if idx < len(pool) and len(picks) < limit:
                picks.append(pool[idx])
        step += 1
    return picks
