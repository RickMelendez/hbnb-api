from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.places import delete_place_and_reviews
from API.reviews import review_output
from Models.user import User
from Persistence import data_manager

user_ns = Namespace("users", description="Guests and hosts")

user_update = user_ns.model("UserUpdate", {
    "email": fields.String(example="ana@example.com"),
    "first_name": fields.String(example="Ana"),
    "last_name": fields.String(example="Rivera"),
})
user_input = user_ns.inherit("UserInput", user_update, {
    "password": fields.String(required=True, example="change-me-please"),
})
user_output = user_ns.model("User", {
    "id": fields.String(readonly=True),
    "email": fields.String,
    "first_name": fields.String,
    "last_name": fields.String,
    "created_at": fields.DateTime(readonly=True),
    "updated_at": fields.DateTime(readonly=True),
})

PROFILE_RULES = {"email": v.email, "first_name": v.text, "last_name": v.text}
CREATE_RULES = {**PROFILE_RULES, "password": v.text}


def _ensure_email_available(email, current_id=None):
    for user in data_manager.find("user", email=email):
        if user.id != current_id:
            user_ns.abort(409, "Email already registered")


@user_ns.route("/")
class UserList(Resource):
    @user_ns.marshal_list_with(user_output)
    def get(self):
        """List every user"""
        return data_manager.get_all("user")

    @user_ns.expect(user_input)
    @user_ns.marshal_with(user_output, code=201)
    @user_ns.response(409, "Email already registered")
    def post(self):
        """Create a user"""
        cleaned = v.clean_fields(user_ns, v.get_json_body(user_ns), CREATE_RULES)
        _ensure_email_available(cleaned["email"])
        user = User(**cleaned)
        data_manager.save(user)
        return user, 201


@user_ns.route("/<string:user_id>")
@user_ns.response(404, "User not found")
class UserItem(Resource):
    @user_ns.marshal_with(user_output)
    def get(self, user_id):
        """Get one user"""
        return v.get_or_404(user_ns, "user", user_id)

    @user_ns.expect(user_update)
    @user_ns.marshal_with(user_output)
    def put(self, user_id):
        """Update a user's name or email"""
        user = v.get_or_404(user_ns, "user", user_id)
        cleaned = v.clean_fields(user_ns, v.get_json_body(user_ns), PROFILE_RULES, partial=True)
        if "email" in cleaned:
            _ensure_email_available(cleaned["email"], current_id=user.id)
        user.update(cleaned)
        data_manager.update(user)
        return user

    @user_ns.response(204, "User, their places, and their reviews deleted")
    def delete(self, user_id):
        """Delete a user along with the places they host and reviews they wrote"""
        v.get_or_404(user_ns, "user", user_id)
        for place in data_manager.find("place", host_id=user_id):
            delete_place_and_reviews(place.id)
        for review in data_manager.find("review", user_id=user_id):
            data_manager.delete(review.id, "review")
        data_manager.delete(user_id, "user")
        return "", 204


@user_ns.route("/<string:user_id>/reviews")
@user_ns.response(404, "User not found")
class UserReviews(Resource):
    @user_ns.marshal_list_with(review_output)
    def get(self, user_id):
        """List the reviews a user has written"""
        v.get_or_404(user_ns, "user", user_id)
        return data_manager.find("review", user_id=user_id)
