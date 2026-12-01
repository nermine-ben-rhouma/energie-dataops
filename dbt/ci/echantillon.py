"""Exporte un échantillon des tables raw et reconstruit une base à partir de lui.

python ci/echantillon.py exporter
python ci/echantillon.py construire /data/ci_raw.duckdb
"""

import sys
from pathlib import Path

import duckdb

DOSSIER = Path(__file__).resolve().parent / "echantillon"
SOURCE = "/data/energie.duckdb"
TABLES = ["eco2mix_regional", "eco2mix_national", "meteo_horaire"]

FIN_REGIONAL = "(select max(date_heure) from raw.eco2mix_regional)"
FIN_NATIONAL = "(select max(date_heure) from raw.eco2mix_national)"

# 3 jours ; la météo couvre la même période que le régional
FILTRES = {
    "eco2mix_regional": f"date_heure > {FIN_REGIONAL} - interval 3 day",
    "eco2mix_national": f"date_heure > {FIN_NATIONAL} - interval 3 day",
    "meteo_horaire": (
        f"heure > {FIN_REGIONAL} - interval 3 day and heure <= {FIN_REGIONAL}"
    ),
}


def exporter():
    DOSSIER.mkdir(exist_ok=True)
    with duckdb.connect(SOURCE, read_only=True) as con:
        con.execute("set TimeZone = 'UTC'")
        for table in TABLES:
            fichier = (DOSSIER / f"{table}.parquet").as_posix()
            requete = f"select * from raw.{table} where {FILTRES[table]}"
            con.execute(f"copy ({requete}) to '{fichier}' (format parquet)")
            nombre = con.execute(f"select count(*) from '{fichier}'").fetchone()[0]
            print(f"{table} : {nombre} lignes exportées")


def construire(destination):
    Path(destination).unlink(missing_ok=True)
    with duckdb.connect(destination) as con:
        con.execute("set TimeZone = 'UTC'")
        con.execute("create schema raw")
        for table in TABLES:
            fichier = (DOSSIER / f"{table}.parquet").as_posix()
            con.execute(f"create table raw.{table} as select * from '{fichier}'")
            nombre = con.execute(f"select count(*) from raw.{table}").fetchone()[0]
            print(f"{table} : {nombre} lignes chargées")


if __name__ == "__main__":
    if sys.argv[1:] == ["exporter"]:
        exporter()
    elif len(sys.argv) == 3 and sys.argv[1] == "construire":
        construire(sys.argv[2])
    else:
        sys.exit(__doc__)