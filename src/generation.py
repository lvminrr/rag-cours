import os
import re

import ollama
from dotenv import load_dotenv

from src.retrieval import search

from src.paths import ENV_FILE

load_dotenv(ENV_FILE)  # lit ANTHROPIC_API_KEY (fichier .env du projet, ou réglages de l'utilisateur)

# Un nom qui commence par "claude" passe par l'API Anthropic, tout autre nom par Ollama.
MODEL = "qwen2.5:7b"  # 0 refus à tort sur le lot dev, contre 3 pour le 3B
CLAUDE_MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
# Effort de réflexion de Claude : "low" suffit pour des réponses courtes à partir
# d'extraits fournis et garde des réponses rapides ; "medium" ou "high" pour comparer.
CLAUDE_EFFORT = "low"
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


def build_messages(question: str, hits: list[dict]) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_message(question, hits)},
    ]


# ---------- choix du fournisseur ----------

def is_claude(model: str) -> bool:
    return model.startswith("claude")


def claude_available() -> bool:
    """Vrai si une clé API Anthropic est configurée (variable d'environnement ou .env)."""
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


_claude_client = None


def get_claude_client():
    global _claude_client
    if _claude_client is None:
        import anthropic  # importé seulement si on utilise Claude
        _claude_client = anthropic.Anthropic()
    return _claude_client


def _claude_stream(messages: list[dict], model: str):
    """Ouvre un flux de réponse Claude. Le prompt système passe dans `system`,
    pas dans la liste des messages. Pas de `temperature` : les modèles Claude
    récents la refusent. En cas de refus de sécurité, l'API relance la même
    requête sur un modèle de secours (`fallbacks`)."""
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    return get_claude_client().beta.messages.stream(
        model=model,
        max_tokens=4000,
        system=system,
        messages=[m for m in messages if m["role"] != "system"],
        output_config={"effort": CLAUDE_EFFORT},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )


# ---------- appel du LLM ----------

def call_llm(messages: list[dict], model: str | None = None) -> str:
    """Appelle le LLM (Ollama en local ou Claude par API) et renvoie la réponse complète."""
    return "".join(stream_llm(messages, model))


def stream_llm(messages: list[dict], model: str | None = None):
    """Renvoie la réponse morceau par morceau, quel que soit le fournisseur."""
    model = model or MODEL
    if is_claude(model):
        with _claude_stream(messages, model) as stream:
            yield from stream.text_stream
            final = stream.get_final_message()
        if final.stop_reason == "refusal":
            yield NO_ANSWER
        return
    for part in ollama.chat(
        model=model, messages=messages, stream=True, options={"temperature": 0.1}
    ):
        yield part["message"]["content"]


def extract_cited(text: str, hits: list[dict]) -> list[dict]:
    """Retrouve les passages réellement cités dans la réponse ([1], [2]...)."""
    numbers = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text)})
    return [hits[n - 1] for n in numbers if 1 <= n <= len(hits)]


def answer(question: str, k: int = 4, model: str | None = None) -> dict:
    """Pipeline complet : recherche des passages puis génération de la réponse."""
    hits = search(question, k=k)
    text = call_llm(build_messages(question, hits), model=model)
    return {
        "answer": text,
        "sources": hits,                       # tous les passages récupérés
        "cited": extract_cited(text, hits),    # ceux que le modèle a cités
    }