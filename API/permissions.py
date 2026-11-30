"""Who may change what: login, ownership, and the protected sample data."""
from flask_jwt_extended import get_jwt_identity, jwt_required

from API import validation as v


def login_required(ns):
    """Require a Bearer token and show the lock icon for it in Swagger."""
    def decorate(method):
        documented = ns.doc(security="Bearer")(ns.response(401, "Login required")(method))
        return jwt_required()(documented)
    return decorate


def current_user_id():
    return get_jwt_identity()


def require_owner(ns, owner_id, action):
    if owner_id != current_user_id():
        ns.abort(403, f"You can only {action}")


def forbid_seed_change(ns, entity):
    # Sample rows are what a first-time visitor sees, so nobody can edit them away.
    if entity.is_seed:
        ns.abort(403, "Sample data can't be changed")


def get_changeable_or_404(ns, entity_type, entity_id):
    entity = v.get_or_404(ns, entity_type, entity_id)
    forbid_seed_change(ns, entity)
    return entity
