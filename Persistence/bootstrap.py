"""Creates the schema and loads reference and demo data on startup."""
import json
import logging

from Models import Country
from Models.base_model import Base
from Persistence.database import db_session
from Persistence.manager import DuplicateEntityError
from Persistence.seed import seed_demo_data

logger = logging.getLogger(__name__)


def init_database(engine, countries_path, seed, data_manager):
    # shortcut: create_all has no migrations; add Alembic before changing an existing column.
    Base.metadata.create_all(engine)
    if data_manager.count("country") == 0:
        _load_countries(countries_path)
    # Any sample row means seeding already ran; restarts must not try again.
    if seed and not data_manager.find("user", is_seed=True):
        _seed_unless_names_are_taken(data_manager)


def _seed_unless_names_are_taken(data_manager):
    try:
        seed_demo_data(data_manager)
    except DuplicateEntityError:
        # Visitors already created rows with the sample names; starting matters more than samples.
        logger.warning("Skipped sample data: some of its names already exist")


def _load_countries(path):
    with open(path, encoding="utf-8") as countries_file:
        rows = json.load(countries_file)
    db_session.add_all(Country(code=row["code"].upper(), name=row["name"]) for row in rows)
    db_session.commit()
