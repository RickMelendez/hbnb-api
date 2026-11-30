"""HBnB API entrypoint. Swagger UI is served at the root URL."""
import os
from datetime import timedelta

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_jwt_extended.exceptions import JWTExtendedException
from flask_restx import Api
from jwt.exceptions import PyJWTError

from API.amenities import amenity_ns
from API.auth import auth_ns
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
NAMESPACES = (auth_ns, user_ns, place_ns, review_ns, amenity_ns, city_ns, country_ns)
TOKEN_LIFETIME = timedelta(hours=24)
# Only used when testing=True; a real deploy must provide JWT_SECRET_KEY.
# HS256 keys shorter than 32 bytes are below the RFC 7518 minimum and easier to brute-force.
MIN_SIGNING_KEY_LENGTH = 32
TESTING_SIGNING_KEY = "insecure-signing-key-used-only-by-the-test-suite"
SWAGGER_AUTHORIZATIONS = {
    "Bearer": {
        "type": "apiKey",
        "in": "header",
        "name": "Authorization",
        "description": "Log in with POST /auth/login, then enter: Bearer <access_token>",
    },
}


def create_app(database_url=None, seed=None, testing=False):
    """Build the app. With no arguments it reads DATABASE_URL and SEED_DEMO_DATA."""
    app = Flask(__name__)
    app.config["TESTING"] = testing
    # Without this, every 404 body gets Flask-RESTX's "did you mean" route suggestions.
    app.config["RESTX_ERROR_404_HELP"] = False
    _configure_tokens(app, testing)
    _allow_browser_origins(app)

    _connect_database(database_url or os.getenv("DATABASE_URL") or LOCAL_DATABASE_URL,
                      seed if seed is not None else os.getenv("SEED_DEMO_DATA", "1") == "1")
    _register_api(app)

    @app.teardown_appcontext
    def remove_session(_error):
        db_session.remove()

    return app


def _configure_tokens(app, testing):
    signing_key = os.getenv("JWT_SECRET_KEY") or (TESTING_SIGNING_KEY if testing else None)
    if not signing_key:
        raise RuntimeError("JWT_SECRET_KEY must be set")
    if len(signing_key) < MIN_SIGNING_KEY_LENGTH:
        raise RuntimeError(f"JWT_SECRET_KEY must be at least {MIN_SIGNING_KEY_LENGTH} characters")
    app.config["JWT_SECRET_KEY"] = signing_key
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = TOKEN_LIFETIME
    JWTManager(app)


def _allow_browser_origins(app):
    origins = [origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "").split(",") if origin.strip()]
    CORS(app, origins=origins, allow_headers=["Content-Type", "Authorization"])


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
        authorizations=SWAGGER_AUTHORIZATIONS,
    )
    for namespace in NAMESPACES:
        api.add_namespace(namespace)

    @api.errorhandler(StorageFullError)
    def handle_storage_full(error):
        return {"message": str(error)}, 503

    @api.errorhandler(DuplicateEntityError)
    def handle_duplicate(error):
        return {"message": str(error)}, 409

    # Missing, malformed, and expired tokens are all "log in again", not a server error.
    @api.errorhandler(JWTExtendedException)
    @api.errorhandler(PyJWTError)
    def handle_bad_token(error):
        return {"message": f"Login required: {error}"}, 401


if __name__ == "__main__":
    # NOTE: debug stays off unless asked for. Werkzeug's debugger lets anyone
    # who sees an error page run Python on the server.
    create_app().run(
        debug=os.getenv("FLASK_DEBUG") == "1",
        port=int(os.getenv("PORT", "5000")),
    )
