"""Database-backed storage shared by every API namespace."""
from sqlalchemy import func, inspect, select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from Models import Amenity, City, Country, Place, Review, User
from Persistence.ipersistence_manager import IPersistenceManager

# NOTE: the demo is public and the free database is small. Past this many rows,
# saving a new one evicts the oldest non-sample row of that type, so a script
# looping POST requests can't fill the table or lock everyone else out.
# shortcut: eviction can remove a real visitor's data under a flood; add per-IP
# rate limiting if the demo ever gets real traffic.
MAX_ENTITIES_PER_TYPE = 1000

ENTITY_CLASSES = {
    "user": User,
    "country": Country,
    "city": City,
    "amenity": Amenity,
    "place": Place,
    "review": Review,
}

# Nested fields in list responses would otherwise cost one query per row.
EAGER_LOADS = {
    "place": (
        selectinload(Place.host),
        selectinload(Place.city).selectinload(City.country),
        selectinload(Place.amenities),
    ),
    "review": (selectinload(Review.user),),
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
            self._make_room(type(entity))
        session.add(entity)
        self._commit(session)

    def save_all(self, entities):
        """Save several new rows in one transaction: all of them or none."""
        session = self._session()
        session.add_all(entities)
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
        query = (select(model).filter_by(**filters).order_by(*_stable_order(model))
                 .options(*EAGER_LOADS.get(entity_type, ())))
        return list(self._session().scalars(query))

    def count(self, entity_type):
        query = select(func.count()).select_from(ENTITY_CLASSES[entity_type])
        return self._session().scalar(query)

    def _make_room(self, model):
        session = self._session()
        if session.scalar(select(func.count()).select_from(model)) < MAX_ENTITIES_PER_TYPE:
            return
        oldest = session.scalars(
            select(model).where(model.is_seed.is_(False)).order_by(model.created_at).limit(1)).first()
        if oldest is None:
            raise StorageFullError("The demo is at capacity. Try again later.")
        session.delete(oldest)
        session.flush()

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
