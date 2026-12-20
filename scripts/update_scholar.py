"""Récupère les statistiques publiques et préserve le dernier fichier valide en cas d'échec."""
import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

PROFILE_ID = "InUPxwQAAAAJ"
OUTPUT = Path(__file__).resolve().parents[1] / "site" / "data.js"


def count(value):
    if isinstance(value, bool):
        raise ValueError("Valeur booléenne inattendue")
    if isinstance(value, str) and value.isascii() and value.isdecimal():
        value = int(value)
    if not isinstance(value, int) or value < 0 or value > 2**53 - 1:
        raise ValueError(f"Indicateur invalide : {value!r}")
    return value


def normalize(raw):
    annual = raw["annual"]
    if not isinstance(annual, dict) or not annual:
        raise ValueError("Aucune citation annuelle disponible")
    points = {}
    for year, value in annual.items():
        year = count(year)
        if not 1900 <= year <= datetime.now(timezone.utc).year:
            raise ValueError(f"Année invalide : {year}")
        if year in points:
            raise ValueError(f"Année dupliquée : {year}")
        points[year] = count(value)
    total = count(raw["citations"])
    h = count(raw["h_index"])
    i10 = count(raw["i10_index"])
    if sum(points.values()) > total or h * h > total or i10 * 10 > total:
        raise ValueError("Incohérence entre les indicateurs et les citations")
    return {
        "profile_id": PROFILE_ID,
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "citations": total,
        "h_index": h,
        "i10_index": i10,
        "annual": [{"year": y, "citations": n} for y, n in sorted(points.items())],
    }


def collect():
    from scholarly import scholarly
    author = scholarly.search_author_id(PROFILE_ID)
    author = scholarly.fill(author, sections=["basics", "indices", "counts"])
    if author.get("scholar_id") != PROFILE_ID:
        raise ValueError("Le profil reçu ne correspond pas au profil demandé")
    return {
        "citations": author["citedby"],
        "h_index": author["hindex"],
        "i10_index": author["i10index"],
        "annual": author["cites_per_year"],
    }


def save(data, output=OUTPUT):
    # Remplacement atomique : une interruption ne tronque pas le fichier précédent.
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, path = tempfile.mkstemp(dir=output.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("window.SCHOLAR_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n")
        os.replace(path, output)
    finally:
        if os.path.exists(path):
            os.unlink(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manual", type=Path, help="Fichier JSON de valeurs relevées manuellement")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    try:
        raw = json.loads(args.manual.read_text(encoding="utf-8")) if args.manual else collect()
        data = normalize(raw)
        save(data, args.output)
    except Exception as exc:
        print(f"Collecte impossible ({type(exc).__name__}): {exc}. Anciennes données conservées.", file=sys.stderr)
        return 1
    print(f"Collecte réussie : {len(data['annual'])} années.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
