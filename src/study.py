"""Outils de révision : fiches, QCM, devoirs et correction.

Tout part du texte des pages du cours (pas de la mémoire du modèle), et chaque
élément produit garde le numéro de la page d'où il vient, pour que l'élève vérifie.
Le cours est découpé en blocs de quelques pages : un petit modèle local tient ainsi
dans sa fenêtre de contexte, et la progression peut être affichée bloc par bloc.
"""
import json
import random
import re
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache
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

@lru_cache(maxsize=8)
def _all_pages(path: str, mtime: float) -> list[dict]:
    """Texte de toutes les pages, gardé en mémoire tant que le fichier ne change pas."""
    return drop_animation_steps(extract_pages(Path(path)))


def course_pages(filename: str, start: int | None = None, end: int | None = None) -> list[dict]:
    """Pages du cours (texte nettoyé, sans les étapes d'animation), entre start et end inclus."""
    path = COURS_DIR / Path(filename).name
    if not path.exists():
        raise ValueError("Ce cours n'existe plus.")
    pages = _all_pages(str(path), path.stat().st_mtime)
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


def count_blocks(filename: str, start=None, end=None) -> int:
    """Nombre d'appels au modèle pour ces pages (sert à estimer la durée avant de lancer)."""
    return len(blocks(course_pages(filename, start, end)))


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


EMPTY_ITEM = re.compile(
    r"^\s*[-*•]\s*(\*\*[^*]{1,40}\*\*\s*:?\s*)?"
    r"((pas de|pas d'|aucune?|il n'y a pas de?)\s*(formule|point|élément|information|notion|piège)s?\b"
    r"|non applicable|néant|rien à signaler|sans objet)", re.I)


def clean_sheet(text: str) -> str:
    """Retire les points vides que le modèle écrit parfois malgré la consigne (« Formule : pas de formule ici »)."""
    return "\n".join(line for line in text.splitlines() if not EMPTY_ITEM.match(line))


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
        text = clean_sheet(text)
        if text and not text.lstrip().startswith("#"):
            text = f"### {page_span(block).capitalize()}\n{text}"
        parts.append(text)
        if on_part:
            on_part(i, len(groups), "\n\n".join(parts))
    return "\n\n".join(parts)


# ---------- cartes mémoire ----------

CARDS_SYSTEM = """Tu crées des cartes mémoire (recto / verso) à partir d'une fiche de révision.
Règles :
- Une carte = une seule idée à retenir, avec UNE réponse précise qu'on peut vérifier.
- "recto" : une question courte qui vise un détail précis de la fiche (un mot-clé, une différence, une condition,
  une formule). Le recto ne contient jamais la réponse ni ses mots principaux.
- "verso" : la réponse complète mais courte (une phrase, ou la formule et le sens de ses lettres).
- Utilise UNIQUEMENT le contenu de la fiche fournie, sans rien ajouter.
- "page" : le numéro indiqué « (p. N) » à côté de l'élément d'où vient la carte.
- Ignore les éléments vides ou sans contenu (« pas de formule ici »).
- Rédige en français (garde les termes techniques du cours).
Exemples sur un autre cours (à ne pas recopier) :
- MAUVAIS : {"recto": "Qu'est-ce que la photosynthèse ?", "verso": "Un processus des plantes."} (vague, réponse incomplète)
- BON : {"recto": "Pendant la photosynthèse, quelle énergie la plante transforme-t-elle, et en quoi ?", "verso": "L'énergie lumineuse, en énergie chimique stockée dans le glucose.", "page": 4}
- MAUVAIS : {"recto": "Comment la cellule utilise-t-elle la mitochondrie ?", "verso": "Pour l'énergie."} (vague)
- BON : {"recto": "Dans quel organite a lieu la respiration cellulaire ?", "verso": "Dans la mitochondrie.", "page": 5}
Réponds UNIQUEMENT avec ce JSON :
{"cartes": [{"recto": "...", "verso": "...", "page": 12}]}"""

CARDS_CHARS = 4000  # une fiche entière tient le plus souvent en un ou deux appels
_STOP = set("le la les un une des de du d l à au aux en et ou est sont qui que quoi dans par pour sur avec ce cette ces se "
            "sa son ses il elle on ne pas plus quel quelle quels quelles comment pourquoi oui non".split())


