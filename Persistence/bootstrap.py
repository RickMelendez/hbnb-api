"""Creates the schema and loads reference and demo data on startup."""
import json

from Models import Country
from Persistence.database import Base, db_session
from Persistence.seed import seed_demo_data


def init_database(engine, countries_path, seed, data_manager):
    # shortcut: create_all has no migrations; add Alembic before changing an existing column.
    Base.metadata.create_all(engine)
    if data_manager.count("country") == 0:
        _load_countries(countries_path)
    # Checking for places keeps a restart from seeding the same listings twice.
    if seed and data_manager.count("place") == 0:
        seed_demo_data(data_manager)


def _load_countries(path):
    with open(path, encoding="utf-8") as countries_file:
        rows = json.load(countries_file)
    db_session.add_all(Country(code=row["code"].upper(), name=row["name"]) for row in rows)
    db_session.commit()
