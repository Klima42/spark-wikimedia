# TP Crunch — Wikipédia FR

Le rendu demandé est `jobs/pages_fr.py`. Les calculs utilisent l'API RDD du cours.

L'exécution complète sur les 24 fichiers a réussi : **1 208 051 pages distinctes**
et **17 403 080 vues**. Les quatre jobs ont le statut `JobSucceeded`.
Consulter le [rapport de vérification](resultats/RAPPORT.md) et les
[quatre réponses complètes](resultats/resultats-20261101.txt).

## Exécution dans PowerShell

Docker Desktop doit être démarré. Depuis ce dossier :

```powershell
python telecharger.py 20261101
New-Item -ItemType Directory -Force data/spark-events
docker compose -f docker-compose.1w.yml up -d
docker exec crunch-spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /work/jobs/pages_fr.py 20261101
```

Le téléchargement porte sur 24 fichiers gzip (environ 1 Go selon l'énoncé).
Le jour est précisé pour ne télécharger que le 1er novembre, car le script
fourni télécharge deux jours par défaut. Un fichier horaire manquant provoque
un arrêt explicite pour éviter un résultat journalier incomplet.

Le Compose ajouté correspond au cluster à un worker de l'énoncé et évite
les services de supervision dont les configurations ne sont pas fournies
dans le Compose original.

## Les quatre réponses

Après `textFile`, `flatMap` conserve seulement les projets `fr` et `fr.m`,
exclut la page `-` et les titres contenant `:`. `reduceByKey` additionne
les vues par titre exact sur les 24 fichiers, desktop et mobile confondus.
Ce RDD est conservé en mémoire et sur disque pour les quatre actions :

| Question | Calcul | Action |
| --- | --- | --- |
| Q1 | Nombre de titres après regroupement | `count()` |
| Q2 | Somme des vues de tous les titres | `sum()` |
| Q3 | Dix titres ayant le plus de vues, ordre alphabétique en cas d'égalité | `takeOrdered(10)` |
| Q4 | Somme des vues par longueur du titre en mots séparés par `_` | `collect()` après `reduceByKey` |

Le driver exécute le script dans le conteneur master. Le master alloue
les ressources ; les executors du worker réalisent les calculs. Les données
sont accessibles au même chemin dans les conteneurs grâce au volume `data`.
Le mode local est refusé. Seuls les résultats agrégés utiles reviennent au driver.

## Vérification avec Topviews Analysis

Ouvrir https://pageviews.wmcloud.org/topviews/ et sélectionner :

- Projet : `fr.wikipedia.org` (le lien fourni en `en.wikipedia.org` concerne l'anglais).
- Date : le **1er novembre 2026**, en vue journalière plutôt que le mois entier.
- Comparer les titres et les vues du classement avec Q3.

Selon l'énoncé, Topviews retire quelques pages supplémentaires : des écarts
de classement ou de vues sont donc possibles. Cette comparaison externe
concerne Q3 ; elle ne valide pas directement Q1, Q2 et Q4.
Pour contrôler la cohérence interne, la somme des vues affichées en Q4
doit être égale à Q2.

## Interfaces et arrêt

- Master : http://localhost:8080
- Application pendant l'exécution : http://localhost:4040
- History Server après l'exécution : http://localhost:18080

```powershell
docker compose -f docker-compose.1w.yml down
```

## Mettre le travail sur GitHub

Sur GitHub, créer un dépôt public nommé `spark-wikimedia`, sans ajouter
de README, de licence ou de `.gitignore` à cette étape. Puis, depuis ce
dossier dans PowerShell :

```powershell
git init
git branch -M main
git add .gitignore README.md jobs/pages_fr.py docker-compose.1w.yml telecharger.py resultats/RAPPORT.md resultats/resultats-20261101.txt resultats/topviews-20261101.json
git commit -m "Realiser le TP Spark Wikimedia avec quatre jobs RDD"
git remote add origin https://github.com/Klima42/spark-wikimedia.git
git push -u origin main
```

Les données de plus de 1 Go et les journaux bruts restent exclus du dépôt.
Le Compose original fait référence à des configurations de supervision absentes ;
le fichier `docker-compose.1w.yml` publié suffit pour reproduire le TP.
L'URL à remettre une fois l'envoi réussi sera
`https://github.com/Klima42/spark-wikimedia`.
