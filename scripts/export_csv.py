#!/usr/bin/env python3
"""Generate data/cameras.csv from data/cameras.geojson."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "cameras.geojson"
OUT = ROOT / "data" / "cameras.csv"

FIELDS = [
    "id", "official_id", "name", "lat", "lon", "type", "detects", "bearing",
    "speed_limit", "road", "district", "status", "source", "source_url",
    "last_verified", "notes",
]


def main():
    fc = json.loads(SRC.read_text(encoding="utf-8"))
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for feat in fc["features"]:
            lon, lat = feat["geometry"]["coordinates"]
            row = {"lat": lat, "lon": lon, **feat["properties"]}
            if isinstance(row.get("detects"), list):
                row["detects"] = ";".join(row["detects"])
            w.writerow({k: row.get(k, "") for k in FIELDS})
    print(f"Wrote {OUT} ({len(fc['features'])} rows)")


if __name__ == "__main__":
    main()
