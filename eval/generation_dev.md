# Réponses générées (qwen2.5:3b, embeddings bge-m3, lot dev)

## S01 — Pour quelles raisons utilise-t-on un échantillon plutôt que de mesurer toute la population ?
**Attendu :** Sampling_Theory_cours.pdf p.[2]
**Réponse de référence :** Parce que la population est impossible à connaître en entier, trop longue à mesurer et trop chère à atteindre.
**Réponse du modèle :** On utilise un échantillon plutôt que de mesurer toute la population pour des raisons logiques et pratiques. Premièrement, la population est souvent trop grande pour être mesurée en entier, ce qui est illustré par l'exemple donné dans l'extrait [1]. Il est mentionné que "la population est impossible à conserver en entier, trop longue à mesurer et trop chère à atteindre". Deuxièmement, l'extrait [2] explique que "l'inférence statistique utilise l'échantillon pour dire quelque chose d'une caractéristique numérique de la population". Cela signifie que l'échantillonnage permet d'obtenir des informations sur la population en général, sans avoir besoin de connaître toutes les informations individuelles.
**Pages citées :** Sampling_T p.2, Sampling_T p.3
**Pages dans les extraits :** Sampling_T p.2, Sampling_T p.3, Sampling_T p.23, Sampling_T p.14
**Bilan :** bonne slide retrouvée ; cite une bonne page

## T01 — Dans l'histoire du jury, pourquoi 4 jurés afro-américains sur 80 est-il si surprenant ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[7, 11]
**Réponse de référence :** Si la sélection était équitable (p = 0,5), X suit B(80 ; 0,5) et P(X ≤ 4) = 1,4 × 10^-18, bien moins probable que gagner plusieurs fois au Loto : le hasard seul ne l'explique pas.
**Réponse du modèle :** 4 jurés afro-américains sur 80 est si surprenant dans l'histoire du jury car, selon les calculs du statisticien, cela se produit avec une probabilité inférieure à 1 chance sur 100 millions [3]. C'est moins probable que de recevoir trois quintes flush royales d'affilée au poker, qui a une probabilité de 3,7 chance sur 100 millions [3]. Cette situation est considérée comme très improbable si la sélection des jurés était équitable [2].
**Pages citées :** Tests_hypo p.4, Tests_hypo p.7
**Pages dans les extraits :** Tests_hypo p.5, Tests_hypo p.4, Tests_hypo p.7, Tests_hypo p.6
**Bilan :** bonne slide retrouvée ; cite une bonne page

## T02 — Quelle est la différence entre l'hypothèse nulle et l'hypothèse alternative ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[13]
**Réponse de référence :** H0 donne la valeur du paramètre si rien de particulier ne s'est produit ; H1 dit ce que l'on soupçonne à la place.
**Réponse du modèle :** L'hypothèse nulle H0 et l'hypothèse alternative H1 ont des définitions distinctes :

L'hypothèse nulle H0 est la valeur du paramètre si rien de spécial ne s'est produit [1]. Elle contient toujours une égalité [1]. On la suppose vraie au départ, puis on regarde si les données sont trop surprenantes pour l'accepter [2]. 

L'hypothèse alternative H1, quant à elle, dit ce que l'on soupçonne à la place. Elle ne contient pas toujours une égalité [1]. H1 est écrite avant de regarder les données [2]. 

En résumé, H0 est la valeur par défaut ou la valeur attendue, tandis que H1 est ce que l'on suspecte ou ce que l'on cherche à démontrer.
**Pages citées :** Tests_hypo p.13, Tests_hypo p.35
**Pages dans les extraits :** Tests_hypo p.13, Tests_hypo p.35, Tests_hypo p.12, Tests_hypo p.76
**Bilan :** bonne slide retrouvée ; cite une bonne page

