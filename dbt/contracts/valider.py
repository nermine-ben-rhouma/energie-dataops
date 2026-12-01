"""Vérifie que les tables raw respectent leurs contrats de données."""

import os
import sys
from pathlib import Path

import duckdb
import yaml

DOSSIER = Path(__file__).resolve().parent


def verifier(con, contrat):
    """Renvoie la liste des violations d'un contrat."""
    table = contrat["table"]
    reels = {ligne[0]: ligne[1] for ligne in con.execute(f"describe {table}").fetchall()}
    erreurs = []

    def compter(condition, valeurs=None):
        requete = f"select count(*) from {table} where {condition}"
        return con.execute(requete, valeurs or []).fetchone()[0]

    for nom, regle in contrat["colonnes"].items():
        if nom not in reels:
            erreurs.append(f"colonne absente : {nom}")
            continue
        if reels[nom] != regle["type"]:
            erreurs.append(f"{nom} : type {reels[nom]}, attendu {regle['type']}")
            continue

        colonne = f'"{nom}"'
        controles = []
        if regle.get("obligatoire"):
            controles.append(("valeurs nulles", f"{colonne} is null", []))
        if "min" in regle:
            controles.append(("sous le minimum", f"{colonne} < ?", [regle["min"]]))
        if "max" in regle:
            controles.append(("au-dessus du maximum", f"{colonne} > ?", [regle["max"]]))
        if "valeurs" in regle:
            marques = ", ".join("?" for _ in regle["valeurs"])
            controles.append(
                ("valeurs non autorisées", f"{colonne} not in ({marques})", regle["valeurs"])
            )

        for libelle, condition, valeurs in controles:
            nombre = compter(condition, valeurs)
            if nombre:
                erreurs.append(f"{nom} : {nombre} {libelle}")

    if all(c in reels for c in contrat["cle"]):
        cle = ", ".join(f'"{c}"' for c in contrat["cle"])
        doublons = con.execute(
            f"select count(*) from (select {cle} from {table} "
            f"group by {cle} having count(*) > 1)"
        ).fetchone()[0]
        if doublons:
            erreurs.append(f"clé : {doublons} doublon(s)")

    return erreurs


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.getenv("DBT_RAW_PATH", "/data/energie.duckdb")
    fichiers = sorted(DOSSIER.glob("*.yml"))
    total = 0

    with duckdb.connect(base, read_only=True) as con:
        for fichier in fichiers:
            contrat = yaml.safe_load(fichier.read_text(encoding="utf-8"))
            erreurs = verifier(con, contrat)
            total += len(erreurs)
            print(f"{'ECHEC' if erreurs else 'OK'} : {contrat['source']}")
            for erreur in erreurs:
                print(f"   - {erreur}")

    print(f"{len(fichiers)} contrat(s), {total} violation(s)")
    sys.exit(1 if total or not fichiers else 0)


if __name__ == "__main__":
    main()