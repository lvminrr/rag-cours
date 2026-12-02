"""Mesure de la correction des devoirs (src/study.py, grade_homework) sur des copies dont on connaît la qualité.

Chaque cas donne une question, son corrigé, ses critères et plusieurs copies, avec la fourchette de note
qu'un professeur mettrait (en part de la note maximale). Deux jeux de critères par question :
- « vagues » (« Description de la phase claire ») : ce que le modèle écrivait, qui rendait la correction indulgente ;
- « précis » : un fait vérifiable par critère, ce que la consigne demande désormais.

Une note hors de la fourchette compte comme une erreur ; on relève aussi l'écart moyen au milieu de la fourchette,
et les commentaires qui disent « il te manque » alors que la note est pleine.

Exemple :
    python eval/eval_grading.py --label notation-v1
Résultats ajoutés à eval/results_grading.csv, détail dans eval/<label>-notation.md.
"""
import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import study  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent

Q1 = {
    "question": "Expliquez comment la phase claire et la phase sombre de la photosynthèse sont interconnectées.",
    "expected": "La phase claire, dans les thylakoïdes, utilise l'énergie lumineuse captée par la chlorophylle pour couper "
                "les molécules d'eau (photolyse), ce qui libère l'O2 et produit l'ATP et le NADPH. La phase sombre (cycle de "
                "Calvin), dans le stroma, utilise cet ATP et ce NADPH pour fixer le CO2 grâce à la RuBisCO et fabriquer du "
                "glucose. Sans l'ATP et le NADPH de la phase claire, la phase sombre ne peut pas fonctionner.",
    "points": 4,
    "vagues": ["Description de la phase claire", "Description de la phase sombre", "Relation entre les deux phases"],
    "precis": ["La phase claire produit de l'ATP et du NADPH (et libère l'O2 par photolyse de l'eau)",
               "La phase sombre fixe le CO2 et fabrique du glucose",
               "La phase sombre utilise l'ATP et le NADPH produits par la phase claire"],
    "copies": [
        ("corrigé", None, (0.9, 1.0)),
        ("complète, mots d'élève", "La phase claire se passe dans les thylakoïdes : avec la lumière, la chlorophylle casse "
         "l'eau, ça libère de l'oxygène et ça fabrique de l'ATP et du NADPH. Ces deux molécules servent ensuite à la phase "
         "sombre, dans le stroma, qui fixe le CO2 et fabrique le glucose.", (0.85, 1.0)),
        ("sans ATP ni lien", "La phase claire a besoin de lumière : la chlorophylle capte l'énergie lumineuse et cela "
         "libère de l'oxygène. Ensuite la phase sombre fabrique le glucose.", (0.25, 0.6)),
        ("hors sujet", "La photosynthèse se fait dans les feuilles des plantes vertes, surtout en été quand il fait chaud.",
         (0.0, 0.15)),
    ],
}
Q2 = {
    "question": "Comparez les facteurs limitants de la photosynthèse mentionnés dans le cours.",
    "expected": "L'intensité lumineuse : la vitesse augmente avec la lumière jusqu'à un plateau. La concentration en CO2 : "
                "plus il y en a, plus c'est rapide, jusqu'à saturation. La température : les enzymes fonctionnent mal sous "
                "10 °C et sont abîmées au-delà d'environ 40 °C. Le facteur le plus rare à un instant donné fixe la vitesse : "
                "c'est le facteur limitant.",
    "points": 4,
    "vagues": ["Description de l'intensité lumineuse", "Description de la concentration en CO₂",
               "Description de la température", "Conclusion sur le facteur limitant"],
    "precis": ["La vitesse augmente avec l'intensité lumineuse jusqu'à un plateau",
               "La vitesse augmente avec la concentration en CO2 jusqu'à saturation",
               "La température : les enzymes fonctionnent mal sous 10 °C et sont abîmées au-delà d'environ 40 °C",
               "Le facteur le plus rare fixe la vitesse : c'est le facteur limitant"],
    "copies": [
        ("corrigé", None, (0.9, 1.0)),
        ("lumière et CO2 seulement", "La lumière : plus il y a de lumière, plus la photosynthèse va vite. Le CO2 aussi : "
         "plus il y en a, plus elle est rapide.", (0.2, 0.55)),
        ("trois facteurs, sans détail", "La lumière : plus il y a de lumière, plus la photosynthèse va vite. Le CO2 : plus il "
         "y en a, plus elle est rapide, jusqu'à un maximum. La température joue aussi car les enzymes n'aiment pas le froid.",
         (0.4, 0.75)),
        ("faux", "Le seul facteur limitant est l'eau : sans eau la plante ne fait pas de photosynthèse.", (0.0, 0.15)),
    ],
}


