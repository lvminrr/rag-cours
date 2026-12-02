# GetMyDegree : un assistant de révision avec citations, évalué par des mesures

Assistant de questions-réponses sur des supports de cours (PDF de slides). Il répond en français ou en anglais, **cite la slide source** (fichier et page) et **refuse de répondre** quand l'information n'est pas dans les cours.

Le projet est surtout un exercice de méthode : chaque choix technique (découpage, modèle d'embeddings, prompt, taille du LLM) a été **mesuré** sur un jeu de questions, avec un lot de développement et un lot de test séparés. Les changements qui n'ont rien apporté sont documentés au même titre que ceux qui ont marché.

## Aperçu

![Un devoir rédigé, corrigé et noté par l'application (mode privé, qwen2.5:7b)](app_reponse.png)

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
- **Un seul corpus évalué** : deux cours de statistiques, 96 chunks. On peut importer d'autres cours, mais les scores ci-dessus ne s'y appliquent pas sans nouvelle mesure ; le nettoyage du texte (`FOOTER_PREFIX`, `CHAR_FIXES`) a été réglé pour ces PDF.
- **Vitesse** : le modèle 7B est lent sans carte graphique assez grande (voir « Gratuit ou payant » plus bas).

## Application de bureau (Windows)

Une application à télécharger, pensée pour quelqu'un qui ne connaît rien à l'IA : on y ajoute ses cours en PDF (glisser-déposer), on pose ses questions, et chaque réponse renvoie à la page du cours, qu'on peut ouvrir d'un clic. Aucun jargon à l'écran : on choisit entre le **mode privé** (gratuit, tout reste sur l'ordinateur) et le **mode en ligne** (rapide, payant).

**Pour la partager :** construire l'archive (voir plus bas), puis envoyer `dist/GetMyDegree-windows.zip`. La personne décompresse le dossier et double-clique sur `GetMyDegree.exe`. Le fichier `LISEZ-MOI.txt` du dossier explique la suite :

- à la première ouverture, l'application télécharge l'outil qui lit les cours (`bge-m3`, environ 2,3 Go, une seule fois) avec une barre de progression ;
- **mode privé** : l'application guide l'installation du logiciel gratuit [Ollama](https://ollama.com/download), le démarre si besoin, puis installe l'assistant (version complète 4,7 Go ou légère 1,9 Go) d'un clic ;
- **mode en ligne** : chacun colle sa propre clé Anthropic dans les réglages (elle reste sur son ordinateur).

### Gratuit ou payant : le choix à faire

Aucun des deux modes n'est parfait. C'est un choix entre le prix, la vitesse et la confidentialité.

| | Mode privé (Ollama) | Mode en ligne (Claude) |
|---|---|---|
| Prix | gratuit | payé à l'usage par chaque utilisateur, avec sa propre clé |
| Confidentialité | tout reste sur l'ordinateur | la question et les extraits de cours sont envoyés à Anthropic |
| Vitesse | dépend de l'ordinateur | rapide sur n'importe quel ordinateur |
| Installation | environ 7 Go à télécharger | 2,3 Go (l'outil qui lit les cours) |

**Pourquoi la vitesse du mode privé dépend tant de l'ordinateur.** L'assistant doit tenir dans la mémoire de la carte graphique pour être rapide. Mesure sur un PC portable avec une GeForce GTX 1650 (4 Go) : la version complète (4,7 Go) n'y tient pas. Elle tourne à 58 % sur le processeur et écrit environ 9 tokens (morceaux de mots) par seconde, soit 10 à 30 secondes par réponse et environ une minute par bloc de fiche. La version légère (1,9 Go) tient dans la carte et va plus vite, mais elle se trompe plus souvent (3 refus à tort contre 0 sur le lot `dev`). Sans carte graphique, tout tourne sur le processeur : c'est utilisable, mais lent.

**Pourquoi l'application n'est pas livrée avec une clé.** Une clé mise dans l'application pourrait en être extraite par n'importe qui. Toute l'utilisation, la sienne et celle des autres, serait alors facturée au propriétaire de la clé, sans plafond. Offrir le mode en ligne à tous demanderait un petit serveur qui garde la clé, limite l'usage de chacun et paie l'API : un coût qui grandit avec le nombre d'utilisateurs. L'application laisse donc chacun choisir : le mode privé gratuit, ou sa propre clé.

**Piste non encore réalisée.** Certains fournisseurs proposent une formule gratuite, avec un nombre limité de requêtes par jour. Chaque utilisateur pourrait y créer sa propre clé gratuite. Ce serait un mode en ligne gratuit pour les ordinateurs trop lents pour le mode privé. Avant de l'ajouter, il faudra vérifier les quotas et les conditions d'utilisation des données sur ces formules.

L'application a quatre onglets :

- **Questions** : réponses tirées des cours, avec la page de chaque information. Les messages simples (« salut », « merci », « qui es-tu ? ») reçoivent une réponse normale, sans recherche dans les cours.
- **Fiches** : fiche de révision d'un cours entier ou de quelques pages (notions, formules, pièges à éviter), où chaque point renvoie à sa page. Les fiches sont gardées dans l'application, et peuvent être copiées, imprimées ou enregistrées en PDF.
- **Entraînement** : examen blanc au choix, **QCM** (correction et explication de chaque réponse) ou **devoir rédigé** (questions ouvertes avec barème, copie corrigée et notée sur 20, avec ce qui manquait et le corrigé). Trois niveaux : facile, moyen, difficile. Les questions s'affichent au fur et à mesure : on commence à répondre sans attendre la fin. Les notes sont gardées dans « Mes résultats ».
- **Cartes** : cartes mémoire (question au recto, réponse au verso, avec la page) créées d'un clic à partir d'une fiche, en un seul appel au modèle (environ 1 min en mode privé). Révision espacée : une carte sue revient après 1, 3, 7 puis 21 jours ; une carte pas encore sue revient en fin de séance, puis le lendemain. Révision au clavier (Espace, ←, →).
- **Revoir mes erreurs** : chaque question de QCM ratée revient, en répétition espacée (boîtes de Leitner : le lendemain, puis 3 et 7 jours plus tard après chaque réussite, jusqu'à être acquise). Instantané : rien n'est à générer.

Fiches et examens sont créés à partir du texte des pages choisies, jamais de la mémoire du modèle (`src/study.py`). Le cours est découpé en blocs de quelques pages pour tenir dans la fenêtre de contexte d'un petit modèle local ; en mode privé, compter environ une minute par bloc. La durée estimée (nombre de blocs × durée mesurée d'un appel) est affichée avant de lancer.

**Correction des devoirs.** Le barème de chaque question est une liste de faits précis (« La phase claire produit de l'ATP et du NADPH »), pas des thèmes (« Description de la phase claire ») : un thème laissait passer une réponse vague. Le modèle vérifie les critères un par un et doit recopier le passage de la copie qui remplit chacun ; un « oui » sans passage retrouvé dans la copie ne compte pas, et un critère dont aucun mot propre (« CO₂ », « plateau ») n'apparaît dans la copie vaut au plus la moitié des points. Le programme calcule la note, et la remarque de marge est construite à partir de ces verdicts, pour qu'elle ne puisse pas les contredire. Mesure sur des copies de qualité connue (`eval/eval_grading.py`, résultats dans `eval/results_grading.csv`) : la version d'origine notait 11 copies sur 16 dans la bonne fourchette, toutes ses erreurs en trop indulgent (3,5/4 pour une réponse qui oubliait la moitié du barème), et 2 remarques reprochaient un oubli à une note pleine. La version actuelle en note 18 sur 19 dans la fourchette (écart moyen 0,09 contre 0,16), sans contradiction ; la seule erreur est trop sévère (2/4 au lieu de 2,5 à 3,5). Limite connue : le modèle local reconnaît mal certains synonymes (« quantité de CO2 » pour « concentration en CO₂ ») et peut se tromper sur un critère isolé, même quand la note d'ensemble est juste. En contrepartie, la correction fait un appel par critère : environ 1 minute pour un devoir de deux questions en mode privé.

Les QCM écartent les questions dont une proposition est « toutes les réponses » ou « aucune » : interdites par la consigne, le modèle local en écrivait quand même, et la bonne réponse indiquée devenait fausse.

Les cours, l'index, la clé et la mémoire de l'interface (fiches, résultats, erreurs à revoir, réglages, dans `memoire/`) de chaque utilisateur sont rangés dans `%APPDATA%\GetMyDegree`, pas dans le dossier de l'application. La mémoire ne peut pas rester dans le navigateur : le port local change à chaque lancement, et chaque port compte pour lui comme un site différent. Un cours retiré part dans une corbeille et peut être remis avec « Annuler ».

Fermer la fenêtre ferme l'application ; un double-clic sur l'application déjà ouverte rouvre simplement sa fenêtre (une seule copie à la fois, pour ne pas abîmer l'index).

L'application n'est pas signée : Windows peut afficher « Windows a protégé votre ordinateur » ; il faut cliquer sur « Informations complémentaires » puis « Exécuter quand même ».

## Installation pour le développement

Prérequis : Python 3.11 ou plus, et [Ollama](https://ollama.com/download) ou une clé API Anthropic.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
ollama pull qwen2.5:7b          # ou qwen2.5:3b, plus rapide
```

- **Application** : `python -m appli.launcher` ouvre l'application dans sa propre fenêtre (Microsoft Edge en mode application). Pour travailler sur l'interface dans un navigateur : `python -m uvicorn appli.server:app --port 8765`, puis ouvrir http://127.0.0.1:8765.
- **Ligne de commande** : `python main.py` (ou `python main.py --llm claude-opus-5-5`). Les PDF vont dans `data/cours/` ; `main.py` reconstruit l'index si les cours ont changé, `python rebuild_index.py` le fait à la demande.
- **Construire l'application à partager** : `pip install pyinstaller`, puis `python packaging\build.py`. Résultat : `dist\GetMyDegree\` et l'archive `dist\GetMyDegree-windows.zip` (environ 1 Go, surtout PyTorch). Une version Mac devrait être construite sur un Mac.

En développement, les données restent dans le projet (`data/cours`, `chroma_db`, `.env`) ; la variable `RAG_DATA_DIR` permet de les mettre ailleurs (c'est ce que fait l'application empaquetée).

Pour changer de modèle d'embeddings, modifier `MODEL_KEY` dans `src/retrieval.py` puis reconstruire l'index. Pour changer le modèle local par défaut, modifier `MODEL` dans `src/generation.py`.

### Mode en ligne (Claude)

Les modèles proposés sont `claude-opus-5-5` (« Le plus précis », par défaut), `claude-sonnet-5-5` (« Équilibré ») et `claude-haiku-5-5` (« Le plus rapide »). L'effort de réflexion est réglé sur `low` (`CLAUDE_EFFORT` dans `src/generation.py`), suffisant pour des réponses courtes à partir d'extraits. En cas de refus de sécurité, l'API relance la requête sur un modèle de secours (`fallbacks="default"`). En développement, la clé peut aussi être mise dans un fichier `.env` (`ANTHROPIC_API_KEY=sk-ant-...`, ignoré par git).

**Attention :** en mode en ligne, la question et les extraits de cours retrouvés sont envoyés à l'API Anthropic. Le mode privé (Ollama) reste entièrement local.

### Évaluation

```
python eval/eval_retrieval.py --label ma-version        # recherche, lot dev
python eval/eval_retrieval.py --split test              # lot test (à utiliser une seule fois)
python eval/eval_retrieval.py --mode hybrid             # comparer avec la recherche hybride BM25
python eval/eval_generation.py --llm qwen2.5:7b --label ma-version
python eval/eval_generation.py --llm claude-opus-5-5 --label claude-opus   # nécessite la clé API
python eval/show_problems.py eval/ma-version.md         # relire les réponses signalées
python eval/eval_study.py --file "mon cours.pdf" --ranges 3-10 11-20 --label ma-version   # qualité des QCM
python eval/eval_cards.py --file "mon cours.pdf" --ranges 3-10 11-20 --label ma-version   # qualité des cartes
python eval/eval_grading.py --label ma-version                                             # justesse des notes de devoir
```

Les résultats sont ajoutés à `eval/results.csv` (recherche) `eval/results_generation.csv` (génération) et `eval/results_study.csv` (QCM) et `eval/results_cards.csv` (cartes).

## Structure

```
src/
  ingestion.py    extraction des PDF, nettoyage, découpage en chunks
  retrieval.py    embeddings, index ChromaDB, recherche
  generation.py   prompt, appel au LLM (Ollama ou Claude), extraction des citations, conversation simple
  study.py        fiches de révision, QCM, devoirs et correction notée
  corpus.py       import, suppression (corbeille) et réindexation des cours
  paths.py        emplacement des données (projet ou dossier de l'utilisateur)
appli/
  server.py       serveur local (FastAPI) : cours, questions en direct, fiches, examens, pages en image, modes
  static/         interface (HTML, CSS, JavaScript, sans dépendance externe)
    fonts/        polices libres (OFL) incluses : Atkinson Hyperlegible Next et Caveat
  launcher.py     démarre le serveur et ouvre la fenêtre de l'application
packaging/
  build.py        construit l'application Windows (PyInstaller) et l'archive à partager
eval/
  eval_retrieval.py     métriques de recherche (Hit@k, MRR)
  eval_generation.py    métriques de génération, fichier de réponses à relire
  show_problems.py      affiche les réponses signalées
  eval_study.py         contrôles automatiques des QCM générés (explication recopiée, bonne réponse trop longue, doublons, généralités hors cours)
  eval_cards.py         contrôles automatiques des cartes mémoire (réponse dans la question, verso trop long, sans page)
  eval_grading.py       notes de devoir comparées à la fourchette attendue, sur des copies de qualité connue
main.py           boucle de questions en ligne de commande
rebuild_index.py  reconstruit l'index
```


## Pistes d'amélioration

1. Évaluer la **fidélité** et l'exactitude des réponses avec un modèle juge plus fort (RAGAS avec une API).
2. Mesurer Claude sur le jeu d'évaluation (`eval_generation.py --llm claude-opus-5-5`) pour comparer avec les modèles locaux.
3. Ajouter un reranker (cross-encoder, par exemple `bge-reranker-v2-m3`) : la recherche hybride BM25 a été testée sans gain (v5).
4. Étendre le corpus et ajouter des questions écrites par des étudiants.
5. Mesurer la qualité des fiches et des examens (questions fidèles au cours, notes cohérentes avec celles d'un enseignant).
6. Évaluer fiches, QCM et cartes avec un juge plus fort que des contrôles automatiques (relecture humaine ou modèle juge).
7. Signer l'application Windows et fournir un installateur ; construire une version Mac.