def _content_words(text: str) -> set[str]:
    return {w for w in re.findall(r"\w+", text.lower()) if w not in _STOP and len(w) > 2}


def _useless_card(front: str, back: str) -> bool:
    """Carte qui ne fait rien retenir : la réponse est déjà dans la question, ou c'est un simple oui / non."""
    answer = _content_words(back)
    if _norm(back).split()[:1] in (["oui"], ["non"]) and len(back.split()) <= 5:
        return True
    return bool(answer) and len(answer & _content_words(front)) / len(answer) > 0.7


def make_cards(markdown: str, model=None, on_progress=None) -> list[dict]:
    """Cartes mémoire tirées d'une fiche : la fiche est déjà courte et fidèle au cours, d'où un appel rapide."""
    parts = [p.strip() for p in re.split(r"\n(?=#{2,4} )", markdown) if p.strip()]
    chunks, current = [], ""
    for part in parts:  # on regroupe les parties de la fiche en morceaux de taille raisonnable
        if current and len(current) + len(part) > CARDS_CHARS:
            chunks.append(current)
            current = ""
        current = f"{current}\n\n{part}".strip()
    if current:
        chunks.append(current)
    cards = []
    for i, chunk in enumerate(chunks):
        if on_progress:
            on_progress(i, len(chunks))
        bullets = len(re.findall(r"^\s*[-*•]\s", chunk, re.M))
        user = f"Fiche de révision :\n\n{chunk}\n\nCrée environ {max(3, min(bullets, 15))} cartes mémoire."
        data = ask_json(CARDS_SYSTEM, user, model, max_tokens=2500)
        items = data.get("cartes", data) if isinstance(data, dict) else data
        for c in items if isinstance(items, list) else []:
            if not isinstance(c, dict):
                continue
            front, back = str(c.get("recto", "")).strip(), str(c.get("verso", "")).strip()
            if not front or not back or _norm(front) == _norm(back) or _too_close(front, [{"question": x["front"]} for x in cards]):
                continue  # carte vide, recto = verso, ou carte déjà faite
            if _useless_card(front, back):
                continue  # réponse déjà dans la question, ou simple « oui » / « non »
            try:
                page = int(c.get("page"))
            except (TypeError, ValueError):
                page = None
            cards.append({"front": front, "back": back, "page": page if page and page > 0 else None})
    if on_progress:
        on_progress(len(chunks), len(chunks))
    if not cards:
        raise ValueError("Je n'ai pas réussi à créer de cartes à partir de cette fiche. Réessaie.")
    return cards


# ---------- QCM ----------

QCM_SYSTEM = """Tu crées des QCM d'entraînement à partir d'un cours, comme un bon professeur. Règles :
- Chaque question porte sur une information présente dans le texte du cours fourni, et uniquement celui-ci.
- Chaque question porte sur une notion DIFFÉRENTE : jamais deux questions sur la même idée.
- 4 propositions, une seule bonne. Les 3 mauvaises sont des erreurs qu'un élève pourrait vraiment faire :
  confondre avec une autre notion du même cours, inverser deux termes, appliquer une règle au mauvais cas.
  Jamais de proposition absurde ou hors sujet, jamais « aucune » ou « toutes les réponses ».
- Les 4 propositions ont la même forme et une longueur proche : la bonne ne doit pas se repérer à sa longueur.
- "explication" : explique POURQUOI la bonne réponse est juste avec l'argument du cours, puis pourquoi
  le piège le plus tentant est faux, seulement avec ce que dit le cours (si le cours n'en dit rien, n'en parle pas).
  Ne recopie pas la bonne proposition. N'écris jamais de généralité qui n'est pas dans le cours (« souvent », « en général »).
- Rédige en français (garde les termes techniques du cours).
- "page" : le numéro de la page du cours où se trouve la réponse.
Exemple de question bien faite (sur un autre cours) :
{"question": "Quel organite produit l'essentiel de l'énergie de la cellule ?",
 "choix": ["La mitochondrie", "Le ribosome", "L'appareil de Golgi", "Le noyau"], "bonne": 0,
 "explication": "Le cours situe la respiration cellulaire, qui fournit l'énergie, dans la mitochondrie. Le ribosome est un piège fréquent : il fabrique les protéines, pas l'énergie.",
 "page": 4}
Réponds UNIQUEMENT avec ce JSON :
{"questions": [{"question": "...", "choix": ["...", "...", "...", "..."], "bonne": 0, "explication": "...", "page": 12}]}
("bonne" est l'indice de la bonne proposition, de 0 à 3)"""


