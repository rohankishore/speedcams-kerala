#!/usr/bin/env python3
"""Mark cameras as verified in data/cameras.geojson.

  python scripts/verify.py list [--district Kollam] [--limit 20]
  python scripts/verify.py set KL-TVM-0001 --status active [--bearing 180] [--road "NH 66"] [--note "text"]
  python scripts/verify.py walk [--district Kollam]     # interactive, one camera at a time

Verifying sets last_verified to today. Run scripts/validate.py afterwards.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "cameras.geojson"
STATUSES = ("active", "removed", "unverified")


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def save(fc):
    DATA.write_text(json.dumps(fc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def map_link(feat):
    lon, lat = feat["geometry"]["coordinates"]
    return f"https://www.google.com/maps?q={lat},{lon}"


def pending(fc, district=None):
    for f in fc["features"]:
        p = f["properties"]
        if p["status"] == "unverified" and (not district or p["district"].lower() == district.lower()):
            yield f


def apply(feat, status, bearing=None, road=None, note=None):
    p = feat["properties"]
    p["status"] = status
    if bearing is not None:
        if not 0 <= bearing <= 359:
            sys.exit("bearing must be 0-359")
        p["bearing"] = bearing
    if road:
        p["road"] = road
    if note:
        p["notes"] = f"{p['notes']}; {note}" if p.get("notes") else note
    p["last_verified"] = date.today().isoformat()


def cmd_list(args):
    fc = load()
    shown = 0
    for f in pending(fc, args.district):
        p = f["properties"]
        print(f"{p['id']}  {p['district']:<18} {p['name']}")
        shown += 1
        if shown >= args.limit:
            break
    total = sum(1 for _ in pending(fc, args.district))
    print(f"\n{total} unverified" + (f" in {args.district}" if args.district else ""))


def cmd_set(args):
    fc = load()
    feat = next((f for f in fc["features"] if f["properties"]["id"] == args.id), None)
    if not feat:
        sys.exit(f"No camera with id {args.id}")
    apply(feat, args.status, args.bearing, args.road, args.note)
    save(fc)
    print(f"Updated {args.id}: {args.status}")


def cmd_walk(args):
    fc = load()
    todo = list(pending(fc, args.district))
    print(f"{len(todo)} to go. a=active  r=removed  s=skip  q=quit\n")
    for i, feat in enumerate(todo, 1):
        p = feat["properties"]
        print(f"[{i}/{len(todo)}] {p['id']}  {p['name']} ({p['district']})\n  {map_link(feat)}")
        while True:
            choice = input("> ").strip().lower()
            if choice in ("a", "r", "s", "q"):
                break
        if choice == "q":
            break
        if choice == "s":
            continue
        bearing = None
        if choice == "a":
            raw = input("  bearing 0-359 (enter to skip): ").strip()
            bearing = int(raw) if raw.isdigit() else None
        note = input("  note (enter to skip): ").strip() or None
        apply(feat, "active" if choice == "a" else "removed", bearing, note=note)
        save(fc)  # save after each answer so Ctrl-C loses nothing
    print("Done. Run python scripts/validate.py")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("list")
    s.add_argument("--district")
    s.add_argument("--limit", type=int, default=20)
    s.set_defaults(fn=cmd_list)

    s = sub.add_parser("set")
    s.add_argument("id")
    s.add_argument("--status", choices=STATUSES, required=True)
    s.add_argument("--bearing", type=int)
    s.add_argument("--road")
    s.add_argument("--note")
    s.set_defaults(fn=cmd_set)

    s = sub.add_parser("walk")
    s.add_argument("--district")
    s.set_defaults(fn=cmd_walk)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()