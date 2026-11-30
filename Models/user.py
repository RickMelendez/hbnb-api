from werkzeug.security import generate_password_hash

from .base_model import BaseModel


class User(BaseModel):
    def __init__(self, email, first_name, last_name, password):
        super().__init__()
        self.email = email
        self.first_name = first_name
        self.last_name = last_name
        # NOTE: only the hash is kept, so a password can never leak through the API.
        self.password_hash = generate_password_hash(password)
