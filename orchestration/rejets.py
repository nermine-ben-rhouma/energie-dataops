"""Reporte les rejets de la quarantaine dbt dans le journal de surveillance."""

import sqlite3
import sys
from contextlib import closing
from datetime import date
from pathlib import Path

# Permet d'importer le dossier orchestration/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import duckdb

from orchestration.metriques import BASE, enregistrer

SOURCES = ["eco2mix_regional", "eco2mix_national", "meteo_horaire"]


def deja_journalises(source):
    """Nombre de rejets déjà écrits dans le journal pour une source."""
    if not BASE.exists():
        return 0
    with closing(sqlite3.connect(BASE)) as con:
        return con.execute(
            "SELECT COALESCE(SUM(lignes_rejetees), 0) FROM runs "
            "WHERE statut = 'qualite' AND source = ?",
            (source,),
        ).fetchone()[0]


def reporter(base_dbt="/data/dev.duckdb"):
    with duckdb.connect(base_dbt, read_only=True) as con:
        totaux = dict(
            con.execute(
                "select source, count(*) "
                "from main_quarantine.qua_mesures_rejetees group by source"
            ).fetchall()
        )

    for source in SOURCES:
        total = totaux.get(source, 0)
        nouveaux = max(total - deja_journalises(source), 0)
        if nouveaux:
            enregistrer(
                source,
                date.today().isoformat(),
                "qualite",
                None,
                lignes_rejetees=nouveaux,
            )
        print(f"{source} : {nouveaux} nouveau(x) rejet(s), {total} au total")


if __name__ == "__main__":
    reporter(*sys.argv[1:2])