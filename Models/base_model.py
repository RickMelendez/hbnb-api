"""Fields and behavior shared by every stored entity."""
import uuid
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc)


class BaseModel:
    def __init__(self):
        self.id = str(uuid.uuid4())
        self.created_at = utc_now()
        self.updated_at = utc_now()

    def update(self, data):
        for key, value in data.items():
            setattr(self, key, value)
        self.updated_at = utc_now()
