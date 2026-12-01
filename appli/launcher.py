"""Point d'entrée de l'application de bureau.

1. choisit le dossier des données (dans l'application installée : %APPDATA%\\GetMyDegree) ;
2. démarre le serveur local sur un port libre de 127.0.0.1 ;
3. ouvre l'interface dans une fenêtre d'application Microsoft Edge (sans barre d'adresse) ;
4. arrête tout quand la fenêtre est fermée.

En développement : python -m appli.launcher
"""
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

APP_NAME = "GetMyDegree"
OLD_APP_NAME = "AssistantRevision"  # nom des premières versions : on reprend leurs données
FROZEN = getattr(sys, "frozen", False)  # vrai dans l'application empaquetée (.exe)

appdata = Path(os.environ.get("APPDATA", Path.home()))
user_dir = appdata / APP_NAME
old_dir = appdata / OLD_APP_NAME
if old_dir.exists() and not user_dir.exists():
    try:
        old_dir.rename(user_dir)  # cours, index, fiches, cartes et résultats suivent le nouveau nom
    except OSError:
        user_dir = old_dir        # dossier occupé (ancienne fenêtre ouverte) : on garde l'ancien cette fois

if FROZEN:
    os.environ.setdefault("RAG_DATA_DIR", str(user_dir))  # doit précéder l'import du moteur
user_dir.mkdir(parents=True, exist_ok=True)

# Sans console (application fenêtrée), stdout/stderr n'existent pas : on écrit dans un journal.
if sys.stdout is None or sys.stderr is None:
    log = open(user_dir / "journal.txt", "a", encoding="utf-8", buffering=1)
    sys.stdout = sys.stdout or log
    sys.stderr = sys.stderr or log


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def find_edge() -> str | None:
    for base in (os.environ.get("PROGRAMFILES(X86)"), os.environ.get("PROGRAMFILES"), os.environ.get("LOCALAPPDATA")):
        if base:
            path = Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if path.exists():
                return str(path)
    return None


def wait_until_up(url: str, timeout: float = 120) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            urllib.request.urlopen(url + "/api/jobs/x", timeout=2)
        except urllib.error.HTTPError:
            return True  # le serveur répond (404 attendu)
        except Exception:
            time.sleep(0.3)
    return False


WINDOW_SILENCE = 150  # secondes sans signe de vie : une fenêtre réduite n'envoie parfois qu'un signe par minute


def instance_file() -> Path:
    """Adresse de l'application déjà ouverte (une seule à la fois par dossier de données)."""
    return Path(os.environ.get("RAG_DATA_DIR") or user_dir) / "instance.txt"


def running_instance() -> str | None:
    try:
        url = instance_file().read_text(encoding="utf-8").strip()
        urllib.request.urlopen(url + "/api/ping", timeout=2)
        return url
    except Exception:
        return None


def open_window(url: str) -> subprocess.Popen | None:
    edge = find_edge()
    if not edge:
        webbrowser.open(url)  # pas d'Edge : on ouvre le navigateur par défaut
        return None
    profile = user_dir / "fenetre"  # profil Edge dédié, pour une fenêtre d'application sans barre d'adresse
    return subprocess.Popen([
        edge, f"--app={url}", f"--user-data-dir={profile}", "--window-size=1280,860",
        "--no-first-run", "--no-default-browser-check", "--disable-features=Translate",
    ])


def main():
    # Déjà ouverte (double-clic de trop, ou fenêtre restée ouverte) : on rouvre simplement sa fenêtre,
    # plutôt que de lancer une seconde copie qui se disputerait l'index des cours.
    existing = running_instance()
    if existing:
        open_window(existing)
        return

    import uvicorn
    from appli import server as srv

    port = free_port()
    url = f"http://127.0.0.1:{port}"
    server = uvicorn.Server(uvicorn.Config(srv.app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    # L'outil qui lit les cours met une demi-minute à se charger : on commence tout de suite,
    # pendant que la fenêtre s'ouvre, au lieu d'attendre que l'interface le demande.
    srv.start_job("prepare", srv.prepare_reader)
    if not wait_until_up(url):
        sys.exit("Le serveur local n'a pas démarré.")
    instance_file().parent.mkdir(parents=True, exist_ok=True)
    instance_file().write_text(url, encoding="utf-8")

    srv.touch()
    window = open_window(url)
    if window:
        window.wait()
    # Edge peut rendre la main tout de suite (il ouvre la fenêtre dans un Edge déjà lancé) : on ne se fie
    # donc pas au processus, mais aux signes de vie que la fenêtre envoie toutes les 5 secondes.
    while srv.seconds_since_ping() < WINDOW_SILENCE and not srv.window_closed(8):
        time.sleep(2)
    try:
        if instance_file().read_text(encoding="utf-8").strip() == url:
            instance_file().unlink()
    except OSError:
        pass
    server.should_exit = True


if __name__ == "__main__":
    main()
