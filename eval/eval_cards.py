"""Mesure automatique de la qualité des cartes mémoire (src/study.py, make_cards).

Les fiches de départ sont créées une seule fois puis gardées (eval/fiches-cache.json) : on compare
ainsi plusieurs versions de la consigne des cartes sur exactement les mêmes fiches.

Contrôles simples, sans juge :
- recto générique (« Qu'est-ce que… ? », « Donne un exemple… », « Comment … utilise … ? ») : souvent une carte vague ;
- réponse déjà dans la question (la carte ne fait rien retenir) ;
- verso trop long (plus de 40 mots : ce n'est plus une carte) ;
- carte sans page.

Exemple :
    python eval/eval_cards.py --file "IA_M1_02_Machine Learning 1.pdf" --ranges 3-10 11-20 --label cartes-v1
Résultats ajoutés à eval/results_cards.csv, cartes écrites dans eval/<label>-cartes.md pour relecture.
"""
import argparse
import csv
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import study  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent
CACHE = EVAL_DIR / "fiches-cache.json"
GENERIC = re.compile(r"^(qu'?est[- ]ce (que|qu')|que (signifie|veut dire)|donne[zs]? un exemple|parle|explique|décri[st]"
                     r"|comment .*\b(utilise|fonctionne|marche)\b)", re.I)
STOP = set("le la les un une des de du d l à au aux en et ou est sont qui que quoi dans par pour sur avec ce cette ces se "
           "sa son ses il elle on ne pas plus quel quelle quels quelles comment pourquoi".split())


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"\w+", text.lower()) if w not in STOP and len(w) > 2}


def check(cards: list[dict]) -> dict:
    generic = sum(bool(GENERIC.match(c["front"].strip())) for c in cards)
    leak = 0
    for c in cards:
        back = words(c["back"])
        leak += bool(back) and len(back & words(c["front"])) / len(back) > 0.7
    long_back = sum(len(c["back"].split()) > 40 for c in cards)
    no_page = sum(c["page"] is None for c in cards)
    return {"n": len(cards), "recto_generique": generic, "reponse_dans_question": leak,
            "verso_trop_long": long_back, "sans_page": no_page}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--ranges", nargs="+", default=["3-10"])
    ap.add_argument("--llm", default=None)
    ap.add_argument("--label", default="essai")
    args = ap.parse_args()

    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    all_cards, md, t0 = [], [f"# Cartes générées ({args.label})\n"], time.time()
    for r in args.ranges:
        key = f"{args.file}|{r}"
        if key not in cache:
            start, end = (int(x) for x in r.split("-"))
            cache[key] = study.make_sheet(args.file, start, end, model=args.llm)
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
        t = time.time()
        cards = study.make_cards(cache[key], model=args.llm)
        print(f"pages {r} : {len(cards)} cartes en {time.time() - t:.0f} s", flush=True)
        all_cards += cards
        md.append(f"\n## Pages {r}\n")
        md += [f"- **{c['front']}**\n  {c['back']} (p. {c['page']})" for c in cards]

    res = check(all_cards)
    res["secondes"] = round(time.time() - t0)
    print(res)
    (EVAL_DIR / f"{args.label}-cartes.md").write_text("\n".join(md), encoding="utf-8")
    out = EVAL_DIR / "results_cards.csv"
    new = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "label", "llm", *res.keys()])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), args.label, args.llm or study.gen.MODEL, *res.values()])


if __name__ == "__main__":
    main()