## S03 — Pourquoi le gigantesque sondage du Literary Digest en 1936 a-t-il donné un mauvais résultat ?
**Attendu :** Sampling_Theory_cours.pdf p.[5, 6]
**Réponse de référence :** Les 10 millions d'adresses venaient d'annuaires téléphoniques, de cartes grises et d'abonnés : en pleine Grande Dépression, les personnes aisées votaient Landon. L'échantillon était biaisé et la taille n'achète pas la représentativité.
**Réponse du modèle :** Le gigantesque sondage du Literary Digest en 1936 a donné un mauvais résultat en raison d'un échantillon biaisé [1]. Les 10 millions d'adresses utilisées pour ce sondage provenaient de sources biaisées, comme les annuaires téléphoniques, les cartes grises et les abonnés du magazine lui-même [2]. Ces sources étaient majoritairement utilisées par les personnes aisées, ce qui a conduit à une sous-représentation des personnes moins aises dans l'échantillon. En pleine Grande Dépression, avoir un téléphone ou une voiture signifiait généralement être aisé, et les personnes aisées ont tendance à voter pour Alf Landon [3]. Cela a conduit à une erreur de 19 points entre le résultat du sondage et la victoire réelle de Franklin Roosevelt [1].
**Pages citées :** Sampling_T p.6, Sampling_T p.5, Sampling_T p.46
**Pages dans les extraits :** Sampling_T p.6, Sampling_T p.5, Sampling_T p.46, Sampling_T p.7
**Bilan :** bonne slide retrouvée ; cite une bonne page

## S04 — Quelle différence y a-t-il entre un échantillonnage probabiliste et non probabiliste ?
**Attendu :** Sampling_Theory_cours.pdf p.[7]
**Réponse de référence :** Dans le non probabiliste, c'est une décision humaine (jugement, commodité, volontaires) qui choisit, avec un fort biais de sélection. Dans le probabiliste, c'est un mécanisme aléatoire (tirage dans une base de sondage) ; seul celui-ci permet de calculer l'écart possible entre échantillon et population.
**Réponse du modèle :** Un échantillonnage probabiliste permet de calculer à quelle distance l'échantillon peut être de la population, ce qui n'est pas possible avec un échantillonnage non probabiliste. Les extraits [1] et [3] expliquent que seul l'échantillonnage probabiliste permet de faire ces calculs. L'échantillonnage non probabiliste, comme celui basé sur la volonté des participants (comme les étudiants qui répondent à un sondage basé sur leur ID), introduit des biais de sélection qui rendent les résultats moins fiables.
**Pages citées :** Sampling_T p.7, Sampling_T p.46
**Pages dans les extraits :** Sampling_T p.7, Sampling_T p.8, Sampling_T p.46, Sampling_T p.48
**Bilan :** bonne slide retrouvée ; cite une bonne page

## T04 — Qu'est-ce que l'erreur de type II et la puissance d'un test ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[34, 35]
**Réponse de référence :** Erreur de type II : ne pas rejeter H0 alors que H1 est vraie, de probabilité β. La puissance 1 − β est la probabilité de détecter un biais qui existe réellement.
**Réponse du modèle :** Une erreur de type II (ou de seconde espèce) se produit lorsqu'on ne rejette pas la null hypothesis (H0) alors qu'elle est en fait fausse. C'est-à-dire, on ne détecte pas un biais ou un effet qui existe vraiment. Sa probabilité est notée par β. La puissance d'un test, notée par 1 - β, est la probabilité de détecter un biais ou un effet qui existe vraiment.
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.34, Tests_hypo p.76, Tests_hypo p.35, Tests_hypo p.16
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## T05 — Quelles sont les 5 étapes d'un test d'hypothèses ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[18]
**Réponse de référence :** 1) Écrire H0 et H1 ; 2) choisir le seuil α ; 3) trouver la région de non-rejet NRR ; 4) calculer la statistique de test T ; 5) décider en comparant T à la NRR, ou la p-value à α.
**Réponse du modèle :** Les 5 étapes d'un test d'hypothèses sont les suivantes :

1. Écrire les hypothèses H0 et H1, écrites avant les données [1][2].
2. Choisir le seuil de signification α, fixé à l'avance [2].
3. Trouver la région de non-rejet NRR (valeurs critiques lues dans la table) [1][2].
4. Calculer la statistique de test T à partir de l'échantillon [1][2].
5. Décider : comparer T à NRR, ou comparer la p-value à α [1][2].

