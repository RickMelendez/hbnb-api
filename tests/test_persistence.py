import pytest

from app import create_app
from Models.user import User
from Persistence import data_manager
from Persistence.database import to_sqlalchemy_url
from Persistence.manager import DuplicateEntityError
from tests.conftest import HOST, log_in, register


def test_should_use_psycopg_driver_for_postgres_urls():
    expected = "postgresql+psycopg://db.example/hbnb"
    urls = ("postgres://db.example/hbnb", "postgresql://db.example/hbnb", expected)

    assert {to_sqlalchemy_url(url) for url in urls} == {expected}


def test_should_leave_sqlite_urls_unchanged():
    assert to_sqlalchemy_url("sqlite://") == "sqlite://"


def test_should_raise_duplicate_error_when_saving_a_duplicate_email(client):
    data_manager.save(User("dup@test.com", "A", "B", "pw-123456"))

    with pytest.raises(DuplicateEntityError):
        data_manager.save(User("dup@test.com", "C", "D", "pw-123456"))


def test_should_not_reseed_a_database_that_has_places(tmp_path):
    url = f"sqlite:///{tmp_path / 'restart.db'}"
    create_app(database_url=url, seed=True, testing=True)

    client = create_app(database_url=url, seed=True, testing=True).test_client()

    assert len(client.get("/places/").json) == 2


def test_should_keep_data_after_an_app_restart(tmp_path):
    url = f"sqlite:///{tmp_path / 'persist.db'}"
    first_run = create_app(database_url=url, seed=False, testing=True).test_client()
    first_run.post("/amenities/", json={"name": "Sauna"}, headers=log_in(first_run, register(first_run, HOST)))

    client = create_app(database_url=url, seed=False, testing=True).test_client()

    assert [amenity["name"] for amenity in client.get("/amenities/").json] == ["Sauna"]
