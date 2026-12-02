"""Serveur local de l'application de bureau.

Il expose le moteur existant (src/) à l'interface web (appli/static) :
cours, questions avec réponse en direct, pages du cours en image,
mode privé (Ollama) et mode en ligne (Claude).
Il n'écoute que sur 127.0.0.1 : rien n'est accessible depuis le réseau.
"""
import json
import os
import re
import shutil
import subprocess
import threading
import time
import uuid
from functools import lru_cache
from pathlib import Path

import ollama
import pymupdf
from dotenv import set_key
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import src.generation as gen
from src import corpus, retrieval, study
from src.paths import COURS_DIR, DATA_DIR, ENV_FILE
from src.retrieval import CFG, get_model, indexed_sources, search

STATIC_DIR = Path(__file__).resolve().parent / "static"
LIGHT_MODEL = "qwen2.5:3b"
MODEL_SIZES_GB = {"qwen2.5:7b": 4.7, "qwen2.5:3b": 1.9}
EMBEDDING_SIZE_BYTES = 2.3e9  # bge-m3, téléchargé une seule fois

app = FastAPI(title="GetMyDegree")


@app.middleware("http")
async def no_stale_interface(request, call_next):
    """Après une mise à jour de l'application, la fenêtre ne doit pas garder l'ancienne interface."""
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache"
    return response
index_lock = threading.Lock()   # une seule (ré)indexation à la fois, et pas pendant une recherche
jobs: dict[str, dict] = {}      # tâches longues : préparation, indexation, installation
_last_ping = time.time()        # dernier signe de vie de la fenêtre de l'application


def touch():
    global _last_ping
    _last_ping = time.time()


_last_bye = 0.0                 # moment où la fenêtre a annoncé sa fermeture


def seconds_since_ping() -> float:
    return time.time() - _last_ping


def window_closed(grace: float) -> bool:
    """Vrai si la fenêtre a annoncé sa fermeture il y a plus de `grace` secondes sans se manifester depuis
    (un simple rechargement de la page renvoie aussitôt un signe de vie)."""
    return _last_bye > _last_ping and time.time() - _last_bye > grace


@app.post("/api/bye")
def bye():
    global _last_bye
    _last_bye = time.time()
    return {"ok": True}


@app.get("/api/ping")
def ping():
    """La fenêtre signale toutes les 5 s qu'elle est ouverte ; sans signe de vie, l'application se ferme."""
    touch()
    return {"ok": True}


# ---------- tâches de fond ----------

def start_job(kind: str, target, *args, single: bool = True) -> str:
    """Lance une tâche longue dans un fil séparé ; l'interface suit sa progression.

    single : une seule tâche de ce type à la fois (préparation, indexation, installation).
    """
    for job_id, job in list(jobs.items()):
        if single and job["kind"] == kind and job["state"] == "running":
            job["again"] = True  # déjà en cours : elle sera refaite une fois à la fin
            return job_id
    job_id = uuid.uuid4().hex[:8]
    jobs[job_id] = {"kind": kind, "state": "running", "progress": None, "message": "", "result": None}

    def run():
        try:
            jobs[job_id]["result"] = target(jobs[job_id], *args)
            jobs[job_id]["state"] = "done"
        except Exception as err:  # l'interface affiche un message compréhensible
            jobs[job_id].update(state="error", message=str(err))

    threading.Thread(target=run, daemon=True).start()
    return job_id


# ---------- modèle de lecture des cours (embeddings) ----------

def hf_repo_dir() -> Path:
    from huggingface_hub.constants import HF_HUB_CACHE
    return Path(HF_HUB_CACHE) / ("models--" + CFG["name"].replace("/", "--"))


def reader_ready() -> bool:
    from huggingface_hub import try_to_load_from_cache
    for weights in ("pytorch_model.bin", "model.safetensors"):
        if isinstance(try_to_load_from_cache(CFG["name"], weights), str):
            return True
    return False