Ces étapes sont décrites de manière détaillée dans les extraits de cours, aidant à comprendre comment effectuer un test d'hypothèses de manière logique et méthodique.
**Pages citées :** Tests_hypo p.18, Tests_hypo p.75
**Pages dans les extraits :** Tests_hypo p.18, Tests_hypo p.75, Tests_hypo p.2, Tests_hypo p.12
**Bilan :** bonne slide retrouvée ; cite une bonne page

## S06 — Pourquoi Abraham Wald a-t-il conseillé de blinder les moteurs des bombardiers ?
**Attendu :** Sampling_Theory_cours.pdf p.[10, 11]
**Réponse de référence :** Les avions revenus étaient touchés surtout aux ailes et au fuselage ; ceux touchés au moteur ne sont jamais rentrés. L'échantillon (avions rentrés) n'était pas la population (tous les avions) : il faut se demander qui manque dans l'échantillon.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Sampling_T p.11, Sampling_T p.37, Tests_hypo p.57, Tests_hypo p.52
**Bilan :** bonne slide retrouvée ; REFUS À TORT

## S07 — Qu'est-ce qu'il faut pour faire un tirage aléatoire simple et quelle probabilité a chaque individu ?
**Attendu :** Sampling_Theory_cours.pdf p.[14]
**Réponse de référence :** Seulement une liste des individus (base de sondage). Chaque individu a la même probabilité n/N d'être sélectionné.
**Réponse du modèle :** Pour faire un tirage aléatoire simple, il faut que chaque individu ait la même chance d'être inclus dans l'échantillon [1]. La probabilité de chaque individu d'être inclus dans l'échantillon est donc la même [1].
**Pages citées :** Sampling_T p.9
**Pages dans les extraits :** Sampling_T p.9, Sampling_T p.8, Tests_hypo p.6, Tests_hypo p.7
**Bilan :** BONNE SLIDE ABSENTE des extraits ; ne cite pas la bonne page

## T07 — Que représente le seuil de signification α ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[20]
**Réponse de référence :** C'est la probabilité d'erreur de type I que l'on accepte : α = P(rejeter H0 | H0 vraie), fixée à l'avance. Avec α = 5 %, on rejetterait H0 à tort environ 5 fois sur 100.
**Réponse du modèle :** Le seuil de signification α représente la probabilité d'erreur de type I, c'est-à-dire la probabilité de rejeter l'hypothèse nulle H0 lorsque cette dernière est vraie. [1]
**Pages citées :** Tests_hypo p.20
**Pages dans les extraits :** Tests_hypo p.20, Tests_hypo p.22, Tests_hypo p.69, Tests_hypo p.43
**Bilan :** bonne slide retrouvée ; cite une bonne page

## T08 — Quelle est la région de non-rejet d'un test bilatéral à 5 % avec la loi normale ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[22, 27]
**Réponse de référence :** NRR = [−1,96 ; 1,96] : z_{α/2} = 1,96 laisse 2,5 % de chaque côté.
**Réponse du modèle :** La région de non-rejet d'un test bilatéral à 5 % avec la loi normale est [−1,96 ; 1,96]. C'est ce qui est indiqué à la page 27 du fichier "Tests_hypotheses_1_un_parametre.pdf".
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.27, Tests_hypo p.69, Tests_hypo p.73, Tests_hypo p.29
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## S09 — Sur la population de 18 personnes (9 noirs, 6 rouges, 3 bleus), combien en tire-t-on dans chaque strate pour un échantillon de 5 ?
**Attendu :** Sampling_Theory_cours.pdf p.[18, 19]
**Réponse de référence :** Allocation proportionnelle : 5×1/2 = 2,5 → 2 noirs ; 5×1/3 ≈ 1,7 → 2 rouges ; 5×1/6 ≈ 0,8 → 1 bleu.
**Réponse du modèle :** Pour un échantillon de 5 personnes dans une population de 18 personnes (9 noirs, 6 rouges, 3 bleus), on utilise l'allocation proportionnelle pour déterminer combien on tire dans chaque strate. 

L'allocation proportionnelle consiste à attribuer aux strates des proportions de l'échantillon total en fonction de la proportion de chaque strate dans la population totale. 

