"""TP Crunch : quatre actions RDD sur les pageviews de Wikipédia FR."""

import argparse
from datetime import datetime
from operator import add
from pathlib import Path

from pyspark import StorageLevel
from pyspark.sql import SparkSession


def lire_page(ligne):
    """Ne garder que les articles FR desktop et mobile, avec leur titre exact."""
    champs = ligne.split()
    if len(champs) != 4:
        return []
    projet, titre, vues, _ = champs
    if projet not in {"fr", "fr.m"} or titre == "-" or ":" in titre:
        return []
    return [(titre, int(vues))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jour", help="Jour à analyser au format AAAAMMJJ")
    args = parser.parse_args()
    try:
        datetime.strptime(args.jour, "%Y%m%d")
        if len(args.jour) != 8:
            raise ValueError()
    except ValueError:
        parser.error("Le jour doit être une date valide au format AAAAMMJJ.")

    dossier = Path("/work/data/pageviews") / args.jour
    fichiers = [dossier / f"pageviews-{args.jour}-{h:02d}0000.gz" for h in range(24)]
    manquants = [p.name for p in fichiers if not p.is_file() or p.stat().st_size == 0]
    if manquants:
        parser.error("Les 24 fichiers horaires sont nécessaires. Manquants : " + ", ".join(manquants))

    # Dossier partagé avec le History Server, accessible en écriture au driver.
    Path("/work/data/spark-events").mkdir(parents=True, exist_ok=True)
    spark = (SparkSession.builder
             .appName(f"pages-fr-{args.jour}")
             .master("spark://spark-master:7077")
             .config("spark.eventLog.enabled", "true")
             .config("spark.eventLog.dir", "file:/work/data/spark-events")
             .getOrCreate())
    try:
        sc = spark.sparkContext
        if not sc.master.startswith("spark://"):
            raise RuntimeError("Soumettre au cluster avec --master spark://spark-master:7077")
        sc.setLogLevel("WARN")

        # Transformations paresseuses : lecture, filtrage, puis somme par titre.
        # Le cache évite de relire les gzip pour chaque question.
        articles = (sc.textFile(",".join(str(p) for p in fichiers))
                    .flatMap(lire_page)
                    .reduceByKey(add)
                    .persist(StorageLevel.MEMORY_AND_DISK))
        try:
            # Chaque action ci-dessous déclenche un job Spark.
            q1 = articles.count()
            q2 = articles.values().sum()
            q3 = articles.takeOrdered(10, key=lambda article: (-article[1], article[0]))
            q4 = (articles
                  .map(lambda article: (len(article[0].split("_")), article[1]))
                  .reduceByKey(add)
                  .collect())

            print(f"\nWikipédia FR — {args.jour} — 24 heures")
            print(f"Q1 — Pages distinctes : {q1}")
            print(f"Q2 — Vues totales : {q2}")
            print("Q3 — Les 10 articles les plus vus :")
            for rang, (titre, vues) in enumerate(q3, 1):
                print(f"  {rang:2d}. {titre}\t{vues}")
            print("Q4 — Vues totales par nombre de mots du titre :")
            for mots, vues in sorted(q4):
                print(f"  {mots} mot(s)\t{vues}")
        finally:
            articles.unpersist()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
