"""Exporte les tables marts dans un fichier DuckDB dédié au tableau de bord."""

import sys
from pathlib import Path

import duckdb

MARTS = ["fct_energie_horaire", "dim_region", "dim_date"]


def main(source="/data/dev.duckdb", destination="/data/metabase/energie_marts.duckdb"):
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    Path(destination).unlink(missing_ok=True)
    with duckdb.connect(destination) as con:
        con.execute("set TimeZone = 'UTC'")
        con.execute(f"attach '{source}' as src (read_only)")
        con.execute("create schema marts")
        for table in MARTS:
            con.execute(f"create table marts.{table} as select * from src.main_marts.{table}")
            n = con.execute(f"select count(*) from marts.{table}").fetchone()[0]
            print(f"marts.{table} : {n} lignes")


if __name__ == "__main__":
    main(*sys.argv[1:3])