def prepare_reader(job):
    """Télécharge (première fois) puis charge le modèle qui lit les cours."""
    done = threading.Event()

    def watch():  # progression estimée d'après la taille du dossier de téléchargement
        while not done.is_set():
            folder = hf_repo_dir()
            size = sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) if folder.exists() else 0
            job["progress"] = min(size / EMBEDDING_SIZE_BYTES, 0.99)
            job["message"] = f"{size / 1e9:.1f} / {EMBEDDING_SIZE_BYTES / 1e9:.1f} Go"
            time.sleep(1)

    if not reader_ready():
        threading.Thread(target=watch, daemon=True).start()
    try:
        get_model()
    finally:
        done.set()
    job["progress"] = 1.0


# ---------- mode privé (Ollama) ----------

def ollama_paths() -> tuple[str | None, str | None]:
    """Chemins de la commande ollama et de l'application Ollama (Windows)."""
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama"
    cli = shutil.which("ollama") or (str(base / "ollama.exe") if (base / "ollama.exe").exists() else None)
    gui = base / "ollama app.exe"
    return cli, (str(gui) if gui.exists() else None)


def private_status() -> dict:
    try:
        names = [m.get("model") or m.get("name") for m in ollama.list()["models"]]
        models = [n for n in names if n and "embed" not in n]
        return {"state": "ready" if models else "no_model", "models": models}
    except Exception:
        cli, _ = ollama_paths()
        return {"state": "stopped" if cli else "not_installed", "models": []}


def pull_model(job, model: str):
    for part in ollama.pull(model, stream=True):
        total, done = part.get("total"), part.get("completed")
        if total and done:
            job["progress"] = done / total
            job["message"] = f"{done / 1e9:.1f} / {total / 1e9:.1f} Go"


# ---------- état général ----------

@app.get("/api/status")
def status():
    courses = [{"file": p.name, "name": corpus.pretty_name(p.name), "pages": corpus.page_count(p)}
               for p in corpus.list_courses()]
    indexed = indexed_sources()
    private = private_status()
    return {
        "reader_ready": reader_ready() and any(
            j["kind"] == "prepare" and j["state"] == "done" for j in jobs.values()),
        "courses": courses,
        "indexed": bool(indexed),
        "stale": bool(courses) and {c["file"] for c in courses} != indexed,
        "private": {**private, "default_model": gen.MODEL, "light_model": LIGHT_MODEL,
                    "sizes": MODEL_SIZES_GB},
        "online": {"has_key": gen.claude_available(), "models": gen.CLAUDE_MODELS},
        "jobs": {k: v for k, v in jobs.items() if v["state"] == "running"},
    }


@app.post("/api/prepare")
def prepare():
    # downloaded : déjà téléchargé, il ne reste qu'à le charger. L'interface s'affiche alors sans attendre ;
    # une question posée pendant le chargement attend simplement qu'il se termine.
    return {"job": start_job("prepare", prepare_reader), "downloaded": reader_ready()}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Tâche inconnue")
    return jobs[job_id]


# ---------- cours ----------

def run_reindex(job):
    job["message"] = "Lecture des cours…"
    while True:  # si les cours changent pendant la lecture, on relit une fois de plus
        job["again"] = False
        with index_lock:
            result = corpus.reindex()
        if not job.get("again"):
            break
    return {"empty": [corpus.pretty_name(e) for e in result["empty"]], "chunks": result["n_chunks"]}


@app.post("/api/courses")
async def add_courses(files: list[UploadFile] = File(...), replace: bool = Form(False)):
    if replace:
        for path in corpus.list_courses():
            corpus.delete_course(path.name)
    rejected = []
    for f in files:
        try:
            corpus.save_course(f.filename or "cours.pdf", await f.read())
        except ValueError as err:
            rejected.append(str(err))
    return {"job": start_job("index", run_reindex), "rejected": rejected}


@app.delete("/api/courses/{filename}")
def remove_course(filename: str):
    corpus.delete_course(filename)
    return {"job": start_job("index", run_reindex)}


@app.post("/api/courses/{filename}/restore")
def restore(filename: str):
    if not corpus.restore_course(filename):
        raise HTTPException(404, "Ce cours n'est plus dans la corbeille.")
    return {"job": start_job("index", run_reindex)}


@app.post("/api/reindex")
def reindex():
    return {"job": start_job("index", run_reindex)}


@app.get("/api/examples")
def examples():
    return {"topics": corpus.course_topics(3)}


