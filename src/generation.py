import re

import ollama

from src.retrieval import search

MODEL = "qwen2.5:3b"
NO_ANSWER = "Je ne trouve pas cette information dans les cours."

SYSTEM_PROMPT = f"""Tu es un assistant de révision. Tu réponds à la question \
en t'appuyant uniquement sur les extraits de cours numérotés fournis.

Règles :
1. Lis tous les extraits. Certains peuvent ne pas être pertinents : ignore-les.
2. Si au moins un extrait contient l'information, réponds en 2 à 5 phrases, \
dans la langue de la question, avec les mots du cours.
3. Après chaque affirmation, cite l'extrait qui la soutient : [1], [2]. \
Tu dois citer au moins un extrait.
4. Refuse seulement si AUCUN extrait ne traite du sujet de la question. \
Dans ce cas, réponds exactement : "{NO_ANSWER}"
5. N'ajoute rien qui ne soit pas dans les extraits.

Exemple de réponse correcte :
"L'hypothèse nulle H0 est la valeur du paramètre si rien de spécial ne s'est \
produit [2]. Elle contient toujours une égalité [1]. On la suppose vraie au \
départ, puis on regarde si les données sont trop surprenantes pour l'accepter [2]."
"""


def build_context(hits: list[dict]) -> str:
    """Formate les chunks retrouvés, numérotés à partir de 1."""
    blocks = []
    for i, hit in enumerate(hits, start=1):
        m = hit["metadata"]
        blocks.append(f"[{i}] (fichier : {m['source']}, p.{m['page']})\n{hit['text']}")
    return "\n\n---\n\n".join(blocks)


def build_user_message(question: str, hits: list[dict]) -> str:
    """Question en premier, extraits ensuite, rappel de la consigne à la fin :
    les petits modèles tiennent surtout compte de ce qui est tout à la fin."""
    return (
        f"Question : {question}\n\n"
        f"Extraits de cours :\n\n{build_context(hits)}\n\n"
        f"Rappel : réponds à la question « {question} » avec les extraits ci-dessus "
        f"et cite les numéros [1], [2]. "
        f"Ne refuse que si aucun extrait ne traite du sujet."
    )


def call_llm(messages: list[dict]) -> str:
    """Appelle le LLM. C'est la SEULE fonction à changer pour passer à une API."""
    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={"temperature": 0.1},
    )
    return response["message"]["content"]


def extract_cited(text: str, hits: list[dict]) -> list[dict]:
    """Retrouve les passages réellement cités dans la réponse ([1], [2]...)."""
    numbers = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text)})
    return [hits[n - 1] for n in numbers if 1 <= n <= len(hits)]


def answer(question: str, k: int = 4) -> dict:
    """Pipeline complet : recherche des passages puis génération de la réponse."""
    hits = search(question, k=k)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_message(question, hits)},
    ]
    text = call_llm(messages)
    return {
        "answer": text,
        "sources": hits,                       # tous les passages récupérés
        "cited": extract_cited(text, hits),    # ceux que le modèle a cités
    }