"""Column sizes, shared by the models and the request validation that guards them."""
NAME_LENGTH = 100
TITLE_LENGTH = 200
ADDRESS_LENGTH = 300
EMAIL_LENGTH = 254
LONG_TEXT_LENGTH = 2000
# Hashing cost grows with input size, so very long passwords are refused up front.
PASSWORD_LENGTH = 128
COUNTRY_CODE_LENGTH = 2
MAX_COUNT = 1000
