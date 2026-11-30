"""In-memory storage shared by every API namespace.

shortcut: data lives in process memory and resets on every restart; swap in
SQLite or Postgres behind IPersistenceManager once data has to survive deploys.
"""
import json

from Models.country import Country
from Persistence.ipersistence_manager import IPersistenceManager

# NOTE: the public demo keeps everything in memory, so a cap stops one visitor
# from filling the server's RAM by looping POST requests.
MAX_ENTITIES_PER_TYPE = 1000


class StorageFullError(Exception):
    pass


class DataManager(IPersistenceManager):
    def __init__(self):
        self._store = {}

    def reset(self):
        self._store = {}

    def load_countries(self, path):
        with open(path, encoding="utf-8") as countries_file:
            for row in json.load(countries_file):
                country = Country(code=row["code"].upper(), name=row["name"])
                self._bucket("country")[country.id] = country

    def save(self, entity):
        bucket = self._bucket(_type_of(entity))
        if entity.id not in bucket and len(bucket) >= MAX_ENTITIES_PER_TYPE:
            raise StorageFullError(
                "Demo storage is full. It resets on the next deploy.")
        bucket[entity.id] = entity

    def get(self, entity_id, entity_type):
        return self._bucket(entity_type).get(entity_id)

    def update(self, entity):
        self.save(entity)

    def delete(self, entity_id, entity_type):
        return self._bucket(entity_type).pop(entity_id, None) is not None

    def get_all(self, entity_type):
        return list(self._bucket(entity_type).values())

    def find(self, entity_type, **filters):
        return [
            entity for entity in self.get_all(entity_type)
            if all(getattr(entity, key) == value for key, value in filters.items())
        ]

    def _bucket(self, entity_type):
        return self._store.setdefault(entity_type, {})


def _type_of(entity):
    return type(entity).__name__.lower()
