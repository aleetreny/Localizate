"""Build the Worker's static lookup from Madrid's Direcciones vigentes CSV."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "workers" / "opportunity-geocode" / "assets"


def last_word(street: str) -> str:
    folded = unicodedata.normalize("NFD", street.lower().replace("ñ", "~"))
    return re.findall(r"[a-z0-9ñ]+", "".join(c for c in folded if not unicodedata.combining(c)).replace("~", "ñ"))[-1]


def build(source: Path, output: Path) -> None:
    project = Transformer.from_crs(25830, 4326, always_xy=True)
    roads = {}
    with source.open(encoding="cp1252", newline="") as file:
        for row in csv.DictReader(file, delimiter=";"):
            if row["CLASE_APP"] != "NUMERO":
                continue
            suffix = row["CALIFICADOR"].strip().lower()
            if not re.fullmatch("[a-zñ]?", suffix):
                continue  # Exclude ramps and the atypical second numeric qualifier.
            number = str(int(row["NUMERO"])) + suffix
            x, y = (float(row[k].replace(",", ".")) for k in ("UTMX_ETRS", "UTMY_ETRS"))
            lng, lat = project.transform(x, y, errcheck=True)
            if not (-3.95 < lng < -3.48 and 40.28 < lat < 40.68):
                raise ValueError(f"Check coordinates of address {row['COD_NDP']}")
            road = roads.setdefault(row["COD_VIA"], [
                row["VIA_CLASE"].strip().capitalize(), row["VIA_PAR"].strip().lower(),
                row["VIA_NOMBRE_ACENTOS"].strip().title(), {},
            ])
            if number in road[3]:
                raise ValueError(f"Duplicate address {row['COD_NDP']}")
            road[3][number] = [round(lat, 7), round(lng, 7), int(row["COD_POSTAL"])]
    count = sum(len(road[3]) for road in roads.values())
    if count < 200_000:
        raise ValueError("Incomplete street directory")
    buckets = [{} for _ in range(32)]
    for code in sorted(roads):
        road = roads[code]
        word = last_word(road[2])
        buckets[sum(map(ord, word)) % len(buckets)].setdefault(word, []).append(road)
    output.mkdir(parents=True, exist_ok=True)
    for i, bucket in enumerate(buckets):
        (output / f"{i:02d}.json").write_text(
            json.dumps(bucket, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8"
        )
    print(f"{count:,} addresses on {len(roads):,} roads. Source SHA-256 {hashlib.sha256(source.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    build(args.csv, args.out)
