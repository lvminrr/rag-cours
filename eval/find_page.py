import sys
from pathlib import Path

import pymupdf

COURS_DIR = Path(__file__).resolve().parent.parent / "data" / "cours"


def main():
    if len(sys.argv) < 2:
        print('Usage : python eval/find_page.py "mot ou expression"')
        return

    keyword = " ".join(sys.argv[1:]).lower()
    found = False
    for pdf_path in sorted(COURS_DIR.glob("*.pdf")):
        pages = []
        with pymupdf.open(pdf_path) as doc:
            for num, page in enumerate(doc, start=1):
                text = page.get_text("text").replace("\n", " ").lower()
                if keyword in text:
                    pages.append(num)
        if pages:
            found = True
            print(f"{pdf_path.name} : pages {pages}")
    if not found:
        print("Aucune page trouvée.")


if __name__ == "__main__":
    main()