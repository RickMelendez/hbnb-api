import pytest
from sqlalchemy import event

from app import create_app
from Models.user import User
from Persistence import data_manager, manager
from Persistence.database import db_session, to_sqlalchemy_url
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


def test_should_start_when_sample_names_already_exist(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'collision.db'}"
    first_run = create_app(database_url=url, seed=False, testing=True).test_client()
    first_run.post("/amenities/", json={"name": "Wifi"}, headers=log_in(first_run, register(first_run, HOST)))

    client = create_app(database_url=url, seed=True, testing=True).test_client()

    assert client.get("/places/").status_code == 200


def test_should_start_when_an_older_deploy_left_part_of_the_sample_data(tmp_path):
    url = f"sqlite:///{tmp_path / 'partial.db'}"
    create_app(database_url=url, seed=False, testing=True)
    leftover = User("grace.hopper@hbnb.test", "Grace", "Hopper", "pw-123456")
    leftover.is_seed = True
    data_manager.save(leftover)

    client = create_app(database_url=url, seed=True, testing=True).test_client()

    assert client.get("/places/").status_code == 200


def test_should_evict_the_oldest_row_when_a_table_is_full(client, host_headers, monkeypatch):
    monkeypatch.setattr(manager, "MAX_ENTITIES_PER_TYPE", 2)
    for name in ("Sauna", "Pool", "Gym"):
        client.post("/amenities/", json={"name": name}, headers=host_headers)

    names = [amenity["name"] for amenity in client.get("/amenities/").json]

    assert names == ["Pool", "Gym"]


def test_should_list_places_in_a_fixed_number_of_queries(seeded_client):
    statements = []
    event.listen(db_session.get_bind(), "before_cursor_execute", lambda *args: statements.append(args[2]))

    seeded_client.get("/places/")

    assert len(statements) <= 5