# Devoir réellement généré par l'application (critères précis), avec une copie qui a été mal notée :
# le correcteur disait « il manque le CO₂ et la température » alors que la copie les cite.
Q3 = {
    "question": "Expliquez comment la phase claire produit de l'ATP et du NADPH, et comment ces molécules sont utilisées "
                "par la phase sombre.",
    "expected": "La phase claire se déroule dans les thylakoïdes et nécessite la lumière pour produire l'ATP et le NADPH. "
                "L'énergie lumineuse captée par la chlorophylle permet de couper les molécules d'eau, libérant l'O₂ et "
                "produisant l'ATP et le NADPH, qui sont utilisés par la phase sombre pour transformer le CO₂ en glucose.",
    "points": 4,
    "precis": ["La phase claire produit l'ATP et le NADPH.", "L'énergie lumineuse est nécessaire pour la phase claire.",
               "L'ATP et le NADPH sont utilisés par la phase sombre.", "La phase sombre transforme le CO₂ en glucose."],
    "copies": [
        ("ATP produit, lien absent", "Dans les thylakoïdes, la chlorophylle capte l'énergie lumineuse : elle coupe les "
         "molécules d'eau, ce qui libère de l'oxygène et fabrique de l'ATP et du NADPH. Ensuite la phase sombre fabrique "
         "du glucose.", (0.5, 0.75)),
    ],
}
Q4 = {
    "question": "Comparez les facteurs limitants de la photosynthèse et expliquez pourquoi la lumière peut devenir le "
                "facteur limitant.",
    "expected": "Les facteurs limitants de la photosynthèse incluent l'intensité lumineuse, la concentration en CO₂ et la "
                "température. La lumière peut devenir le facteur limitant car la vitesse de la photosynthèse augmente avec "
                "l'intensité lumineuse jusqu'à un plateau.",
    "points": 4,
    "precis": ["L'intensité lumineuse peut devenir le facteur limitant.",
               "La concentration en CO₂ peut devenir le facteur limitant.",
               "La température peut devenir le facteur limitant.",
               "La lumière peut augmenter la vitesse de la photosynthèse jusqu'à un plateau."],
    "copies": [
        ("trois facteurs, sans plateau", "Les facteurs limitants sont la lumière, la quantité de CO2 et la température. "
         "Quand il n'y a pas assez de lumière, la photosynthèse ralentit, donc la lumière devient le facteur limitant.",
         (0.6, 0.85)),
        # le correcteur créditait le CO₂, absent de cette copie, en citant la phrase sur la lumière et la température
        ("lumière et température, sans CO2", "La lumière et la température peuvent limiter la photosynthèse. Quand il "
         "n'y a pas assez de lumière, la photosynthèse ralentit : la lumière devient alors le facteur limitant.",
         (0.35, 0.65)),
    ],
}


def run(label: str, model: str | None):
    rows, md = [], [f"# Notation : {label}\n"]
    for q in (Q1, Q2, Q3, Q4):
        for kind in [k for k in ("vagues", "precis") if k in q]:
            for name, copy, (lo, hi) in q["copies"]:
                question = {"question": q["question"], "expected": q["expected"], "points": q["points"],
                            "criteria": q[kind], "page": 1}
                t = time.time()
                g = study.grade_homework("", [question], [copy or q["expected"]], model=model)
                item = g["items"][0]
                ratio = item["score"] / item["max"]
                ok = lo <= ratio <= hi
                full_but_missing = ratio == 1 and "manque" in item["feedback"].lower()
                rows.append({"question": q["question"][:30], "criteres": kind, "copie": name, "note": item["score"],
                             "max": item["max"], "attendu": f"{lo:.2f}-{hi:.2f}", "ok": ok,
                             "ecart": abs(ratio - (lo + hi) / 2), "contradiction": full_but_missing,
                             "secondes": round(time.time() - t)})
                md.append(f"- **{'OK' if ok else 'HORS FOURCHETTE'}** {kind} / {name} : {item['score']}/{item['max']} "
                          f"(attendu {lo * item['max']:g} à {hi * item['max']:g})  \n  {item['feedback']}  \n"
                          f"  manque : {item['missing']}")
                print(md[-1].splitlines()[0], flush=True)
    n = len(rows)
    summary = {"date": datetime.now().strftime("%Y-%m-%d %H:%M"), "label": label, "cas": n,
               "dans_la_fourchette": sum(r["ok"] for r in rows),
               "ecart_moyen": round(sum(r["ecart"] for r in rows) / n, 3),
               "contradictions": sum(r["contradiction"] for r in rows),
               "trop_indulgent": sum(r["note"] / r["max"] > float(r["attendu"].split("-")[1]) for r in rows),
               "trop_severe": sum(r["note"] / r["max"] < float(r["attendu"].split("-")[0]) for r in rows)}
    print(summary)
    out = EVAL_DIR / "results_grading.csv"
    new = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary))
        if new:
            w.writeheader()
        w.writerow(summary)
    (EVAL_DIR / f"{label}-notation.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    run(a.label, a.model)
