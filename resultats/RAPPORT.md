# Résultats — Wikipédia FR, 1er novembre 2026

Exécution réelle avec Spark 3.5.1 en cluster standalone Docker : un worker,
2 cœurs, 2 Go de mémoire annoncée. Les 24 fichiers gzip ont été téléchargés
avec le script fourni (1 055 307 977 octets compressés).

- Q1 : **1 208 051 pages distinctes**.
- Q2 : **17 403 080 vues**.
- Q3 : classement ci-dessous.
- Q4 : détail dans [la sortie du programme](resultats-20261101.txt).

Les journaux Spark confirment **4 jobs, tous réussis**, et la fin de
l'application `app-20261214093421-0000`.
La somme de tous les groupes Q4 est égale à Q2 : **17 403 080**.

## Comparaison de Q3

Référence : [API officielle Wikimedia](https://wikimedia.org/api/rest_v1/metrics/pageviews/top/fr.wikipedia/all-access/2026/11/01),
projet français, tous accès, 1er novembre 2026. La réponse brute est conservée
ici dans `topviews-20261101.json`. On exclut `-` et les titres contenant `:`
dans cette référence pour comparer les articles retenus par le TP.

| Rang TP | Article | Vues TP | Rang référence | Vues référence | Écart TP − référence |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Florence_Arthaud | 371289 | 1 | 377391 | -6102 |
| 2 | Olivier_de_Kersauson | 57441 | 2 | 58982 | -1541 |
| 3 | Vianney | 40305 | 3 | 40488 | -183 |
| 4 | Flo_(film) | 37461 | 4 | 38121 | -660 |
| 5 | Gabby_Williams | 33661 | 7 | 34035 | -374 |
| 6 | Route_du_Rhum | 33596 | 6 | 34468 | -872 |
| 7 | Laurent_Bourgnon | 32463 | 5 | 35461 | -2998 |
| 8 | Rebecca_(film,_1940) | 31640 | 8 | 32250 | -610 |
| 9 | Christine_Lagarde | 25547 | 9 | 25449 | +98 |
| 10 | Stéphane_Caillard | 24647 | 10 | 25324 | -677 |

Les dix articles sont les mêmes. Leur ordre diffère pour trois articles et
les nombres de vues ne sont pas identiques. La comparaison constitue un
contrôle de plausibilité ; elle ne prouve pas une égalité entre les données
des dumps horaires utilisés par le TP et celles de l'API.
L'énoncé signale également des exclusions supplémentaires dans Topviews.
Les résultats du rendu suivent les filtres précis de l'énoncé.
