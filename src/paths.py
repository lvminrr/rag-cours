"""Emplacements des données (cours, index, clé API).

- En développement : dans le dossier du projet (data/cours, chroma_db, .env), comme avant.
- Dans l'application installée : le lanceur définit RAG_DATA_DIR (dossier de l'utilisateur,
  par exemple %APPDATA%\\AssistantRevision), pour que les cours de chacun restent chez lui
  et survivent aux mises à jour de l'application.
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

_custom = os.environ.get("RAG_DATA_DIR")
if _custom:
    DATA_DIR = Path(_custom)
    COURS_DIR = DATA_DIR / "cours"
    TRASH_DIR = DATA_DIR / "corbeille"
    DB_DIR = DATA_DIR / "index"
    ENV_FILE = DATA_DIR / "reglages.env"
else:
    DATA_DIR = PROJECT_ROOT / "data"
    COURS_DIR = DATA_DIR / "cours"
    TRASH_DIR = DATA_DIR / "corbeille"
    DB_DIR = PROJECT_ROOT / "chroma_db"
    ENV_FILE = PROJECT_ROOT / ".env"
