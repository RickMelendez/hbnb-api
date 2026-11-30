# HBnB API

A REST backend for a rental-listing app inspired by Airbnb, built with Flask and Flask-RESTX. It manages users, places, reviews, amenities, cities, and countries, and documents every endpoint with interactive Swagger UI.

**Live demo:** _link added after deploy_. Open it and use **Try it out** on any endpoint. The demo starts with sample listings, and its data resets on every deploy.

> The demo runs on Render's free tier, which sleeps after 15 minutes without traffic. If the page takes up to a minute to load, the server is waking up.

## What it does

- **Users**: create, update, and delete guests and hosts. Emails are unique and case-insensitive, and passwords are stored only as hashes and never returned.
- **Places**: listings with location, capacity, price, and amenities. Every reference (host, city, amenities) is checked against existing records.
- **Reviews**: guests rate a place from 1 to 5. Hosts cannot review their own place.
- **Amenities, cities, and countries**: lookup data. Countries are read-only and loaded from `countries.json`.
- **Cascading deletes**: deleting a place removes its reviews. Deleting a user removes the places they host and the reviews they wrote. A city with places can't be deleted.

## Architecture

```
Request -> API namespace (validation, HTTP status) -> Model -> DataManager (storage)
```

| Folder | Responsibility |
|---|---|
| `API/` | One Flask-RESTX namespace per resource, plus shared request validation |
| `Models/` | Plain Python classes for each entity, sharing `BaseModel` (UUID id, timestamps) |
| `Persistence/` | `DataManager`, an in-memory store behind the `IPersistenceManager` interface, plus demo seed data |
| `tests/` | 39 pytest tests that call the API over HTTP with Flask's test client |

Storage is in memory on purpose: the demo needs no database to run. Because `DataManager` implements `IPersistenceManager`, swapping in SQLite or Postgres only means writing a new class, without touching the API layer.

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python app.py                    # Swagger UI at http://127.0.0.1:5000
pytest -q
```

Or with Docker:

```bash
docker build -t hbnb-api .
docker run -p 5000:5000 hbnb-api
```

| Environment variable | Default | Effect |
|---|---|---|
| `PORT` | `5000` | Port the server listens on |
| `SEED_DEMO_DATA` | `1` | Set to `0` to start with no sample data |
| `FLASK_DEBUG` | off | Set to `1` for local debugging only. Never enable it on a public server. |

## Credits

HBnB began as a Holberton School team project. This repo is a rewrite of the API by Ricky Melendez.