@lru_cache(maxsize=512)
def _page_png(source: str, page: int, mtime: float, dpi: int) -> bytes:
    with pymupdf.open(COURS_DIR / source) as doc:
        return doc[page - 1].get_pixmap(dpi=dpi).tobytes("png")


@app.get("/api/page")
def page_image(source: str, page: int, size: str = "large"):
    """Image d'une page de cours : « large » pour la lecture, « thumb » pour les miniatures."""
    path = COURS_DIR / Path(source).name
    if not path.exists():
        raise HTTPException(404, "Cours introuvable")
    dpi = 36 if size == "thumb" else 120
    try:
        png = _page_png(path.name, page, path.stat().st_mtime, dpi)
    except Exception:
        raise HTTPException(404, "Page introuvable")
    return Response(png, media_type="image/png", headers={"Cache-Control": "max-age=3600"})


# ---------- modes de réponse ----------

class KeyIn(BaseModel):
    key: str
    remember: bool = True


@app.post("/api/online/key")
def save_key(body: KeyIn):
    key = body.key.strip()
    if not key.startswith("sk-ant-"):
        raise HTTPException(400, "Cette clé ne semble pas correcte : elle doit commencer par « sk-ant- ».")
    os.environ["ANTHROPIC_API_KEY"] = key
    gen._claude_client = None
    if body.remember:
        ENV_FILE.parent.mkdir(parents=True, exist_ok=True)
        ENV_FILE.touch(exist_ok=True)
        set_key(str(ENV_FILE), "ANTHROPIC_API_KEY", key)
    return {"ok": True}


@app.delete("/api/online/key")
def forget_key():
    os.environ.pop("ANTHROPIC_API_KEY", None)
    gen._claude_client = None
    if ENV_FILE.exists():
        from dotenv import unset_key
        unset_key(str(ENV_FILE), "ANTHROPIC_API_KEY")
    return {"ok": True}


