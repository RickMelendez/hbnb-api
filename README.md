# HBnB API

A REST backend for a rental-listing app inspired by Airbnb, built with Flask, Flask-RESTX, SQLAlchemy, and Postgres. It manages users, places, reviews, amenities, cities, and countries, uses JWT login for every write, and documents each endpoint with interactive Swagger UI.

**Live API (Swagger):** [hbnb-api.onrender.com](https://hbnb-api.onrender.com). **Web app:** [hbnb-web.vercel.app](https://hbnb-web.vercel.app) ([source](https://github.com/RickMelendez/hbnb-web)).

> The API runs on Render's free tier, which sleeps after 15 minutes without traffic. If the first request takes up to a minute, the server is waking up.

## What it does

- **Accounts**: register with `POST /users/`, then log in with `POST /auth/login` to get a token that lasts 24 hours. Passwords are stored only as salted hashes, and emails are returned only to their owner.
- **Places**: listings with location, capacity, price, and amenities. The logged-in user becomes the host, and only the host can change or delete a place.
- **Reviews**: guests rate a place from 1 to 5. The author comes from the token, hosts can't review their own place, and only the author can change a review.
- **Amenities, cities, and countries**: lookup data. Countries are read-only and loaded from `countries.json`.
- **Data integrity**: foreign keys and cascades in the database. Deleting a place removes its reviews. Deleting a user removes the places they host and the reviews they wrote. A city with places can't be deleted.
- **A demo that stays intact**: the sample listings can't be edited or deleted, and each table is capped so the free database can't be flooded.

## Try it in Swagger

1. Open the live API and expand **users** → `POST /users/` → **Try it out**. Register any email and a password.
2. Under **auth**, use `POST /auth/login` with the same email and password. Copy the `access_token`.
3. Click **Authorize** at the top and enter `Bearer <access_token>`.
4. Locked endpoints, like `POST /places/{place_id}/reviews`, now work as you.

## Architecture

```
Request -> API namespace (auth, validation, HTTP status) -> Model -> DataManager -> Postgres
```

| Folder | Responsibility |
|---|---|
| `API/` | One Flask-RESTX namespace per resource, shared request validation, and permission checks |
| `Models/` | SQLAlchemy models for each entity, sharing `BaseModel` (UUID id, timestamps, sample-data flag) |
| `Persistence/` | `DataManager` behind the `IPersistenceManager` interface, the database engine and session, schema setup, and sample data |
| `tests/` | 67 pytest tests that call the API over HTTP with Flask's test client, against an in-memory SQLite database |

The API layer only talks to `DataManager`. When storage moved from memory to Postgres, the namespaces kept the same calls.

## Run it locally

Without `DATABASE_URL`, the app uses a local SQLite file, so you don't need Postgres to try it.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
export JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(48))")
python app.py                    # Swagger UI at http://127.0.0.1:5000
pytest -q
```

Or with Docker:

```bash
docker build -t hbnb-api .
docker run -p 5000:5000 -e JWT_SECRET_KEY=<at least 32 characters> hbnb-api
```

| Environment variable | Default | Effect |
|---|---|---|
| `DATABASE_URL` | local SQLite file | Postgres connection string, for example from Neon |
| `JWT_SECRET_KEY` | none (required) | Signs login tokens. At least 32 characters; the app refuses to start without it. |
| `ALLOWED_ORIGINS` | none | Comma-separated browser origins allowed to call the API |
| `SEED_DEMO_DATA` | `1` | Set to `0` to skip the sample listings on an empty database |
| `PORT` | `5000` | Port the server listens on |
| `FLASK_DEBUG` | off | Set to `1` for local debugging only. Never enable it on a public server. |

See `.env.example` for a template.

## Credits

HBnB began as a Holberton School team project. This repo is a rewrite of the API by Ricky Melendez.
