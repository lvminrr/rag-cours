# RAG Cours : un assistant de révision avec citations, évalué par des mesures

Assistant de questions-réponses sur des supports de cours (PDF de slides). Il répond en français ou en anglais, **cite la slide source** (fichier et page) et **refuse de répondre** quand l'information n'est pas dans les cours.

Le projet est surtout un exercice de méthode : chaque choix technique (découpage, modèle d'embeddings, prompt, taille du LLM) a été **mesuré** sur un jeu de questions, avec un lot de développement et un lot de test séparés. Les changements qui n'ont rien apporté sont documentés au même titre que ceux qui ont marché.

## Aperçu

![Réponse avec citations](app_reponse.png)

## Pipeline

```
PDF de cours
   |  extraction du texte (PyMuPDF) + nettoyage des caractères cassés
   v
1 chunk par slide (96 chunks, métadonnées : fichier, page)
   |  embeddings bge-m3
   v
Index vectoriel (ChromaDB, similarité cosinus)
   |  recherche des 4 slides les plus proches de la question
   v
LLM local (Ollama : qwen2.5:3b ou 7b) ou Claude par API, prompt avec extraits numérotés [1], [2]...
   v
Réponse + citations, ou refus "Je ne trouve pas cette information dans les cours."
```

Le LLM est appelé par `call_llm` et `stream_llm` dans `src/generation.py` : un nom de modèle qui commence par `claude` passe par l'API Anthropic, tout autre nom par Ollama. Le reste du pipeline ne change pas.

## Résultats

### Recherche : la bonne slide est-elle retrouvée ?

Jeu de 24 questions de développement (lot `dev`), puis 12 questions de test (lot `test`, mesuré une seule fois à la fin).
*Hit@k* = pourcentage de questions dont la bonne slide est dans les k premiers résultats. *MRR* = rang moyen inversé de la bonne slide (1 = toujours en première position).

| Version | Changement | Hit@1 | Hit@4 | MRR |
|---|---|---|---|---|
| v0 | baseline : chunks de 1000 caractères, `multilingual-e5-small` | 46 % | 75 % | 0,590 |
| v1 | une slide = un chunk, suppression des étapes d'animation en double | 50 % | 71 % | 0,597 |
| v2 | v1 + réparation des ligatures cassées du PDF | 50 % | 75 % | 0,604 |
| v3 | v2 + `multilingual-e5-base` | 54 % | 83 % | 0,660 |
| **v4** | v2 + `bge-m3` | **71 %** | **96 %** | **0,802** |
| v4, lot `test` | même configuration, 12 questions jamais utilisées pour les réglages | 83 % | 100 % | 0,903 |
| v5 | v4 + recherche hybride BM25, fusion RRF (poids égaux) | 67 % | 88 % | 0,740 |
| v5b | v5 avec un poids de 0,3 pour BM25 | 71 % | 92 % | 0,785 |

La recherche hybride n'a pas amélioré les résultats : elle reste disponible (`SEARCH_MODE = "hybrid"` dans `src/retrieval.py`, ou `--mode hybrid` dans `eval_retrieval.py`) mais n'est pas activée par défaut.

### Génération : que fait le LLM des slides retrouvées ?

Lot `dev` : 24 questions du cours et 8 questions hors cours. Recherche identique pour toutes les lignes (`bge-m3`, la bonne slide est dans les extraits pour 23 questions sur 24).

| LLM et prompt | Refus à tort | Réponses sans citation | Citent une page attendue | Hors cours refusées | Temps par question |
|---|---|---|---|---|---|
| `qwen2.5:3b`, prompt initial | 5/24 | 6/19 | 10/13 | 2/2 (jeu de 2 seulement) | environ 10 s |
| `qwen2.5:3b`, prompt v5 | 3/24 | 0/21 | 16/21 | 7/8 | environ 10 s |
| `qwen2.5:7b`, prompt v5 | 0/24 | 0/24 | 20/24 | 7/8 | 20 à 40 s (CPU) |

Le prompt v5 demande de refuser seulement si aucun extrait ne traite du sujet, place la question avant les extraits et répète la consigne à la fin du message.

## Ce que les mesures ont montré

- **Le modèle d'embeddings était le principal levier de la recherche.** Passer de `e5-small` à `bge-m3` fait gagner 25 points de Hit@1 et 21 points de Hit@4. Le découpage seul (v1) n'a pas apporté d'amélioration mesurable.
- **Un bug de données cachait des mots-clés.** Les PDF (générés par LaTeX) remplacent les ligatures « fi », « ff » et les guillemets par des caractères de contrôle invisibles : « signification » devenait « signicance ». La réparation (`CHAR_FIXES` dans `src/ingestion.py`) a permis de retrouver la slide sur le seuil α.
- **Le petit LLM échoue sur le refus, pas sur la recherche.** Avec `qwen2.5:3b`, le modèle a refusé de répondre trois fois alors que la bonne slide était dans ses extraits, parfois en première position. Le modèle 7B supprime ces refus.
- **Une citation ne garantit pas la fidélité.** Sur une question proche du cours mais absente des slides (écart-type d'une différence de deux moyennes), le 3B a écrit une formule de sa mémoire en citant une slide voisine. Ce cas montre qu'il faut mesurer la fidélité (voir les pistes).
- **La recherche lexicale (BM25) n'aide pas ici.** Plusieurs questions sont en anglais alors que les slides sont en français, et beaucoup de slides contiennent surtout des formules : BM25 fait remonter des slides qui partagent des mots fréquents (« échantillon », « moyenne ») et dégrade le classement de `bge-m3`, même avec un poids réduit.
- **Un score de développement n'est pas un score final.** Le lot `test` est resté fermé jusqu'à la fin, et la recherche y obtient un résultat cohérent avec le lot `dev`.

## Jeu d'évaluation

46 questions au total : 36 sur les cours (18 par cours, 24 en `dev` et 12 en `test`) et 10 hors cours (8 en `dev`, 2 en `test`), en français et en anglais. Chaque question indique le fichier source, la ou les pages attendues (plusieurs quand une slide animée existe en deux étapes), une réponse de référence et le lot.

Le jeu a été rédigé avec l'aide d'un LLM à partir des cours, et les numéros de page ont été vérifiés automatiquement dans le texte des PDF. Les étiquettes n'ont pas été modifiées après avoir vu les résultats.

Le fichier complet n'est pas publié : ses réponses de référence reprennent le contenu de supports de cours qui ne m'appartiennent pas. Format d'une entrée :

```json
{
  "id": "T07",
  "question": "Que représente le seuil de signification α ?",
  "source": "nom_du_cours.pdf",
  "pages": [20],
  "answerable": true,
  "split": "dev",
  "reference_answer": "..."
}
```

## Limites

- **Petit jeu de test** : 36 questions sur les cours, dont 12 en test. Une seule question déplace le score de 4 à 8 points, donc les petits écarts ne sont pas significatifs.
- **Jeu rédigé avec un LLM** : les scores sont probablement un peu optimistes par rapport à des questions d'étudiants réelles.
- **Le lot `dev` a servi à régler le prompt et le choix des modèles.** La génération n'a pas encore été évaluée sur le lot `test`.
- **Exactitude non mesurée automatiquement** : les compteurs de génération détectent les refus, les citations manquantes et les citations d'une mauvaise page, mais pas une réponse citée et fausse. Il n'y a pas encore de juge automatique.
- **Une question hors cours sur huit reçoit encore une réponse**, avec les deux modèles testés.
- **Un seul corpus** : deux cours de statistiques, 96 chunks. Les résultats ne se généralisent pas à d'autres documents sans nouvelle mesure.
- **Vitesse** : le modèle 7B met 20 à 40 secondes par réponse sur CPU, ce qui est lent pour un usage interactif.

## Installation et utilisation

Prérequis : Python 3.11 ou plus, et [Ollama](https://ollama.com/download) ou une clé API Anthropic.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
ollama pull qwen2.5:7b          # ou qwen2.5:3b, plus rapide
```

1. Déposer les PDF de cours dans `data/cours/` (ce dossier n'est pas versionné).
2. Construire l'index : `python rebuild_index.py` (le modèle `bge-m3`, environ 2 Go, est téléchargé au premier lancement).
3. Poser des questions : `python main.py`.

Pour changer de modèle d'embeddings, modifier `MODEL_KEY` dans `src/retrieval.py` puis reconstruire l'index. Pour changer de LLM, modifier `MODEL` dans `src/generation.py`, ou passer `--llm` (`python main.py --llm qwen2.5:7b`).

### Utiliser Claude au lieu d'un modèle local

Sans GPU, les modèles locaux sont lents. L'application peut aussi utiliser Claude par l'API Anthropic :

1. Créer une clé sur [console.anthropic.com](https://console.anthropic.com/) (service payant, facturé à l'usage).
2. Créer un fichier `.env` à la racine du projet (il est ignoré par git) :
   ```
   ANTHROPIC_API_KEY=sk-ant-...
   ```
3. Dans la barre latérale de l'application, choisir le fournisseur **Claude (API)** au lieu de **Ollama (local)**, puis le modèle. En ligne de commande : `python main.py --llm claude-opus-5-5`.

Les modèles proposés sont `claude-opus-5-5` (le plus fiable), `claude-sonnet-5-5` et `claude-haiku-5-5` (le plus rapide et le moins cher). L'effort de réflexion est réglé sur `low` (`CLAUDE_EFFORT` dans `src/generation.py`), suffisant pour des réponses courtes à partir d'extraits. En cas de refus de sécurité, l'API relance la requête sur un modèle de secours (`fallbacks="default"`).

**Attention :** avec Claude, la question et les extraits de cours retrouvés sont envoyés à l'API Anthropic. Ollama reste l'option entièrement locale.

### Application web

```
streamlit run app.py
```

L'interface permet de choisir le fournisseur (Ollama en local ou Claude par API), le modèle et le nombre de slides données au modèle, affiche la réponse en direct, puis la correspondance entre les numéros cités ([1], [2]...) et les slides sources, avec l'image de chaque slide. L'application suppose que l'index est déjà construit et que les PDF sont dans `data/cours/` pour afficher les images.

### Évaluation

```
python eval/eval_retrieval.py --label ma-version        # recherche, lot dev
python eval/eval_retrieval.py --split test              # lot test (à utiliser une seule fois)
python eval/eval_retrieval.py --mode hybrid             # comparer avec la recherche hybride BM25
python eval/eval_generation.py --llm qwen2.5:7b --label ma-version
python eval/eval_generation.py --llm claude-opus-5-5 --label claude-opus   # nécessite la clé API
python eval/show_problems.py eval/ma-version.md         # relire les réponses signalées
```

Les résultats sont ajoutés à `eval/results.csv` (recherche) et `eval/results_generation.csv` (génération).

## Structure

```
src/
  ingestion.py    extraction des PDF, nettoyage, découpage en chunks
  retrieval.py    embeddings, index ChromaDB, recherche
  generation.py   prompt, appel au LLM, extraction des citations
eval/
  eval_retrieval.py     métriques de recherche (Hit@k, MRR)
  eval_generation.py    métriques de génération, fichier de réponses à relire
  show_problems.py      affiche les réponses signalées
app.py            application web (Streamlit)
main.py           boucle de questions en ligne de commande
rebuild_index.py  reconstruit l'index
```


## Pistes d'amélioration

1. Évaluer la **fidélité** et l'exactitude des réponses avec un modèle juge plus fort (RAGAS avec une API).
2. Mesurer Claude sur le jeu d'évaluation (`eval_generation.py --llm claude-opus-5-5`) pour comparer avec les modèles locaux.
3. Ajouter un reranker (cross-encoder, par exemple `bge-reranker-v2-m3`) : la recherche hybride BM25 a été testée sans gain (v5).
4. Étendre le corpus et ajouter des questions écrites par des étudiants.
5. Conteneurisation (Docker) et déploiement de l'application.