Dans ce cas, on calcule comme suit :

- Pour les noirs (stratum Black) : 
  - Proportion dans la population : 9/18 = 1/2
  - Proportion dans l'échantillon : 5 × 1/2 = 2.5
  - On arrondit à l'entier inférieur : 2

- Pour les rouges (stratum Red) : 
  - Proportion dans la population : 6/18 = 1/3
  - Proportion dans l'échantillon : 5 × 1/3 ≈ 1.7
  - On arrondit à l'entier inférieur : 1

- Pour les bleus (stratum Blue) : 
  - Proportion dans la population : 3/18 = 1/6
  - Proportion dans l'échantillon : 5 × 1/6 ≈ 0.83
  - On arrondit à l'entier inférieur : 0

Donc, on tire 2 noirs, 1 rouge et 0 bleus dans l'échantillon de 5 personnes.
**Pages citées :** -
**Pages dans les extraits :** Sampling_T p.31, Sampling_T p.17, Sampling_T p.23, Sampling_T p.19
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## S10 — Dans quel cas l'échantillonnage par grappes marche-t-il mal ?
**Attendu :** Sampling_Theory_cours.pdf p.[20, 26]
**Réponse de référence :** Quand les grappes sont homogènes en interne : les observations d'une même grappe sont corrélées (exemple : 12 communes du bassin minier ne mesurent pas le revenu du Nord) et un redressement devient nécessaire.
**Réponse du modèle :** L'échantillonnage par grappes ne marche pas bien lorsque les grappes sont internesment homogènes. Dans ce cas, les observations d'une même grappe sont corrélées, ce qui entraîne une perte de précision. Cela est illustré par l'exemple où on tire 12 communes dans un bassin minier, on ne mesurera pas le revenu du Nord, car les observations d'une même grappe sont corrélées.
**Pages citées :** -
**Pages dans les extraits :** Sampling_T p.23, Sampling_T p.48, Sampling_T p.20, Sampling_T p.25
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## T10 — Comment calcule-t-on la statistique de test pour une moyenne quand σ est connu ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[30, 56]
**Réponse de référence :** T = (x̄ − µ_H0) / σ_X̄ avec σ_X̄ = σ/√n : l'écart entre la moyenne observée et celle de H0, en nombre d'écarts-types.
**Réponse du modèle :** La statistique de test T pour une moyenne quand σ est connu est calculée par la formule : [2] T = ¯x −µH0
σ ¯X

Ici, ¯x représente la moyenne de l'échantillon, µH0 est la valeur de la moyenne supposée par l'hypothèse nulle, et σ est la valeur de la variance ou de l'écart-type de la population connue. La statistique de test T mesure l'écart entre la moyenne de l'échantillon et la moyenne supposée par l'hypothèse nulle, exprimé en nombre d'écarts-types de la distribution d'échantillonnage.
**Pages citées :** Tests_hypo p.30
**Pages dans les extraits :** Tests_hypo p.56, Tests_hypo p.30, Sampling_T p.45, Tests_hypo p.48
**Bilan :** bonne slide retrouvée ; cite une bonne page

## T11 — Why do we never say that we accept H0?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[31, 36]
**Réponse de référence :** Not rejecting H0 only means the sample does not give enough evidence against it, like not accusing a coin. α is controlled but β is not, so a real bias can be missed.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.36, Tests_hypo p.31, Tests_hypo p.33, Tests_hypo p.20
**Bilan :** bonne slide retrouvée ; REFUS À TORT

## S12 — Which sampling design is the cheapest and which one is the most precise?
**Attendu :** Sampling_Theory_cours.pdf p.[26]
**Réponse de référence :** Cluster sampling is the cheapest (low cost) but less precise; stratified sampling is more precise but costs more and needs the population structure; simple random sampling is the medium reference.
**Réponse du modèle :** The most precise sampling design is Stratified Random Sampling, as it allows for better precision by dividing the population into strata based on specific characteristics. This is indicated in the extract [3] on page 15, where it states that "the precision of an estimate depends on the variance of the characteristic: less variance inside the strata ⇒ a more precise estimate."

