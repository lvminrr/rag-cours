"""Point d'entrée de l'application de bureau.

1. choisit le dossier des données (dans l'application installée : %APPDATA%\\AssistantRevision) ;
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

APP_NAME = "AssistantRevision"
FROZEN = getattr(sys, "frozen", False)  # vrai dans l'application empaquetée (.exe)

user_dir = Path(os.environ.get("APPDATA", Path.home())) / APP_NAME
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


def main():
    import uvicorn
    from appli.server import app

    port = free_port()
    url = f"http://127.0.0.1:{port}"
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    if not wait_until_up(url):
        sys.exit("Le serveur local n'a pas démarré.")

    edge = find_edge()
    if not edge:
        webbrowser.open(url)  # pas d'Edge : on ouvre le navigateur par défaut
        while True:
            time.sleep(3600)

    profile = user_dir / "fenetre"  # profil Edge dédié : la fenêtre a son propre processus
    window = subprocess.Popen([
        edge, f"--app={url}", f"--user-data-dir={profile}", "--window-size=1280,860",
        "--no-first-run", "--no-default-browser-check", "--disable-features=Translate",
    ])
    window.wait()  # l'application se ferme avec sa fenêtre
    server.should_exit = True


if __name__ == "__main__":
    main()
