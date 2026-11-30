"""Construit l'application Windows à distribuer (dossier + archive .zip).

    .venv\\Scripts\\python.exe packaging\\build.py

Résultat : dist\\Assistant de revision\\ (à zipper et partager) et dist\\Assistant-de-revision-windows.zip
Les données de chaque utilisateur (cours, index, clé) vont dans %APPDATA%\\AssistantRevision,
pas dans le dossier de l'application.
"""
import shutil
import sys
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent
NAME = "Assistant de revision"

args = [
    str(ROOT / "appli" / "launcher.py"),
    "--name", NAME,
    "--windowed",                     # pas de fenêtre de console noire
    "--noconfirm",
    "--icon", str(ROOT / "packaging" / "icone.ico"),
    "--paths", str(ROOT),
    "--add-data", f"{ROOT / 'appli' / 'static'};appli/static",
    "--hidden-import", "appli.server",
    # bibliothèques qui chargent des modules ou des fichiers dynamiquement
    "--collect-all", "chromadb",
    "--collect-all", "sentence_transformers",
    "--collect-all", "tokenizers",
    "--collect-data", "transformers",
    "--collect-submodules", "transformers.models.xlm_roberta",
    "--collect-all", "uvicorn",
    "--collect-all", "pymupdf",
    # transformers vérifie la version de ces paquets au démarrage
    *[a for pkg in ["transformers", "tokenizers", "huggingface-hub", "safetensors", "tqdm", "regex",
                    "requests", "packaging", "filelock", "numpy", "pyyaml", "torch",
                    "sentence-transformers", "chromadb", "anthropic", "ollama"]
      for a in ("--copy-metadata", pkg)],
    # inutile dans l'application : on allège
    *[a for mod in ["streamlit", "matplotlib", "tkinter", "IPython", "jupyter", "notebook",
                    "pytest", "torchvision", "torchaudio", "tensorboard",
                    # bibliothèques présentes dans l'environnement mais inutiles à l'application
                    "pandas", "pyarrow", "altair", "pydeck", "kubernetes",
                    "tensorflow", "jax", "flax", "keras", "datasets", "accelerate", "PIL.ImageQt"]
      for a in ("--exclude-module", mod)],
    "--distpath", str(ROOT / "dist"),
    "--workpath", str(ROOT / "build"),
    "--specpath", str(ROOT / "build"),
]

PyInstaller.__main__.run(args)

folder = ROOT / "dist" / NAME
(folder / "LISEZ-MOI.txt").write_text(
    "Assistant de révision\n"
    "=====================\n\n"
    "Avant de commencer : prévois environ 7 Go de téléchargement et d'espace disque.\n"
    "- 2,3 Go pour l'outil qui lit les cours (toujours nécessaire, téléchargé à la première ouverture) ;\n"
    "- 4,7 Go pour l'assistant privé (ou 1,9 Go pour sa version légère), seulement si tu utilises le mode privé.\n"
    "Avec le mode en ligne, seuls les 2,3 Go sont nécessaires.\n\n"
    f"1. Double-clique sur « {NAME}.exe ».\n"
    "2. À la première ouverture, l'application télécharge l'outil qui lit les cours\n"
    "   (environ 2,3 Go, une seule fois) : garde-la ouverte et connectée à Internet.\n"
    "3. Ajoute tes cours en PDF : pose tes questions, crée des fiches de révision\n"
    "   et entraîne-toi avec des QCM ou des devoirs corrigés et notés sur 20.\n\n"
    "Pour répondre, choisis :\n"
    "- le mode privé (gratuit, tout reste sur ton ordinateur) : l'application t'explique\n"
    "  comment installer le logiciel gratuit Ollama ;\n"
    "- ou le mode en ligne (rapide, payant) avec ta propre clé Anthropic.\n\n"
    "Tes cours et réglages sont rangés dans %APPDATA%\\AssistantRevision.\n"
    "Si Windows affiche « Windows a protégé votre ordinateur », clique sur\n"
    "« Informations complémentaires » puis « Exécuter quand même » (l'application n'est pas signée).\n",
    encoding="utf-8",
)
archive = shutil.make_archive(str(ROOT / "dist" / "Assistant-de-revision-windows"), "zip", folder.parent, NAME)
print("Application :", folder)
print("Archive à partager :", archive)