GENERALITY = re.compile(r"\b(souvent|en général|généralement|dans la pratique|habituellement|typiquement"
                        r"|il est courant|couramment|en réalité)\b", re.I)


def course_only(explanation: str) -> str:
    """Retire les phrases de généralités (« il en faut souvent beaucoup ») que le modèle ajoute de lui-même.

    On garde toujours la première phrase : c'est elle qui donne l'argument du cours.
    """
    sentences = re.split(r"(?<=[.!?])\s+", explanation.strip())
    kept = sentences[:1] + [x for x in sentences[1:] if not GENERALITY.search(x)]
    return " ".join(kept)


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^\w ]+", " ", text.lower()).split())


# « Toutes les réponses sont correctes », « aucune de ces propositions » : interdits par la consigne,
# mais le modèle local en écrit quand même, et la « bonne » réponse indiquée devient alors fausse.
CATCH_ALL = re.compile(r"\b(toutes? (les|ces) (réponses|propositions)|aucune (des |de ces )?(réponses|propositions)"
                       r"|tout(es)? (est|sont) (correct|juste|vrai)|all of the above|none of the above)", re.I)


def _too_close(question: str, others: list[dict]) -> bool:
    """Vrai si la question reprend presque mot pour mot une question déjà posée."""
    q = _norm(question)
    return any(SequenceMatcher(None, q, _norm(o["question"])).ratio() > 0.72 for o in others)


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
            on_progress(i - 1, len(plan), questions)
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
            if len({_norm(c) for c in choices}) < 4 or _too_close(q["question"], questions):
                continue  # propositions en double, ou question déjà posée
            if any(CATCH_ALL.search(c) for c in choices):
                continue  # « toutes les réponses » : la correction serait fausse ou ambiguë
            order = list(range(4))
            random.shuffle(order)  # les modèles mettent souvent la bonne réponse en premier
            questions.append({
                "question": q["question"].strip(),
                "choices": [choices[j] for j in order],
                "answer": order.index(good),
                "explanation": course_only(str(q.get("explication", ""))),
                "page": clamp_page(q.get("page"), block),
            })
        if on_progress:
            on_progress(i, len(plan), questions)   # l'élève peut commencer avec les premières questions
    if not questions:
        raise ValueError("Je n'ai pas réussi à créer de questions à partir de ces pages. Essaie d'autres pages.")
    return questions


# ---------- devoir (questions ouvertes) ----------

HOMEWORK_SYSTEM = """Tu es un enseignant. Tu rédiges un devoir à partir d'un cours. Règles :
- Questions ouvertes (pas de QCM), auxquelles on peut répondre avec le texte du cours fourni, et uniquement celui-ci.
- Rédige en français (garde les termes techniques du cours).
- "points" : barème de la question (de 2 à 6 points).
- "corrige" : la réponse attendue, complète, tirée du cours.
- "criteres" : 2 à 4 faits précis et vérifiables, tirés du corrigé, que la copie doit contenir pour avoir
  tous les points. Chaque critère est une affirmation complète (« La phase claire produit de l'ATP et du NADPH »),
  jamais un thème (« Description de la phase claire ») : un thème laisse passer une réponse vague.
- "page" : le numéro de la page du cours où se trouve la réponse.
Réponds UNIQUEMENT avec ce JSON :
{"questions": [{"question": "...", "points": 4, "corrige": "...", "criteres": ["...", "..."], "page": 12}]}"""


