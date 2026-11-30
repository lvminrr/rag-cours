"""Outils de révision : fiches, QCM, devoirs et correction.

Tout part du texte des pages du cours (pas de la mémoire du modèle), et chaque
élément produit garde le numéro de la page d'où il vient, pour que l'élève vérifie.
Le cours est découpé en blocs de quelques pages : un petit modèle local tient ainsi
dans sa fenêtre de contexte, et la progression peut être affichée bloc par bloc.
"""
import json
import random
import re
from pathlib import Path

import src.generation as gen
from src.ingestion import COURS_DIR, drop_animation_steps, extract_pages

BLOCK_CHARS = 6000   # environ 1 500 mots par bloc
DIFFICULTIES = {
    "facile": "des questions simples de restitution : définitions, vocabulaire, faits du cours",
    "moyen": "des questions de compréhension : expliquer, comparer, relier deux notions du cours",
    "difficile": "des questions d'application et de raisonnement : cas concrets, calculs, pièges classiques",
}


# ---------- texte du cours ----------

def course_pages(filename: str, start: int | None = None, end: int | None = None) -> list[dict]:
    """Pages du cours (texte nettoyé, sans les étapes d'animation), entre start et end inclus."""
    path = COURS_DIR / Path(filename).name
    if not path.exists():
        raise ValueError("Ce cours n'existe plus.")
    pages = drop_animation_steps(extract_pages(path))
    pages = [p for p in pages if (start is None or p["page"] >= start) and (end is None or p["page"] <= end)]
    if not pages:
        raise ValueError("Aucun texte trouvé dans ces pages.")
    return pages


def blocks(pages: list[dict], max_chars: int = BLOCK_CHARS) -> list[list[dict]]:
    """Regroupe les pages consécutives en blocs d'au plus max_chars caractères."""
    out, current, size = [], [], 0
    for page in pages:
        if current and size + len(page["text"]) > max_chars:
            out.append(current)
            current, size = [], 0
        current.append(page)
        size += len(page["text"])
    if current:
        out.append(current)
    return out


def block_text(block: list[dict]) -> str:
    return "\n\n".join(f"[Page {p['page']}]\n{p['text']}" for p in block)


def page_span(block: list[dict]) -> str:
    a, b = block[0]["page"], block[-1]["page"]
    return f"p. {a}" if a == b else f"p. {a}–{b}"


# ---------- appel du modèle et lecture du JSON ----------

def ask_json(system: str, user: str, model: str | None, max_tokens: int = 3000):
    """Demande une réponse en JSON et la lit, même entourée de texte ou de ```json."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    for attempt in range(2):
        text = gen.call_llm(messages, model=model, max_tokens=max_tokens)
        match = re.search(r"\{.*\}|\[.*\]", text, re.S)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        messages = messages + [{"role": "assistant", "content": text},
                               {"role": "user", "content": "Ta réponse n'est pas un JSON valide. Renvoie uniquement le JSON demandé."}]
    raise ValueError("Le modèle n'a pas renvoyé un résultat lisible. Réessaie.")


def clamp_page(value, block: list[dict]) -> int:
    pages = [p["page"] for p in block]
    try:
        n = int(value)
    except (TypeError, ValueError):
        return pages[0]
    return n if n in pages else min(pages, key=lambda p: abs(p - n))


# ---------- fiches de révision ----------

SHEET_SYSTEM = """Tu rédiges des fiches de révision claires pour des élèves et des étudiants.
Règles :
- Utilise UNIQUEMENT le texte du cours fourni. N'ajoute aucune connaissance extérieure.
- Rédige en français (garde les termes techniques du cours, même en anglais).
- Après chaque élément, indique la page d'où il vient sous la forme (p. 12).
- Format Markdown, sans phrase d'introduction ni de conclusion :
### <titre court de la partie>
- **Notion** : explication en une ou deux phrases (p. N)
- **Formule** : la formule et ce que signifie chaque lettre (p. N)
- **À retenir** : le point essentiel ou le piège classique (p. N)
- N'écris une ligne « Formule » que si ces pages contiennent vraiment une formule, et une ligne « À retenir » que s'il y a un point important.
- Ne répète pas deux fois la même idée.
- Garde seulement l'essentiel : 4 à 10 points par partie."""


