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
# Fenêtre de contexte d'Ollama : la valeur par défaut (environ 2 000 mots) est trop courte
# pour rédiger une fiche ou un examen à partir de plusieurs pages de cours.
OLLAMA_OPTIONS = {"temperature": 0.1, "num_ctx": 8192}
OLLAMA_KEEP_ALIVE = "30m"   # garde le modèle chargé pendant une séance de révision (sinon rechargé toutes les 5 min)
OLLAMA_TIMEOUT = 300        # secondes sans rien recevoir avant d'abandonner (Ollama figé)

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


# ---------- conversation normale (salutations, questions sur l'assistant) ----------

SMALL_TALK = re.compile(
    r"^\W*(salut|bonjour|bonsoir|coucou|hello|hey|hi|yo|re|cc|slt|bjr|"
    r"merci( beaucoup| bien)?|thanks|thank you|super|parfait|top|cool|ok(ay)?|d'accord|"
    r"au revoir|bonne (nuit|journée|soirée)|à plus|a plus|bye|"
    r"(comment )?(ça|ca) va|tu vas bien|how are you|"
    r"(qui|que|quoi) (es|êtes)[- ](tu|vous)|tu es qui|t'es qui|c'est quoi (ton nom|cette app(li(cation)?)?)|"
    r"(qu'est-ce que|que) (tu peux|peux-tu|sais-tu) faire|tu sers à quoi|à quoi (tu sers|sers-tu)|"
    r"comment (ça marche|tu fonctionnes|t'utiliser|utiliser l'app(li(cation)?)?)|aide|help|who are you|what can you do"
    r")(\s+(toi|à toi|a toi|l'assistant|assistant|beaucoup))?\W*$",
    re.IGNORECASE,
)

CHAT_PROMPT = """Tu es GetMyDegree, une application qui aide les élèves et les étudiants à réviser à partir de leurs propres cours (PDF).
Ce que tu sais faire :
- répondre aux questions sur les cours ajoutés, en citant la page d'où vient chaque information ;
- créer des fiches de révision (onglet « Fiches ») ;
- créer des entraînements : QCM corrigés ou devoirs notés sur 20 (onglet « Entraînement »).
Tu ne réponds jamais aux questions de cours avec tes propres connaissances : uniquement avec les cours ajoutés.
Le message de l'élève est une salutation, un remerciement ou une question sur toi.
Réponds naturellement, chaleureusement et brièvement (1 à 3 phrases), dans la langue du message, en tutoyant. Si c'est utile, propose une chose concrète à faire."""


def is_small_talk(text: str) -> bool:
    """Vrai pour « salut », « merci », « qui es-tu ? »… : pas besoin de chercher dans les cours."""
    return bool(SMALL_TALK.match(text.strip()))


def chat_messages(text: str) -> list[dict]:
    return [{"role": "system", "content": CHAT_PROMPT}, {"role": "user", "content": text}]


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


def _claude_stream(messages: list[dict], model: str, max_tokens: int = 4000):
    """Ouvre un flux de réponse Claude. Le prompt système passe dans `system`,
    pas dans la liste des messages. Pas de `temperature` : les modèles Claude
    récents la refusent. En cas de refus de sécurité, l'API relance la même
    requête sur un modèle de secours (`fallbacks`)."""
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    return get_claude_client().beta.messages.stream(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[m for m in messages if m["role"] != "system"],
        output_config={"effort": CLAUDE_EFFORT},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )


# ---------- appel du LLM ----------

def call_llm(messages: list[dict], model: str | None = None, max_tokens: int = 4000) -> str:
    """Appelle le LLM (Ollama en local ou Claude par API) et renvoie la réponse complète."""
    return "".join(stream_llm(messages, model, max_tokens))


def stream_llm(messages: list[dict], model: str | None = None, max_tokens: int = 4000):
    """Renvoie la réponse morceau par morceau, quel que soit le fournisseur."""
    model = model or MODEL
    if is_claude(model):
        with _claude_stream(messages, model, max_tokens) as stream:
            yield from stream.text_stream
            final = stream.get_final_message()
        if final.stop_reason == "refusal":
            yield NO_ANSWER
        return
    for part in _ollama_client().chat(
        model=model, messages=messages, stream=True,
        options={**OLLAMA_OPTIONS, "num_predict": max_tokens},
        keep_alive=OLLAMA_KEEP_ALIVE,
    ):
        yield part["message"]["content"]


def warm_up(model: str):
    """Charge le modèle Ollama sans rien générer. Mêmes options que pour répondre : une fenêtre
    de contexte différente obligerait Ollama à le recharger à la première question."""
    try:
        _ollama_client().generate(model=model, prompt="", options=OLLAMA_OPTIONS, keep_alive=OLLAMA_KEEP_ALIVE)
    except Exception:
        pass  # Ollama arrêté ou occupé : la première question le chargera, comme avant


_ollama = None


def _ollama_client():
    """Client Ollama avec délai maximal : si Ollama se fige, on l'annonce au lieu d'attendre sans fin."""
    global _ollama
    if _ollama is None:
        _ollama = ollama.Client(timeout=OLLAMA_TIMEOUT)
    return _ollama


def extract_cited(text: str, hits: list[dict]) -> list[dict]:
    """Retrouve les passages réellement cités dans la réponse ([1], [2]...)."""
    # [1] mais aussi [1, 2] : le modèle regroupe parfois ses citations.
    groups = re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", text)
    numbers = sorted({int(n) for g in groups for n in re.split(r"\s*,\s*", g)})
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