def make_homework(filename: str, count=4, difficulty="moyen", start=None, end=None, model=None, on_progress=None) -> list[dict]:
    groups = blocks(course_pages(filename, start, end))
    plan = _pick_blocks(groups, count)
    questions = []
    for i, (block, n) in enumerate(plan, start=1):
        if on_progress:
            on_progress(i - 1, len(plan), questions)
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
            on_progress(i, len(plan), questions)
    if not questions:
        raise ValueError("Je n'ai pas réussi à créer de devoir à partir de ces pages. Essaie d'autres pages.")
    return questions


CRITERION_SYSTEM = """Tu es un enseignant juste. Tu vérifies UN critère de correction dans la réponse d'un élève.
1. "extrait" : recopie mot pour mot le passage de la RÉPONSE DE L'ÉLÈVE qui exprime l'idée du critère, ou "" s'il n'y en a pas.
2. "verdict" :
   - "oui" : l'extrait exprime toute l'idée du critère, même avec d'autres mots ou des synonymes
     (« quantité de CO2 » vaut « concentration en CO₂ », « capte la lumière » vaut « utilise l'énergie lumineuse ») ;
   - "partiel" : l'extrait n'en exprime qu'une partie ;
   - "non" : extrait vide, ou idée fausse.
Ne juge que ce que l'élève a écrit : ne complète jamais sa réponse avec ce qu'il voulait sans doute dire.
Exemple : critère « La mitochondrie produit l'énergie de la cellule », réponse « c'est la mitochondrie qui fournit
l'énergie, comme une centrale » → {"extrait": "c'est la mitochondrie qui fournit l'énergie", "verdict": "oui"}
Réponds UNIQUEMENT avec ce JSON : {"extrait": "...", "verdict": "oui"}"""

CRITERION_VALUE = {"oui": 1.0, "partiel": 0.5}


def _words(text: str) -> list[str]:
    """Mots sans accents ni indices : « CO₂ » et « CO2 », « été » et « ete » se valent."""
    text = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text.lower()))
    return re.findall(r"\w+", "".join(ch for ch in text if not unicodedata.combining(ch)))


def _in_copy(extract: str, answer: str) -> float:
    """Part des mots de l'extrait que l'on retrouve dans la copie (1 = recopié, 0 = inventé)."""
    words = [w for w in _words(extract) if len(w) > 2 or w.isdigit()]
    if not words:
        return 0.0
    copy = set(_words(answer))
    return sum(w in copy for w in words) / len(words)


_FILLER = set("les des une est sont peut peuvent pour par avec dans sur qui que quoi elle elles ils leur leurs aux "
              "cette ces son ses plus moins entre comme mais donc car tout tous toute toutes devenir etre avoir fait "
              "faire bien tres aussi "
              # mots de consigne : « Description de… », « Conclusion sur… » ne disent rien du contenu attendu
              "description decrire conclusion relation explication expliquer mention mentionner definition definir "
              "role exemple lien notion idee presence identification identifier comparaison comparer "
              "importance precision deux trois quatre".split())


def _stem(word: str) -> str:
    return word[:4]   # « augmente » et « augmenter », « lumineuse » et « lumière » se valent


def _key_words(criterion: str, question: str) -> set[str]:
    """Mots propres au critère : ni dans la question, ni des mots outils (« CO2 », « plateau », « température »…)."""
    asked = {_stem(w) for w in _words(question)}
    return {_stem(w) for w in _words(criterion)
            if (len(w) > 3 or w.isalnum() and any(ch.isdigit() for ch in w)) and w not in _FILLER
            and _stem(w) not in asked}


def _mentions(criterion: str, question: str, answer: str) -> bool:
    """Faux si la copie ne contient aucun des mots propres au critère : il ne peut alors pas être rempli en entier.
    Le modèle validait sinon un critère en citant une phrase juste de la copie, mais qui parlait d'autre chose
    (« la lumière et la température » pour « la concentration en CO₂ »)."""
    keys = _key_words(criterion, question)
    return not keys or bool(keys & {_stem(w) for w in _words(answer)})


