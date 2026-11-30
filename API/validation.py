"""Request-body validation shared by every namespace.

Each rule takes (ns, field, value) and returns the cleaned value, or aborts
the request with a 400 that names the field.
"""
import re

from flask import request

from Persistence import data_manager

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def get_json_body(ns):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        ns.abort(400, "Request body must be a JSON object")
    return data


def clean_fields(ns, data, rules, partial=False):
    """Validate `data` against `rules`. With partial=True, missing fields are skipped (for PUT)."""
    cleaned = {}
    for field, rule in rules.items():
        if field not in data:
            if partial:
                continue
            ns.abort(400, f"Missing required field: {field}")
        cleaned[field] = rule(ns, field, data[field])
    return cleaned


def text(ns, field, value):
    if not isinstance(value, str) or not value.strip():
        ns.abort(400, f"'{field}' must be a non-empty string")
    return value.strip()


def possibly_empty_text(ns, field, value):
    if not isinstance(value, str):
        ns.abort(400, f"'{field}' must be a string")
    return value.strip()


def email(ns, field, value):
    value = text(ns, field, value).lower()
    if not EMAIL_PATTERN.match(value):
        ns.abort(400, f"'{field}' must be a valid email address")
    return value


def integer(minimum=None, maximum=None):
    return _number_rule(minimum, maximum, allowed_types=(int,))


def number(minimum=None, maximum=None):
    return _number_rule(minimum, maximum, allowed_types=(int, float))


def id_list(ns, field, value):
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        ns.abort(400, f"'{field}' must be a list of id strings")
    return list(dict.fromkeys(value))


def _number_rule(minimum, maximum, allowed_types):
    def rule(ns, field, value):
        # bool is a subclass of int in Python, so True would otherwise pass as 1.
        if isinstance(value, bool) or not isinstance(value, allowed_types):
            ns.abort(400, f"'{field}' must be a number")
        if minimum is not None and value < minimum:
            ns.abort(400, f"'{field}' must be at least {minimum}")
        if maximum is not None and value > maximum:
            ns.abort(400, f"'{field}' must be at most {maximum}")
        return value
    return rule


def get_or_404(ns, entity_type, entity_id):
    entity = data_manager.get(entity_id, entity_type)
    if entity is None:
        ns.abort(404, f"{entity_type.capitalize()} not found")
    return entity


def require_reference(ns, entity_type, entity_id, field):
    """400 rather than 404: the URL is fine, a value inside the body points at nothing."""
    if data_manager.get(entity_id, entity_type) is None:
        ns.abort(400, f"'{field}' does not match any {entity_type}")
