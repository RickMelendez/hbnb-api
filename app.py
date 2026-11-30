"""HBnB API entrypoint. Swagger UI is served at the root URL."""
import os

from flask import Flask
from flask_restx import Api

from API.amenities import amenity_ns
from API.cities import city_ns
from API.countries import country_ns
from API.places import place_ns
from API.reviews import review_ns
from API.users import user_ns
from Persistence import data_manager
from Persistence.bootstrap import init_database
from Persistence.database import create_db_engine, db_session
from Persistence.manager import DuplicateEntityError, StorageFullError

COUNTRIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "countries.json")
LOCAL_DATABASE_URL = "sqlite:///hbnb-dev.db"
NAMESPACES = (user_ns, place_ns, review_ns, amenity_ns, city_ns, country_ns)


def create_app(database_url=None, seed=None, testing=False):
    """Build the app. With no arguments it reads DATABASE_URL and SEED_DEMO_DATA."""
    app = Flask(__name__)
    app.config["TESTING"] = testing
    # Without this, every 404 body gets Flask-RESTX's "did you mean" route suggestions.
    app.config["RESTX_ERROR_404_HELP"] = False

    _connect_database(database_url or os.getenv("DATABASE_URL") or LOCAL_DATABASE_URL,
                      seed if seed is not None else os.getenv("SEED_DEMO_DATA", "1") == "1")
    _register_api(app)

    @app.teardown_appcontext
    def remove_session(_error):
        db_session.remove()

    return app


def _connect_database(url, seed):
    engine = create_db_engine(url)
    db_session.remove()
    db_session.configure(bind=engine)
    init_database(engine, COUNTRIES_FILE, seed, data_manager)
    db_session.remove()


def _register_api(app):
    api = Api(
        app,
        version="2.0",
        title="HBnB API",
        description=(
            "A rental-listing backend inspired by Airbnb: users, places, reviews, "
            "amenities, cities, and countries, stored in Postgres."
        ),
        doc="/",
    )
    for namespace in NAMESPACES:
        api.add_namespace(namespace)

    @api.errorhandler(StorageFullError)
    def handle_storage_full(error):
        return {"message": str(error)}, 503

    @api.errorhandler(DuplicateEntityError)
    def handle_duplicate(error):
        return {"message": str(error)}, 409


if __name__ == "__main__":
    # NOTE: debug stays off unless asked for. Werkzeug's debugger lets anyone
    # who sees an error page run Python on the server.
    create_app().run(
        debug=os.getenv("FLASK_DEBUG") == "1",
        port=int(os.getenv("PORT", "5000")),
    )
