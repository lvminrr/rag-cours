from pathlib import Path
import pymupdf

COURS_DIR = Path(__file__).resolve().parent.parent / "data" / "cours"
FOOTER_PREFIX = "Advanced Statistical Analysis"
MIN_CHARS = 150
CHUNK_SIZE = 2000  # une slide tient presque toujours dans un seul chunk

# Les PDF LaTeX remplacent les ligatures et certains signes par des caractères
# de contrôle invisibles (ex. "signi\x1ccance" au lieu de "signification").
# On les remet en vrais caractères pour que les mots soient bien reconnus.
CHAR_FIXES = {
    "\x1c": "fi",    # confiance, définir, Vérifier, profit
    "\x1b": "ff",    # effect, different
    "\x1e": "ffi",   # efficace, affirmées
    "\x1d": "fl",    # flush
    "\x16": "—",     # tiret cadratin
    "\x15": "–",     # tiret demi-cadratin
    "\x10": "“",     # guillemets anglais ouvrants
    "\x11": "”",     # guillemets anglais fermants
    "\x13": "«",     # guillemets français ouvrants
    "\x14": "»",     # guillemets français fermants
}


def clean_text(text: str) -> str:
    """Remplace les caractères de contrôle des PDF par leur vrai équivalent."""
    for bad, good in CHAR_FIXES.items():
        text = text.replace(bad, good)
    return text


def extract_pages(pdf_path: Path) -> list[dict]:
    """Extrait le texte de chaque page d'un PDF, sans le pied de page."""
    pages = []
    with pymupdf.open(pdf_path) as doc:
        for num, page in enumerate(doc, start=1):
            text = clean_text(page.get_text("text"))
            text = "\n".join(
                line for line in text.split("\n")
                if not line.startswith(FOOTER_PREFIX)
            ).strip()
            if text:
                pages.append({"page": num, "text": text})
    return pages


def _lines(text: str) -> list[str]:
    return [l.strip() for l in text.split("\n") if l.strip()]


def drop_animation_steps(pages: list[dict]) -> list[dict]:
    """Supprime les slides 'animées' : si presque toutes les lignes d'une page
    se retrouvent dans la page suivante, on ne garde que la dernière étape."""
    kept = []
    for i, page in enumerate(pages):
        if i + 1 < len(pages) and pages[i + 1]["page"] == page["page"] + 1:
            current = _lines(page["text"])
            following = set(_lines(pages[i + 1]["text"]))
            if len(current) >= 3 and sum(l in following for l in current) / len(current) >= 0.9:
                continue
        kept.append(page)
    return kept


def split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = 1) -> list[str]:
    """Découpe sur les retours à la ligne, sans couper les mots.
    overlap = nombre de lignes reprises au début du chunk suivant."""
    chunks, current, length = [], [], 0
    for line in text.split("\n"):
        if current and length + len(line) > chunk_size:
            chunks.append("\n".join(current))
            current = current[-overlap:] if overlap else []
            length = sum(len(l) + 1 for l in current)
        current.append(line)
        length += len(line) + 1
    if current:
        chunks.append("\n".join(current))
    return [c.strip() for c in chunks if c.strip()]


def load_chunks(cours_dir: Path = COURS_DIR) -> list[dict]:
    """Parcourt tous les PDF et renvoie les chunks avec leurs métadonnées."""
    all_chunks = []
    for pdf_path in sorted(cours_dir.glob("*.pdf")):
        pages = drop_animation_steps(extract_pages(pdf_path))
        for page in pages:
            title = page["text"].split("\n")[0].strip()
            for i, chunk in enumerate(split_text(page["text"])):
                if len(chunk) < MIN_CHARS:
                    continue
                # Un chunk qui n'est pas le premier de sa page perd le titre :
                # on le remet pour garder le contexte.
                if i > 0:
                    chunk = f"{title}\n{chunk}"
                all_chunks.append({
                    "id": f"{pdf_path.stem}_p{page['page']}_c{i}",
                    "text": chunk,
                    "metadata": {
                        "source": pdf_path.name,
                        "page": page["page"],
                    },
                })
    return all_chunks