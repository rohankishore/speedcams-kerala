#!/usr/bin/env python3
"""Import a government camera list CSV into data/cameras.geojson.

Usage: python scripts/import_govt_csv.py data/raw/tvm_govt_list.csv

Expected columns: official_id,district,name,lat,lon,system_type,notes
Safe to re-run: rows whose official_id already exists are skipped.
New rows get status "unverified" until someone confirms them on the ground.
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEOJSON = ROOT / "data" / "cameras.geojson"

DISTRICT_CODES = {
    "Thiruvananthapuram": "TVM", "Kollam": "KLM", "Pathanamthitta": "PTA",
    "Alappuzha": "ALP", "Kottayam": "KTM", "Idukki": "IDK", "Ernakulam": "EKM",
    "Thrissur": "TSR", "Palakkad": "PKD", "Malappuram": "MLP",
    "Kozhikode": "KKD", "Wayanad": "WYD", "Kannur": "KNR", "Kasaragod": "KSD",
}


def main(csv_path):
    fc = json.loads(GEOJSON.read_text(encoding="utf-8"))
    feats = fc["features"]
    known = {f["properties"].get("official_id") for f in feats}
    counters = {}
    for f in feats:
        code = f["properties"]["id"].split("-")[1]
        counters[code] = max(counters.get(code, 0), int(f["properties"]["id"].split("-")[2]))

    added = 0
    skipped = 0
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["official_id"] in known:
                continue
            # Scope is AI cameras only for now. Other systems (PVDS = parking,
            # SVDS = speed) stay in the raw CSV but are not imported.
            if row.get("system_type", "AI Camera").strip() != "AI Camera":
                skipped += 1
                continue
            code = DISTRICT_CODES[row["district"].strip()]
            counters[code] = counters.get(code, 0) + 1
            props = {
                "id": f"KL-{code}-{counters[code]:04d}",
                "official_id": row["official_id"].strip(),
                "name": row["name"].strip(),
                "type": "ai_enforcement",
                "district": row["district"].strip(),
                "status": "unverified",
                "source": "govt_list",
                "last_verified": date.today().isoformat(),
            }
            if row.get("notes", "").strip():
                props["notes"] = row["notes"].strip()
            feats.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [round(float(row["lon"]), 7), round(float(row["lat"]), 7)],
                },
                "properties": props,
            })
            added += 1

    GEOJSON.write_text(json.dumps(fc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Added {added} cameras, skipped {skipped} non-AI rows, {len(feats)} total")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
