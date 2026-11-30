"""Database-backed storage shared by every API namespace."""
from sqlalchemy import func, inspect, select
from sqlalchemy.exc import IntegrityError

from Models import Amenity, City, Country, Place, Review, User
from Persistence.ipersistence_manager import IPersistenceManager

# NOTE: the demo is public and the free database is small, so a cap stops one
# visitor from filling it by looping POST requests.
MAX_ENTITIES_PER_TYPE = 1000

ENTITY_CLASSES = {
    "user": User,
    "country": Country,
    "city": City,
    "amenity": Amenity,
    "place": Place,
    "review": Review,
}


class StorageFullError(Exception):
    pass


class DuplicateEntityError(Exception):
    pass


class DataManager(IPersistenceManager):
    def __init__(self, session_provider):
        self._session = session_provider

    def save(self, entity):
        session = self._session()
        if not inspect(entity).persistent:
            self._ensure_capacity(type(entity))
        session.add(entity)
        self._commit(session)

    def get(self, entity_id, entity_type):
        return self._session().get(ENTITY_CLASSES[entity_type], entity_id)

    def update(self, entity):
        self.save(entity)

    def delete(self, entity_id, entity_type):
        entity = self.get(entity_id, entity_type)
        if entity is None:
            return False
        session = self._session()
        session.delete(entity)
        self._commit(session)
        return True

    def get_all(self, entity_type):
        return self.find(entity_type)

    def find(self, entity_type, **filters):
        model = ENTITY_CLASSES[entity_type]
        query = select(model).filter_by(**filters).order_by(*_stable_order(model))
        return list(self._session().scalars(query))

    def count(self, entity_type):
        query = select(func.count()).select_from(ENTITY_CLASSES[entity_type])
        return self._session().scalar(query)

    def _ensure_capacity(self, model):
        if self._session().scalar(select(func.count()).select_from(model)) >= MAX_ENTITIES_PER_TYPE:
            raise StorageFullError("The demo is at capacity. Try again later.")

    @staticmethod
    def _commit(session):
        try:
            session.commit()
        except IntegrityError as error:
            # The app checks for duplicates first; this catches two requests racing past that check.
            session.rollback()
            raise DuplicateEntityError("That record already exists") from error


def _stable_order(model):
    columns = inspect(model).columns
    return [columns["created_at"]] if "created_at" in columns else list(inspect(model).primary_key)