def make_sheet(filename: str, start=None, end=None, model=None, on_part=None) -> str:
    """Fiche de révision en Markdown, construite bloc par bloc."""
    parts = []
    groups = blocks(course_pages(filename, start, end))
    for i, block in enumerate(groups, start=1):
        if on_part:
            on_part(i, len(groups), None)
        user = (f"Texte du cours ({page_span(block)}) :\n\n{block_text(block)}\n\n"
                "Rédige la partie de fiche de révision correspondant à ces pages, en suivant exactement le format demandé.")
        text = gen.call_llm([{"role": "system", "content": SHEET_SYSTEM}, {"role": "user", "content": user}],
                            model=model, max_tokens=3000).strip()
        if text and not text.lstrip().startswith("#"):
            text = f"### {page_span(block).capitalize()}\n{text}"
        parts.append(text)
        if on_part:
            on_part(i, len(groups), "\n\n".join(parts))
    return "\n\n".join(parts)


# ---------- QCM ----------

QCM_SYSTEM = """Tu crées des QCM d'entraînement à partir d'un cours. Règles :
- Chaque question porte sur une information présente dans le texte du cours fourni, et uniquement celui-ci.
- 4 propositions par question, une seule bonne réponse ; les mauvaises réponses doivent être plausibles.
- Rédige en français (garde les termes techniques du cours).
- "explication" : pourquoi la bonne réponse est juste, en une ou deux phrases tirées du cours.
- "page" : le numéro de la page du cours où se trouve la réponse.
Réponds UNIQUEMENT avec ce JSON :
{"questions": [{"question": "...", "choix": ["...", "...", "...", "..."], "bonne": 0, "explication": "...", "page": 12}]}
("bonne" est l'indice de la bonne proposition, de 0 à 3)"""


def _pick_blocks(groups: list, count: int) -> list[tuple[list[dict], int]]:
    """Répartit les questions sur des blocs pris dans tout le cours."""
    chosen = groups if len(groups) <= count else sorted(random.sample(range(len(groups)), count))
    if len(groups) > count:
        chosen = [groups[i] for i in chosen]
    plan = [[b, 0] for b in chosen]
    for i in range(count):
        plan[i % len(plan)][1] += 1
    return [(b, n) for b, n in plan if n]


def make_qcm(filename: str, count=10, difficulty="moyen", start=None, end=None, model=None, on_progress=None) -> list[dict]:
    groups = blocks(course_pages(filename, start, end))
    plan = _pick_blocks(groups, count)
    questions = []
    for i, (block, n) in enumerate(plan, start=1):
        if on_progress:
            on_progress(i - 1, len(plan))
        user = (f"Texte du cours ({page_span(block)}) :\n\n{block_text(block)}\n\n"
                f"Crée exactement {n} question(s) de QCM, de niveau {difficulty} : {DIFFICULTIES[difficulty]}.")
        data = ask_json(QCM_SYSTEM, user, model)
        items = data.get("questions", data) if isinstance(data, dict) else data
        for q in items[:n]:
            choices = [str(c).strip() for c in q.get("choix", [])][:4]
            try:
                good = int(q.get("bonne", 0))
            except (TypeError, ValueError):
                continue
            if len(choices) != 4 or not 0 <= good < 4 or not str(q.get("question", "")).strip():
                continue  # question mal formée : on l'écarte plutôt que d'afficher n'importe quoi
            order = list(range(4))
            random.shuffle(order)  # les modèles mettent souvent la bonne réponse en premier
            questions.append({
                "question": q["question"].strip(),
                "choices": [choices[j] for j in order],
                "answer": order.index(good),
                "explanation": str(q.get("explication", "")).strip(),
                "page": clamp_page(q.get("page"), block),
            })
    if on_progress:
        on_progress(len(plan), len(plan))
    if not questions:
        raise ValueError("Je n'ai pas réussi à créer de questions à partir de ces pages. Essaie d'autres pages.")
    return questions


# ---------- devoir (questions ouvertes) ----------

HOMEWORK_SYSTEM = """Tu es un enseignant. Tu rédiges un devoir à partir d'un cours. Règles :
- Questions ouvertes (pas de QCM), auxquelles on peut répondre avec le texte du cours fourni, et uniquement celui-ci.
- Rédige en français (garde les termes techniques du cours).
- "points" : barème de la question (de 2 à 6 points).
- "corrige" : la réponse attendue, complète, tirée du cours.
- "criteres" : 2 à 4 éléments précis que la copie doit contenir pour avoir tous les points.
- "page" : le numéro de la page du cours où se trouve la réponse.
Réponds UNIQUEMENT avec ce JSON :
{"questions": [{"question": "...", "points": 4, "corrige": "...", "criteres": ["...", "..."], "page": 12}]}"""


