# Contributing
## Add or edit a feature in `data/cameras.geojson`.
1. Run `python scripts/validate.py`. It must pass.
2. Run `python scripts/export_csv.py` and commit the updated CSV.
3. Open a PR with the source (MVD order, news link, or survey notes).

## Rules

1. Coordinates are WGS84, `[lon, lat]` order in GeoJSON.
2. Do not copy data from Google Maps or other proprietary sources. Use your own survey, government documents, or OSM (ODbL).
3. New entries from a single unverified report should use `status: "unverified"`.
4. Scope is AI enforcement cameras only for now (type `ai_enforcement`).
5. Cameras within 30 m of each other with the same known bearing are treated as duplicates. Cameras with no bearing are never flagged, since two cameras on one pole can face opposite ways.
6. Imported government rows start as `unverified`. Change to `active` only after seeing the camera yourself or finding a second source.
7. Set `last_verified` to the date you confirmed the camera.