@app.post("/api/private/start")
def start_private():
    _, gui = ollama_paths()
    cli, _ = ollama_paths()
    if gui:
        subprocess.Popen([gui], close_fds=True)
    elif cli:
        subprocess.Popen([cli, "serve"], close_fds=True,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    else:
        raise HTTPException(404, "Ollama n'est pas installé.")
    return {"ok": True}


class PullIn(BaseModel):
    model: str


@app.post("/api/private/install")
def install_private(body: PullIn):
    if body.model not in MODEL_SIZES_GB:
        raise HTTPException(400, "Version inconnue.")
    return {"job": start_job("install", pull_model, body.model)}


@app.post("/api/private/warmup")
def warmup_private(body: PullIn):
    """Charge l'assistant privé en mémoire dès l'ouverture, pour que la première question ne paie pas
    la dizaine de secondes de chargement."""
    if not gen.is_claude(body.model):
        threading.Thread(target=gen.warm_up, args=(body.model,), daemon=True).start()
    return {"ok": True}


# ---------- questions ----------

class AskIn(BaseModel):
    question: str
    mode: str = "private"
    model: str | None = None
    k: int = 4


def friendly_error(err: Exception, mode: str) -> str:
    name = type(err).__name__
    if mode == "private" and isinstance(err, ConnectionError):
        return "L'assistant privé ne répond pas. Vérifie qu'Ollama est bien démarré, puis réessaie."
    if mode == "private" and "Timeout" in name:
        return ("L'assistant privé ne répond plus. Ferme Ollama (icône près de l'horloge → Quit Ollama), "
                "rouvre-le depuis le menu Démarrer, puis réessaie.")
    if name == "AuthenticationError":
        return "Ta clé pour le mode en ligne est refusée. Vérifie-la dans les réglages."
    if name == "RateLimitError":
        return "Trop de questions d'un coup pour le mode en ligne. Attends une minute et réessaie."
    if "credit" in str(err).lower():
        return "Ton compte en ligne n'a plus de crédit. Recharge-le sur console.anthropic.com."
    if name in ("APIConnectionError", "ConnectError", "ConnectTimeout"):
        return "Impossible de joindre le service en ligne. Vérifie ta connexion à Internet."
    if "not found" in str(err).lower() and mode == "private":
        return "Cette version de l'assistant privé n'est pas installée. Installe-la dans les réglages."
    return "Quelque chose s'est mal passé pendant la réponse. Réessaie dans un instant."


def event(**data) -> str:
    return json.dumps(data, ensure_ascii=False) + "\n"


@app.post("/api/ask")
def ask(body: AskIn):
    model = body.model or (gen.CLAUDE_MODELS[0] if body.mode == "online" else gen.MODEL)
    k = max(2, min(body.k, 6))

    def chat():
        """Salutation, remerciement, « qui es-tu ? » : réponse normale, sans chercher dans les cours."""
        t0 = time.time()
        yield event(type="sources", sources=[])
        try:
            for piece in gen.stream_llm(gen.chat_messages(body.question), model=model, max_tokens=400):
                yield event(type="token", text=piece)
        except Exception as err:
            yield event(type="error", message=friendly_error(err, body.mode), detail=f"{type(err).__name__}: {err}")
            return
        yield event(type="done", cited=[], refused=False, smalltalk=True, seconds=round(time.time() - t0))

    def stream():
        t0 = time.time()
        loading = retrieval._model is None  # appli ouverte à l'instant : l'outil de lecture finit de charger
        yield event(type="status", text="Je finis d'ouvrir tes cours (seulement juste après le lancement)…" if loading
                    else "Je cherche les passages utiles dans tes cours…")
        with index_lock:
            hits = search(body.question, k=k)
        sources = [{"n": i, "source": h["metadata"]["source"], "name": corpus.pretty_name(h["metadata"]["source"]),
                    "page": h["metadata"]["page"], "text": h["text"][:600]}
                   for i, h in enumerate(hits, start=1)]
        yield event(type="sources", sources=sources)
        wait = " (en mode privé, cela peut prendre jusqu'à une minute)" if body.mode == "private" else ""
        yield event(type="status", text=f"Je rédige la réponse…{wait}")
        parts = []
        try:
            for piece in gen.stream_llm(gen.build_messages(body.question, hits), model=model):
                parts.append(piece)
                yield event(type="token", text=piece)
        except Exception as err:
            yield event(type="error", message=friendly_error(err, body.mode), detail=f"{type(err).__name__}: {err}")
            return
        text = "".join(parts)
        cited = [hits.index(h) + 1 for h in gen.extract_cited(text, hits)]
        refused = gen.NO_ANSWER.lower()[:30] in text.lower()
        yield event(type="done", cited=cited, refused=refused, seconds=round(time.time() - t0))

    chosen = chat() if gen.is_small_talk(body.question) else stream()
    return StreamingResponse(chosen, media_type="application/x-ndjson")


# ---------- révision : fiches, QCM, devoirs ----------

class StudyIn(BaseModel):
    file: str
    start: int | None = None
    end: int | None = None
    mode: str = "private"
    model: str | None = None
    kind: str = "qcm"           # qcm ou devoir
    count: int = 10
    difficulty: str = "moyen"


def pick_model(mode: str, model: str | None) -> str:
    return model or (gen.CLAUDE_MODELS[0] if mode == "online" else gen.MODEL)


def study_job(job, mode: str, work):
    """Enveloppe commune : message d'erreur compréhensible si le modèle ne répond pas."""
    try:
        return work()
    except ValueError:
        raise
    except Exception as err:
        raise RuntimeError(friendly_error(err, mode)) from err


def check_course(body: StudyIn):
    if not (COURS_DIR / Path(body.file).name).exists():
        raise HTTPException(404, "Ce cours n'existe plus.")
    if body.start and body.end and body.start > body.end:
        raise HTTPException(400, "La première page doit être avant la dernière.")


MEMORY_DIR = DATA_DIR / "memoire"
MEMORY_KEY = re.compile(r"^[A-Za-z]{1,40}$")


@app.get("/api/store")
def read_store():
    """Mémoire de l'interface (fiches, résultats, erreurs à revoir, réglages), rangée avec les cours.

    Elle ne peut pas rester dans le navigateur : le port change à chaque lancement,
    et le navigateur verrait à chaque fois un site différent (donc une mémoire vide).
    """
    out = {}
    if MEMORY_DIR.exists():
        for f in MEMORY_DIR.glob("*.json"):
            try:
                out[f.stem] = json.loads(f.read_text(encoding="utf-8"))["value"]
            except Exception:
                continue  # fichier abîmé : on l'ignore plutôt que de tout bloquer
    return out


class StoreIn(BaseModel):
    value: str | None


@app.put("/api/store/{key}")
def write_store(key: str, body: StoreIn):
    if not MEMORY_KEY.match(key):
        raise HTTPException(400, "Nom invalide.")
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    target = MEMORY_DIR / f"{key}.json"
    if body.value is None:
        target.unlink(missing_ok=True)
        return {"ok": True}
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps({"value": body.value}, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, target)  # écriture d'un bloc : jamais de fichier à moitié écrit
    return {"ok": True}


@app.get("/api/study/estimate")
def estimate(file: str, start: int | None = None, end: int | None = None):
    """Nombre d'appels au modèle pour ces pages : l'interface en déduit une durée avant de lancer."""
    try:
        return {"blocks": study.count_blocks(file, start, end)}
    except ValueError as err:
        raise HTTPException(404, str(err))


@app.post("/api/study/sheet")
def new_sheet(body: StudyIn):
    check_course(body)
    model = pick_model(body.mode, body.model)

    def run(job):
        def on_part(i, total, partial):
            job["progress"] = (i - 1 + (partial is not None)) / total
            job["message"] = f"Partie {i} sur {total}"
            if partial is not None:
                job["partial"] = partial
        sheet = study_job(job, body.mode, lambda: study.make_sheet(
            body.file, body.start, body.end, model=model, on_part=on_part))
        return {"markdown": sheet, "file": body.file, "name": corpus.pretty_name(body.file)}

    return {"job": start_job("sheet", run, single=False)}


@app.post("/api/study/exam")
def new_exam(body: StudyIn):
    check_course(body)
    if body.difficulty not in study.DIFFICULTIES:
        raise HTTPException(400, "Niveau inconnu.")
    model = pick_model(body.mode, body.model)
    homework = body.kind == "devoir"
    count = max(1, min(body.count, 6 if homework else 30))
    make = study.make_homework if homework else study.make_qcm

    def run(job):
        def on_progress(done, total, questions):
            job["progress"] = done / total
            job["message"] = f"Partie {min(done + 1, total)} sur {total}"
            job["questions"] = list(questions)   # l'interface les affiche sans attendre la fin
        questions = study_job(job, body.mode, lambda: make(
            body.file, count, body.difficulty, body.start, body.end, model=model, on_progress=on_progress))
        return {"kind": body.kind, "questions": questions, "file": body.file,
                "name": corpus.pretty_name(body.file)}

    return {"job": start_job("exam", run, single=False)}


class CardsIn(BaseModel):
    markdown: str
    mode: str = "private"
    model: str | None = None


@app.post("/api/study/cards")
def new_cards(body: CardsIn):
    if not body.markdown.strip():
        raise HTTPException(400, "Cette fiche est vide.")
    model = pick_model(body.mode, body.model)

    def run(job):
        def on_progress(done, total):
            job["progress"] = done / total
            job["message"] = f"Partie {min(done + 1, total)} sur {total}"
        return {"cards": study_job(job, body.mode, lambda: study.make_cards(
            body.markdown[:40000], model=model, on_progress=on_progress))}

    return {"job": start_job("cards", run, single=False)}


class GradeIn(BaseModel):
    file: str
    questions: list[dict]
    answers: list[str]
    mode: str = "private"
    model: str | None = None


@app.post("/api/study/grade")
def grade(body: GradeIn):
    if len(body.questions) != len(body.answers):
        raise HTTPException(400, "Il manque des réponses.")
    model = pick_model(body.mode, body.model)

    def run(job):
        def on_progress(done, total):
            job["progress"] = done / total
            job["message"] = f"Point {min(done + 1, total)} sur {total} du barème"   # un appel par critère
        return study_job(job, body.mode, lambda: study.grade_homework(
            body.file, body.questions, body.answers, model=model, on_progress=on_progress))

    return {"job": start_job("grade", run, single=False)}


# ---------- interface ----------

@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-store"})


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