def make_homework(filename: str, count=4, difficulty="moyen", start=None, end=None, model=None, on_progress=None) -> list[dict]:
    groups = blocks(course_pages(filename, start, end))
    plan = _pick_blocks(groups, count)
    questions = []
    for i, (block, n) in enumerate(plan, start=1):
        if on_progress:
            on_progress(i - 1, len(plan))
        user = (f"Texte du cours ({page_span(block)}) :\n\n{block_text(block)}\n\n"
                f"Crée exactement {n} question(s) de devoir, de niveau {difficulty} : {DIFFICULTIES[difficulty]}.")
        data = ask_json(HOMEWORK_SYSTEM, user, model)
        items = data.get("questions", data) if isinstance(data, dict) else data
        for q in items[:n]:
            if not str(q.get("question", "")).strip():
                continue
            try:
                points = max(1, min(int(q.get("points", 4)), 8))
            except (TypeError, ValueError):
                points = 4
            questions.append({
                "question": q["question"].strip(),
                "points": points,
                "expected": str(q.get("corrige", "")).strip(),
                "criteria": [str(c).strip() for c in q.get("criteres", []) if str(c).strip()][:4],
                "page": clamp_page(q.get("page"), block),
            })
    if on_progress:
        on_progress(len(plan), len(plan))
    if not questions:
        raise ValueError("Je n'ai pas réussi à créer de devoir à partir de ces pages. Essaie d'autres pages.")
    return questions


GRADE_SYSTEM = """Tu es un enseignant. Tu corriges la réponse d'un élève, critère par critère.
Pour chaque critère de la liste, dis s'il est rempli par la réponse de l'élève :
- "oui" : l'idée est présente et juste, même dite avec d'autres mots ;
- "partiel" : l'idée est présente mais incomplète ou imprécise ;
- "non" : l'idée est absente ou fausse.
Juge uniquement les critères donnés, dans le même ordre, sans en ajouter.
"commentaire" : 1 à 3 phrases en tutoyant : ce qui est juste, puis ce qui manque ou est faux.
Réponds UNIQUEMENT avec ce JSON :
{"criteres": ["oui", "partiel", "non"], "commentaire": "..."}"""

CRITERION_VALUE = {"oui": 1.0, "partiel": 0.5}


def grade_homework(filename: str, questions: list[dict], answers: list[str], model=None, on_progress=None) -> dict:
    """Corrige une copie. Le modèle juge chaque critère (oui / partiel / non) et le programme
    calcule la note : un petit modèle note mal directement (il a donné 2,5/4 au corrigé lui-même),
    mais vérifie bien la présence d'une idée."""
    results = []
    for i, (q, answer) in enumerate(zip(questions, answers)):
        if on_progress:
            on_progress(i, len(questions))
        answer = (answer or "").strip()
        criteria = q["criteria"] or [q["expected"]]
        if not answer:
            results.append({"score": 0, "max": q["points"], "feedback": "Pas de réponse.", "missing": criteria})
            continue
        listing = "\n".join(f"{n}. {c}" for n, c in enumerate(criteria, start=1))
        user = (f"Question : {q['question']}\n\n"
                f"Corrigé : {q['expected']}\n\n"
                f"Critères ({len(criteria)}) :\n{listing}\n\n"
                f"Réponse de l'élève :\n{answer[:3000]}")
        data = ask_json(GRADE_SYSTEM, user, model, max_tokens=800)
        verdicts = data.get("criteres", []) if isinstance(data, dict) else data
        verdicts = [str(v).strip().lower() for v in verdicts][:len(criteria)]
        verdicts += ["non"] * (len(criteria) - len(verdicts))
        values = [next((x for k, x in CRITERION_VALUE.items() if v.startswith(k)), 0.0) for v in verdicts]
        score = round(q["points"] * sum(values) / len(criteria) * 2) / 2
        results.append({
            "score": score,
            "max": q["points"],
            "feedback": str(data.get("commentaire", "") if isinstance(data, dict) else "").strip(),
            "missing": [c + (" (incomplet)" if x == 0.5 else "") for c, x in zip(criteria, values) if x < 1][:4],
        })
    if on_progress:
        on_progress(len(questions), len(questions))
    total, maximum = sum(r["score"] for r in results), sum(r["max"] for r in results)
    return {"items": results, "total": total, "max": maximum,
            "on20": round(total / maximum * 20 * 2) / 2 if maximum else 0}
