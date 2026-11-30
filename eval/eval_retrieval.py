import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.retrieval import MODEL_KEY, SEARCH_MODE, search  # noqa: E402

QUESTIONS_FILE = ROOT / "eval" / "questions.json"
RESULTS_FILE = ROOT / "eval" / "results.csv"
K = 4


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--split", choices=["dev", "test", "all"], default="dev",
        help="dev : réglages (par défaut) ; test : mesure finale ; all : tout",
    )
    parser.add_argument(
        "--label", default=None,
        help="nom de la version (ex. v3-e5-base) : ajoute une ligne à eval/results.csv",
    )
    parser.add_argument(
        "--mode", choices=["dense", "hybrid"], default=None,
        help="type de recherche (par défaut : SEARCH_MODE de src/retrieval.py)",
    )
    args = parser.parse_args()
    mode = args.mode or SEARCH_MODE

    questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    questions = [q for q in questions if q["answerable"]]
    if args.split != "all":
        questions = [q for q in questions if q.get("split", "dev") == args.split]

    n = len(questions)
    if n == 0:
        print("Aucune question pour ce lot.")
        return

    hit_at_1 = hit_at_k = 0
    reciprocal_ranks = []
    misses = []

    for q in questions:
        hits = search(q["question"], k=K, mode=mode)
        rank = None
        for i, hit in enumerate(hits, start=1):
            m = hit["metadata"]
            if m["source"] == q["source"] and m["page"] in q["pages"]:
                rank = i
                break

        if rank == 1:
            hit_at_1 += 1
        if rank is not None:
            hit_at_k += 1
            reciprocal_ranks.append(1 / rank)
        else:
            reciprocal_ranks.append(0)
            misses.append((q, hits))

    mrr = sum(reciprocal_ranks) / n
    print(f"Lot : {args.split} | Modèle : {MODEL_KEY} | Recherche : {mode} | Questions évaluées : {n}")
    print(f"Hit@1 : {hit_at_1 / n:.0%}")
    print(f"Hit@{K} : {hit_at_k / n:.0%}")
    print(f"MRR   : {mrr:.3f}")

    if misses:
        print("\n--- Questions ratées ---")
        for q, hits in misses:
            print(f"\nQ : {q['question']}")
            print(f"  Attendu : {q['source']} p.{q['pages']}")
            print("  Obtenu  :", ", ".join(
                f"{h['metadata']['source'][:12]} p.{h['metadata']['page']}"
                for h in hits
            ))

    if args.label:
        new_file = not RESULTS_FILE.exists()
        with RESULTS_FILE.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new_file:
                writer.writerow(["label", "model", "split", "n", f"hit@1", f"hit@{K}", "mrr", "mode"])
            writer.writerow([
                args.label, MODEL_KEY, args.split, n,
                f"{hit_at_1 / n:.3f}", f"{hit_at_k / n:.3f}", f"{mrr:.3f}", mode,
            ])
        print(f"\nRésultat ajouté à {RESULTS_FILE.name} (label : {args.label})")


if __name__ == "__main__":
    main()