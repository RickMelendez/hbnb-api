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
from Persistence.manager import StorageFullError
from Persistence.seed import seed_demo_data

COUNTRIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "countries.json")
NAMESPACES = (user_ns, place_ns, review_ns, amenity_ns, city_ns, country_ns)


def create_app(seed=True):
    app = Flask(__name__)
    # Without this, every 404 body gets Flask-RESTX's "did you mean" route suggestions.
    app.config["RESTX_ERROR_404_HELP"] = False

    api = Api(
        app,
        version="2.0",
        title="HBnB API",
        description=(
            "A rental-listing backend inspired by Airbnb: users, places, reviews, "
            "amenities, cities, and countries. Data lives in memory and resets on "
            "every deploy, so feel free to create, edit, and delete anything."
        ),
        doc="/",
    )
    for namespace in NAMESPACES:
        api.add_namespace(namespace)

    @api.errorhandler(StorageFullError)
    def handle_storage_full(error):
        return {"message": str(error)}, 503

    data_manager.reset()
    data_manager.load_countries(COUNTRIES_FILE)
    if seed:
        seed_demo_data(data_manager)
    return app


app = create_app(seed=os.getenv("SEED_DEMO_DATA", "1") == "1")

if __name__ == "__main__":
    # NOTE: debug stays off unless asked for. Werkzeug's debugger lets anyone
    # who sees an error page run Python on the server.
    app.run(
        debug=os.getenv("FLASK_DEBUG") == "1",
        port=int(os.getenv("PORT", "5000")),
    )
