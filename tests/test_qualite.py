import importlib.util
from pathlib import Path

import duckdb
import yaml

from ingestion.regional_backfill import en_nombre, mois_suivant

RACINE = Path(__file__).resolve().parents[1]


def charger_module(chemin):
    spec = importlib.util.spec_from_file_location(chemin.stem, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


valider = charger_module(RACINE / "dbt" / "contracts" / "valider.py")
echantillon = charger_module(RACINE / "dbt" / "ci" / "echantillon.py")


def test_en_nombre():
    assert en_nombre("12.5") == 12.5
    assert en_nombre("ND") is None
    assert en_nombre(None) is None


def test_mois_suivant():
    assert mois_suivant(2026, 8) == (2026, 9)
    assert mois_suivant(2026, 12) == (2027, 1)


def test_contrat_detecte_les_violations():
    contrat = {
        "table": "raw.t",
        "cle": ["ville"],
        "colonnes": {
            "ville": {"type": "VARCHAR", "obligatoire": True},
            "valeur": {"type": "DOUBLE", "min": 0},
            "absente": {"type": "DOUBLE"},
        },
    }
    with duckdb.connect() as con:
        con.execute("create schema raw")
        con.execute("create table raw.t (ville varchar, valeur double)")
        con.execute("insert into raw.t values ('Paris', -1), ('Paris', -2), (null, 3)")
        erreurs = valider.verifier(con, contrat)

    assert set(erreurs) == {
        "ville : 1 valeurs nulles",
        "valeur : 2 sous le minimum",
        "colonne absente : absente",
        "clé : 1 doublon(s)",
    }


def test_echantillon_respecte_les_contrats(tmp_path):
    base = tmp_path / "ci_raw.duckdb"
    echantillon.construire(str(base))
    with duckdb.connect(str(base), read_only=True) as con:
        for fichier in (RACINE / "dbt" / "contracts").glob("*.yml"):
            contrat = yaml.safe_load(fichier.read_text(encoding="utf-8"))
            assert valider.verifier(con, contrat) == []