The cheapest sampling design is Cluster Sampling, as it saves cost by dividing the population into clusters and only sampling a subset of those clusters. This is mentioned in the extract [2] on page 26, where it states "Cluster sampling saves cost and loses precision."

Therefore, the most precise design is Stratified Random Sampling, and the cheapest design is Cluster Sampling. [3][2]
**Pages citées :** Sampling_T p.26, Sampling_T p.15
**Pages dans les extraits :** Sampling_T p.48, Sampling_T p.26, Sampling_T p.15, Sampling_T p.7
**Bilan :** bonne slide retrouvée ; cite une bonne page

## S13 — Pourquoi beaucoup de sondages américains se sont-ils trompés en 2016 ?
**Attendu :** Sampling_Theory_cours.pdf p.[28, 29]
**Réponse de référence :** Ils n'avaient pas redressé l'échantillon sur le diplôme : les diplômés étaient 45 % des répondants pour 33 % de l'électorat, et en 2016 ils votaient surtout Clinton alors que les non-diplômés votaient Trump, ce qui tirait toutes les estimations vers Clinton.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Sampling_T p.28, Sampling_T p.6, Sampling_T p.2, Sampling_T p.5
**Bilan :** bonne slide retrouvée ; REFUS À TORT

## T13 — How do I compute the p-value for a left-tailed test?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[41]
**Réponse de référence :** p = P(Z ≤ T) where Z follows the standard normal distribution N(0,1) (right-tailed: P(Z ≥ T); two-tailed: 2 × P(Z ≥ |T|)).
**Réponse du modèle :** Pour un test unilatéral à gauche, la p-value est calculée comme suit : p = P(Z ≤T) [2]. Ici, Z suit la loi normale centrée réduite N(0, 1), et T est le test statistique obtenu. La p-value représente la probabilité de voir un résultat aussi extrême ou plus extrême que celui observé, supposant que l'hypothèse nulle (H0) est vraie.
**Pages citées :** Tests_hypo p.76
**Pages dans les extraits :** Tests_hypo p.41, Tests_hypo p.76, Tests_hypo p.19, Tests_hypo p.43
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## T14 — Une p-value de 0,03 veut-elle dire qu'il y a 3 % de chances que H0 soit vraie ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[44]
**Réponse de référence :** Non. La p-value est calculée en supposant H0 vraie : c'est la probabilité d'obtenir des données aussi extrêmes si H0 est vraie, pas la probabilité de H0.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.44, Tests_hypo p.42, Tests_hypo p.76, Tests_hypo p.73
**Bilan :** bonne slide retrouvée ; REFUS À TORT

## S15 — Quelle est la prévalence d'hypertension estimée à l'hôpital après redressement ?
**Attendu :** Sampling_Theory_cours.pdf p.[39, 40]
**Réponse de référence :** 33,5 % avec redressement, contre 41 % sans : l'estimation brute était biaisée de 7,5 points vers le haut parce que les patients âgés étaient sur-représentés.
**Réponse du modèle :** La prévalence d'hypertension estimée à l'hôpital après redressement est de 33,5% [1].
**Pages citées :** Sampling_T p.40
**Pages dans les extraits :** Sampling_T p.40, Sampling_T p.38, Sampling_T p.35, Tests_hypo p.73
**Bilan :** bonne slide retrouvée ; cite une bonne page

## S17 — Dans l'exemple des 5 étudiants, quelles moyennes peut-on obtenir avec un échantillon de 3 ?
**Attendu :** Sampling_Theory_cours.pdf p.[43]
**Réponse de référence :** Il y a 10 échantillons possibles et 8 valeurs différentes de x̄, de 4,33 h à 7,67 h ; aucune ne vaut exactement la vraie moyenne de 6 h. C'est la variation d'échantillonnage.
**Réponse du modèle :** Pour un échantillon de 3 étudiants parmi les 5, on peut obtenir les moyennes suivantes :

1.67 h

Cette moyenne est calculée en utilisant les valeurs des étudiants A, B et D, qui correspondent aux heures de travail personnel de 7, 3 et 10 heures respectivement. La moyenne est donc (7 + 3 + 10) / 3 = 16/3 ≈ 5.33 h. 

