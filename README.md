<div align="center">

<img width="993" height="322" alt="image" src="https://github.com/user-attachments/assets/9faa3fe3-c688-490d-9b36-909da7085608" />

<h1> Speedcams Kerala </h1>
 
An open source dataset of AI camera locations in Kerala, India.
</div>
 
## What is this project?
This is an open source dataset of AI enforcement cameras around Kerala, started by me ([@rohankishore](https://github.com/rohankishore)) and open to contributions from people across the state. The aim is to build a more aware driving culture across God's Own Country, and to help drivers know where enforcement happens.
 
## What's in the dataset?
- 675 AI cameras across all 14 districts, imported from a government list of Safe Kerala (MVD / Keltron) camera locations.
- Every imported camera is marked `unverified` until someone confirms it on the ground or from a second source.
- For now only AI cameras are included. They mainly check for helmets, seatbelts, phone use and triple riding. More types of enforcement may be added later.
 
Files: [`data/cameras.geojson`](data/cameras.geojson) (master) and [`data/cameras.csv`](data/cameras.csv) (generated).
 
## What's the future scope?
A navigation app that runs in the background while you travel and alerts you 2-3 minutes before you reach an AI camera. Dataset first, app later.
 
## Layout
 
```
data/cameras.geojson         master dataset (source of truth)
data/cameras.csv             generated export, do not edit by hand
data/raw/                    government lists as received
schema/camera.schema.json    JSON Schema for one camera
scripts/import_govt_csv.py   imports a raw CSV into cameras.geojson
scripts/validate.py          checks schema, duplicates, coordinate bounds
scripts/export_csv.py        builds cameras.csv from cameras.geojson
CONTRIBUTING.md              how to add or correct a camera
```
 
## Quick start
 
```bash
pip install jsonschema
python scripts/validate.py
python scripts/export_csv.py
```
 
## Fields
 
| Field | Description |
|---|---|
| id | Unique ID, format `KL-<DISTRICT CODE>-<4 digits>` |
| official_id | ID used in the government list, if any |
| name | Location name as given in the source |
| type | Currently only `ai_enforcement` |
| detects | Optional list: `helmet`, `seatbelt`, `mobile_phone`, `triple_riding`, `red_light`, `parking`, `speed` |
| bearing | Direction of enforced traffic in degrees (0-359), if known |
| road | Road name or number |
| district | Kerala district name |
| status | `active`, `removed`, `unverified` |
| source | `govt_list`, `mvd_order`, `news`, `survey`, `user_report` |
| source_url | Link to the source, if any |
| last_verified | Date in `YYYY-MM-DD` |
| notes | Free text, e.g. oddities in the source |
 
## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Corrections and ground-truth reports are the most useful thing right now.
 
## Disclaimer
This project is NOT related to the MVD or any governmental authority in Kerala. It is made for educational purposes and to promote safer driving in our state. Locations come from a public government list and community reports, so some may be wrong, moved or removed. Don't rely on this data alone, and always follow traffic rules. The author takes no responsibility for fines or any other consequences of using this data.
 
## License
- Dataset: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use it however you want, but please credit "Speedcams Kerala" and [@rohankishore](https://github.com/rohankishore).
- Code (scripts): MIT, see [LICENSE](LICENSE).
 
