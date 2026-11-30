import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import src.generation as gen  # noqa: E402
from src.retrieval import MODEL_KEY  # noqa: E402

QUESTIONS_FILE = ROOT / "eval" / "questions.json"
RESULTS_FILE = ROOT / "eval" / "results_generation.csv"


def is_refusal(text: str) -> bool:
    return "ne trouve pas cette information" in text.lower()


def matches(hit: dict, q: dict) -> bool:
    m = hit["metadata"]
    return m["source"] == q["source"] and m["page"] in q["pages"]


def fmt_pages(hits: list[dict]) -> str:
    return ", ".join(f"{h['metadata']['source'][:10]} p.{h['metadata']['page']}" for h in hits) or "-"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test", "all"], default="dev")
    parser.add_argument("--limit", type=int, default=None,
                        help="n'évalue que les N premières questions (essai rapide)")
    parser.add_argument("--only", default=None,
                        help="ids séparés par des virgules (ex. S12,T14) : essai rapide sur ces questions")
    parser.add_argument("--llm", default=None,
                        help="modèle Ollama (ex. qwen2.5:7b) ou Claude (ex. claude-opus-5-5) ; sinon celui de generation.py")
    parser.add_argument("--label", default=None, help="nom de la version, utilisé pour les fichiers de résultats")
    args = parser.parse_args()

    if args.llm:
        gen.MODEL = args.llm

    questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    if args.only:
        wanted = {x.strip() for x in args.only.split(",")}
        questions = [q for q in questions if q.get("id") in wanted]
    else:
        if args.split != "all":
            questions = [q for q in questions if q.get("split", "dev") == args.split]
        if args.limit:
            questions = questions[: args.limit]

    rows = []
    for i, q in enumerate(questions, start=1):
        t0 = time.time()
        res = gen.answer(q["question"])
        text = res["answer"]
        refused = is_refusal(text)
        cited, sources = res["cited"], res["sources"]
        rows.append({
            "q": q,
            "text": text,
            "refused": refused,
            "has_citation": bool(cited),
            "cited_ok": any(matches(h, q) for h in cited),
            "retrieved_ok": any(matches(h, q) for h in sources),
            "cited": cited,
            "sources": sources,
        })
        print(f"[{i}/{len(questions)}] {q['question'][:70]} ({time.time() - t0:.0f} s)")

    ans = [r for r in rows if r["q"]["answerable"]]
    oos = [r for r in rows if not r["q"]["answerable"]]
    answered = [r for r in ans if not r["refused"]]
    with_cit = [r for r in answered if r["has_citation"]]

    retrieved = sum(r["retrieved_ok"] for r in ans)
    wrong_refusals = sum(r["refused"] for r in ans)
    no_citation = len(answered) - len(with_cit)
    good_cited = sum(r["cited_ok"] for r in with_cit)
    oos_refused = sum(r["refused"] for r in oos)

    print(f"\n=== Génération | modèle LLM : {gen.MODEL} | embeddings : {MODEL_KEY} | lot : {args.split} ===")
    print(f"Questions du cours : {len(ans)}")
    print(f"  Bonne slide dans les extraits : {retrieved}/{len(ans)}")
    print(f"  Refus à tort : {wrong_refusals}/{len(ans)}")
    print(f"  Réponses sans citation : {no_citation}/{len(answered)}")
    print(f"  Citent une bonne page : {good_cited}/{len(with_cit)} réponses citées")
    print(f"Questions hors cours : {len(oos)}")
    print(f"  Refusées correctement : {oos_refused}/{len(oos)}")

    safe_llm = gen.MODEL.replace(":", "-").replace("/", "-")
    name = args.label or f"gen_{safe_llm}_{'only' if args.only else args.split}"
    out = ROOT / "eval" / f"{name}.md"
    lines = [f"# Réponses générées ({gen.MODEL}, embeddings {MODEL_KEY}, lot {args.split})\n"]
    for r in rows:
        q = r["q"]
        flags = []
        if q["answerable"]:
            flags.append("bonne slide retrouvée" if r["retrieved_ok"] else "BONNE SLIDE ABSENTE des extraits")
            flags.append("REFUS À TORT" if r["refused"] else ("cite une bonne page" if r["cited_ok"] else "ne cite pas la bonne page"))
        else:
            flags.append("refus correct" if r["refused"] else "A RÉPONDU HORS COURS")
        lines += [
            f"## {q.get('id', '')} — {q['question']}",
            f"**Attendu :** {q['source']} p.{q['pages']}" if q["answerable"] else "**Attendu :** refus",
            f"**Réponse de référence :** {q['reference_answer']}",
            f"**Réponse du modèle :** {r['text']}",
            f"**Pages citées :** {fmt_pages(r['cited'])}",
            f"**Pages dans les extraits :** {fmt_pages(r['sources'])}",
            f"**Bilan :** {' ; '.join(flags)}\n",
        ]
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nRéponses détaillées écrites dans : {out}")

    if not args.only:  # un essai rapide sur quelques ids ne va pas dans le tableau de résultats
        new_file = not RESULTS_FILE.exists()
        with RESULTS_FILE.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new_file:
                writer.writerow(["label", "llm", "embeddings", "split", "n_cours", "slide_retrouvee",
                                 "refus_a_tort", "sans_citation", "citent_bonne_page", "n_hors_cours",
                                 "hors_cours_refuses"])
            writer.writerow([name, gen.MODEL, MODEL_KEY, args.split, len(ans), retrieved,
                             wrong_refusals, no_citation, good_cited, len(oos), oos_refused])
        print(f"Ligne ajoutée à {RESULTS_FILE.name}")


if __name__ == "__main__":
    main()