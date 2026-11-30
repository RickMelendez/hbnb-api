from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.permissions import current_user_id, get_changeable_or_404, login_required, require_owner
from Models.limits import LONG_TEXT_LENGTH
from Models.review import Review
from Persistence import data_manager

review_ns = Namespace("reviews", description="Guest reviews of places")

review_input = review_ns.model("ReviewInput", {
    "rating": fields.Integer(required=True, min=1, max=5, example=5),
    "comment": fields.String(required=True, example="Great stay, would book again."),
})
review_update = review_ns.model("ReviewUpdate", {
    "rating": fields.Integer(min=1, max=5, example=4),
    "comment": fields.String(example="Updated after a second visit."),
})
# Public name of a person, embedded in reviews and places so clients skip a lookup.
person_summary = review_ns.model("PersonSummary", {
    "id": fields.String,
    "first_name": fields.String,
    "last_name": fields.String,
})
review_output = review_ns.model("Review", {
    "id": fields.String(readonly=True),
    "place_id": fields.String,
    "user_id": fields.String,
    "rating": fields.Integer,
    "comment": fields.String,
    "author": fields.Nested(person_summary, attribute="user"),
    "created_at": fields.DateTime(readonly=True),
    "updated_at": fields.DateTime(readonly=True),
})

REVIEW_RULES = {"rating": v.integer(1, 5), "comment": v.text(LONG_TEXT_LENGTH)}


def create_review(ns, place, data):
    """Shared by POST /places/<id>/reviews, which owns the place lookup."""
    cleaned = v.clean_fields(ns, data, REVIEW_RULES)
    author_id = current_user_id()
    if author_id == place.host_id:
        ns.abort(400, "Hosts cannot review their own place")
    review = Review(place_id=place.id, user_id=author_id, **cleaned)
    data_manager.save(review)
    return review


@review_ns.route("/")
class ReviewList(Resource):
    @review_ns.marshal_list_with(review_output)
    def get(self):
        """List every review"""
        return data_manager.get_all("review")


@review_ns.route("/<string:review_id>")
@review_ns.response(404, "Review not found")
class ReviewItem(Resource):
    @review_ns.marshal_with(review_output)
    def get(self, review_id):
        """Get one review"""
        return v.get_or_404(review_ns, "review", review_id)

    @login_required(review_ns)
    @review_ns.expect(review_update)
    @review_ns.marshal_with(review_output)
    def put(self, review_id):
        """Change your review's rating or comment"""
        review = _get_own_review(review_id)
        body = v.get_json_body(review_ns)
        review.update(v.clean_fields(review_ns, body, REVIEW_RULES, partial=True))
        data_manager.update(review)
        return review

    @login_required(review_ns)
    @review_ns.response(204, "Review deleted")
    def delete(self, review_id):
        """Delete your review"""
        _get_own_review(review_id)
        data_manager.delete(review_id, "review")
        return "", 204


def _get_own_review(review_id):
    review = get_changeable_or_404(review_ns, "review", review_id)
    require_owner(review_ns, review.user_id, "change reviews you wrote")
    return review