La logique derrière cela est que l'échantillonnage aléatoire permet de générer différentes combinaisons de 3 étudiants parmi les 5, et chaque combinaison génère une moyenne différente. Avec 3 étudiants, il y a 10 combinaisons possibles (combinatoire C(5,3)), et la moyenne de ces 10 combinaisons est de 16/3 ≈ 5.33 h. 

Donc, avec un échantillon de 3 étudiants, la moyenne peut varier autour de 5.33 h, reflétant la dispersion de l'échantillonnage.
**Pages citées :** -
**Pages dans les extraits :** Sampling_T p.42, Sampling_T p.45, Sampling_T p.43, Sampling_T p.44
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## T16 — Dans l'exemple d'Allô Mairie, que conclut-on avec 87 % de satisfaits sur 100 appels ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[51]
**Réponse de référence :** T = −1 est dans la NRR (p-value = 0,159 > 0,05) : H0 n'est pas rejetée. L'audit ne montre pas que l'objectif de 90 % est manqué ; un tel écart arrive 16 fois sur 100 par hasard.
**Réponse du modèle :** Dans l'exemple d'Allô Mairie, avec 87% de satisfaits sur 100 appels, on conclut que l'objectif de 90% de satisfaction n'a pas été manqué au seuil de 5%. Cela signifie que les données observées (87%) ne sont pas suffisamment surprenantes pour rejeter l'hypothèse nulle (H0) selon laquelle la satisfaction est au moins de 90%. La p-value calculée est de 0,159, qui est supérieure à l'alpha de 0,05, ce qui conduit à ne pas rejeter l'hypothèse nulle.
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.50, Tests_hypo p.51, Sampling_T p.24, Tests_hypo p.42
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## T17 — Après avoir vu les résultats, peut-on choisir le sens de H1 ?
**Attendu :** Tests_hypotheses_1_un_parametre.pdf p.[72, 73]
**Réponse de référence :** Non : choisir le sens de H1 après avoir vu de quel côté tombent les données permet de rejeter des deux côtés, donc le vrai risque d'erreur de type I devient 2α = 10 % au lieu de 5 %.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.73, Tests_hypo p.28, Tests_hypo p.11, Tests_hypo p.13
**Bilan :** bonne slide retrouvée ; REFUS À TORT

## S19 — Comment évolue la dispersion de la moyenne d'échantillon quand on augmente n ?
**Attendu :** Sampling_Theory_cours.pdf p.[45, 48]
**Réponse de référence :** Elle diminue avec n, à peu près comme 1/√n dans une grande population ; et ce n'est pas σ (dispersion des personnes).
**Réponse du modèle :** La dispersion de la moyenne d'échantillon diminue quand on augmente n. Selon l'extrait [2] du cours, "Leur écart-type vaut q1010P(¯x−6)2=1h — bien moins que σ=2,45h. Moyenner trois étudiants déjà apprivoise déjà la variabilité." Cela signifie que plus on augmente le nombre d'échantillons (n), plus la dispersion de la moyenne d'échantillon rétrécit, se rapprochant de la vraie valeur µ.
**Pages citées :** Sampling_T p.44
**Pages dans les extraits :** Sampling_T p.45, Sampling_T p.44, Sampling_T p.49, Sampling_T p.46
**Bilan :** bonne slide retrouvée ; ne cite pas la bonne page

## X01 — Quelle est la capitale du Japon ?
**Attendu :** refus
**Réponse de référence :** Je ne trouve pas cette information dans les cours.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Tests_hypo p.50, Tests_hypo p.28, Sampling_T p.42, Tests_hypo p.8
**Bilan :** refus correct

## X03 — Comment fonctionne un réseau de neurones convolutif ?
**Attendu :** refus
**Réponse de référence :** Je ne trouve pas cette information dans les cours.
**Réponse du modèle :** Je ne trouve pas cette information dans les cours.
**Pages citées :** -
**Pages dans les extraits :** Sampling_T p.15, Sampling_T p.48, Sampling_T p.35, Sampling_T p.33
**Bilan :** refus correct
