#!/usr/bin/env python3
"""Validate data/cameras.geojson against the schema and basic sanity rules."""
import json
import math
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "cameras.geojson"
SCHEMA = ROOT / "schema" / "camera.schema.json"

# Rough bounding box around Kerala
LAT_MIN, LAT_MAX = 8.1, 12.9
LON_MIN, LON_MAX = 74.8, 77.5
DUP_METERS = 30


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def main():
    fc = json.loads(DATA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    errors = []
    seen_ids = set()
    seen_official = set()
    points = []

    for i, feat in enumerate(fc.get("features", [])):
        label = feat.get("properties", {}).get("id", f"#{i}")
        for e in validator.iter_errors(feat):
            errors.append(f"{label}: {e.message}")
        props = feat.get("properties", {})
        if props.get("id") in seen_ids:
            errors.append(f"{label}: duplicate id")
        seen_ids.add(props.get("id"))
        oid = props.get("official_id")
        if oid:
            if oid in seen_official:
                errors.append(f"{label}: duplicate official_id {oid}")
            seen_official.add(oid)
        try:
            lon, lat = feat["geometry"]["coordinates"]
        except (KeyError, ValueError, TypeError):
            continue
        if not (LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX):
            errors.append(f"{label}: coordinates outside Kerala bounds")
        for other_id, olat, olon, obearing in points:
            # Only flag when both bearings are known and equal. Cameras on the
            # same pole facing opposite ways are separate, so unknown bearings
            # are not treated as duplicates.
            b = props.get("bearing")
            if (
                b is not None
                and b == obearing
                and haversine(lat, lon, olat, olon) < DUP_METERS
            ):
                errors.append(f"{label}: within {DUP_METERS} m of {other_id} with same bearing")
        points.append((label, lat, lon, props.get("bearing")))

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found")
        sys.exit(1)
    print(f"OK: {len(points)} cameras valid")


if __name__ == "__main__":
    main()
