"""Mesure automatique de la qualité des QCM générés (src/study.py).

Contrôles simples, sans juge : ils détectent les défauts vus en relisant les QCM du modèle local.
- explication qui recopie la bonne réponse au lieu d'expliquer pourquoi elle est juste ;
- bonne réponse nettement plus longue que les autres (indice qui la trahit) ;
- propositions « fourre-tout » (aucune / toutes les réponses) ou en double ;
- généralités absentes du cours dans l'explication (« souvent », « en général »…) ;
- questions écartées parce que mal formées.

Exemple :
    python eval/eval_study.py --file "IA_M1_02_Machine Learning 1.pdf" --ranges 3-10 11-20 21-30 --label v1
Les cours lus sont ceux de data/cours (ou de RAG_DATA_DIR). Les résultats sont ajoutés à eval/results_study.csv
et les questions écrites dans eval/<label>-qcm.md pour une relecture humaine.
"""
import argparse
import csv
import re
import sys
import time
import unicodedata
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import study  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent
CATCH_ALL = re.compile(r"\b(aucune? (de ces|des)|toutes? (les|ces) (réponses|propositions)|toutes les réponses)\b", re.I)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s).split())


def repeats_answer(explanation: str, answer: str) -> bool:
    """L'explication n'apporte rien de plus que la bonne proposition."""
    e, a = norm(explanation), norm(answer)
    if not explanation.strip():
        return True
    ratio = SequenceMatcher(None, e, a).ratio()
    return ratio > 0.75 or (len(explanation) < len(answer) * 1.4 and a in e)


def check(questions: list[dict]) -> dict:
    n = len(questions)
    rep = sum(repeats_answer(q["explanation"], q["choices"][q["answer"]]) for q in questions)
    longest = 0
    for q in questions:
        lens = [len(c) for c in q["choices"]]
        good = lens[q["answer"]]
        others = [l for i, l in enumerate(lens) if i != q["answer"]]
        longest += good > 1.3 * max(others)
    catch = sum(any(CATCH_ALL.search(c) for c in q["choices"]) for q in questions)
    dup = sum(len({norm(c) for c in q["choices"]}) < 4 for q in questions)
    general = sum(bool(study.GENERALITY.search(q["explanation"])) for q in questions)
    return {"n": n, "explication_recopiee": rep, "bonne_plus_longue": longest, "fourre_tout": catch, "doublons": dup,
            "generalite_hors_cours": general}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--ranges", nargs="+", default=["3-10"])
    ap.add_argument("--count", type=int, default=4)
    ap.add_argument("--difficulty", default="moyen")
    ap.add_argument("--llm", default=None)
    ap.add_argument("--label", default="essai")
    args = ap.parse_args()

    all_q, asked, t0 = [], 0, time.time()
    md = [f"# QCM générés ({args.label})\n"]
    for r in args.ranges:
        start, end = (int(x) for x in r.split("-"))
        qs = study.make_qcm(args.file, args.count, args.difficulty, start, end, model=args.llm)
        asked += args.count
        all_q += qs
        md.append(f"\n## Pages {r}\n")
        for q in qs:
            md.append(f"**{q['question']}** (p. {q['page']})")
            md += [f"- {'✅' if i == q['answer'] else '  '} {c}" for i, c in enumerate(q["choices"])]
            md.append(f"\n*Explication* : {q['explanation']}\n")
        print(f"pages {r} : {len(qs)} questions", flush=True)

    res = check(all_q)
    res.update(ecartees=asked - len(all_q), secondes=round(time.time() - t0))
    print(res)
    (EVAL_DIR / f"{args.label}-qcm.md").write_text("\n".join(md), encoding="utf-8")
    out = EVAL_DIR / "results_study.csv"
    new = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "label", "llm", "niveau", "demandees", *res.keys()])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), args.label, args.llm or study.gen.MODEL,
                    args.difficulty, asked, *res.values()])


if __name__ == "__main__":
    main()