def _criterion_value(judged, answer: str) -> float:
    """Points d'un critère (1, 0,5 ou 0). Le modèle doit citer la copie : un « oui » sans passage de la copie
    pour le prouver ne compte pas. C'est ce qui empêchait la note pleine pour une réponse vague."""
    if isinstance(judged, dict):
        verdict = str(judged.get("verdict", "")).strip().lower()
        extract = str(judged.get("extrait", "")).strip()
    else:  # ancien format : le verdict seul
        verdict, extract = str(judged).strip().lower(), None
    value = next((x for k, x in CRITERION_VALUE.items() if verdict.startswith(k)), 0.0)
    if extract is None:
        return value
    found = _in_copy(extract, answer)
    if found < 0.3:
        return 0.0                 # rien dans la copie (ou passage inventé) : critère non rempli
    if found < 0.6:
        return min(value, 0.5)     # passage reformulé ou inventé en partie : au mieux partiel
    return value


def _point(text: str) -> str:
    """Critère mis en minuscule pour s'insérer dans une phrase (« L'ATP… » → « l'ATP… », mais « ATP » reste « ATP »)."""
    text = text.strip().rstrip(".")
    second = text[1:2]
    return text[:1].lower() + text[1:] if not second or second.islower() or second in "'’ " else text


def _comment(criteria: list[str], values: list[float]) -> str:
    """Remarque de marge écrite à partir des verdicts eux-mêmes : elle ne peut pas les contredire
    (rédigée par le modèle, elle reprochait des oublis à une copie complète, ou félicitait pour un point absent)."""
    good = [_point(c) for c, x in zip(criteria, values) if x == 1.0]
    half = [_point(c) for c, x in zip(criteria, values) if x == 0.5]
    miss = [_point(c) for c, x in zip(criteria, values) if x == 0.0]
    if not half and not miss:
        return "Très bien : ta réponse contient tout ce qui était attendu."
    parts = []
    if good:
        parts.append("Bien vu : " + " ; ".join(good) + ".")
    if half:
        parts.append("À préciser : " + " ; ".join(half) + ".")
    if miss:
        parts.append("Il te manque : " + " ; ".join(miss) + ".")
    return " ".join(parts)


def grade_homework(filename: str, questions: list[dict], answers: list[str], model=None, on_progress=None) -> dict:
    """Corrige une copie. Le modèle juge les critères UN PAR UN (oui / partiel / non, avec le passage de la copie
    qui le prouve) et le programme calcule la note. Un petit modèle note mal directement (il a donné 2,5/4 au
    corrigé lui-même), et juge mal plusieurs critères à la fois (il en oubliait, ou déclarait absent ce que la
    copie disait). La remarque est construite à partir des verdicts : elle ne peut pas les contredire."""
    results = []
    steps = sum(len(q["criteria"] or [q["expected"]]) for q in questions) or 1
    done = 0
    for q, answer in zip(questions, answers):
        answer = (answer or "").strip()
        criteria = q["criteria"] or [q["expected"]]
        if not answer:
            results.append({"score": 0, "max": q["points"], "feedback": "Pas de réponse.", "missing": criteria})
            done += len(criteria)
            continue
        values = []
        for c in criteria:
            if on_progress:
                on_progress(done, steps)
            user = (f"Question : {q['question']}\n\nCorrigé (pour t'aider à comprendre le critère) : {q['expected']}\n\n"
                    f"Critère à vérifier : {c}\n\nRéponse de l'élève :\n{answer[:3000]}")
            try:
                value = _criterion_value(ask_json(CRITERION_SYSTEM, user, model, max_tokens=400), answer)
            except ValueError:
                value = 0.0
            if not _mentions(c, q["question"], answer):
                value = min(value, 0.5)   # aucun mot propre au critère dans la copie : au mieux partiel
            values.append(value)
            done += 1
        score = round(q["points"] * sum(values) / len(criteria) * 2) / 2
        comment = _comment(criteria, values)
        results.append({
            "score": score,
            "max": q["points"],
            "feedback": comment,
            "missing": [c + (" (incomplet)" if x == 0.5 else "") for c, x in zip(criteria, values) if x < 1][:4],
        })
    if on_progress:
        on_progress(steps, steps)
    total, maximum = sum(r["score"] for r in results), sum(r["max"] for r in results)
    return {"items": results, "total": total, "max": maximum,
            "on20": round(total / maximum * 20 * 2) / 2 if maximum else 0}
