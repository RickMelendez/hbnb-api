from flask_restx import Namespace, Resource, fields

from API import validation as v
from Models.review import Review
from Persistence import data_manager

review_ns = Namespace("reviews", description="Guest reviews of places")

review_input = review_ns.model("ReviewInput", {
    "user_id": fields.String(required=True, description="Guest writing the review"),
    "rating": fields.Integer(required=True, min=1, max=5, example=5),
    "comment": fields.String(required=True, example="Great stay, would book again."),
})
review_update = review_ns.model("ReviewUpdate", {
    "rating": fields.Integer(min=1, max=5, example=4),
    "comment": fields.String(example="Updated after a second visit."),
})
review_output = review_ns.model("Review", {
    "id": fields.String(readonly=True),
    "place_id": fields.String,
    "user_id": fields.String,
    "rating": fields.Integer,
    "comment": fields.String,
    "created_at": fields.DateTime(readonly=True),
    "updated_at": fields.DateTime(readonly=True),
})

CREATE_RULES = {"user_id": v.text, "rating": v.integer(1, 5), "comment": v.text}
UPDATE_RULES = {"rating": v.integer(1, 5), "comment": v.text}


def create_review(ns, place, data):
    """Shared by POST /places/<id>/reviews, which owns the place lookup."""
    cleaned = v.clean_fields(ns, data, CREATE_RULES)
    v.require_reference(ns, "user", cleaned["user_id"], "user_id")
    if cleaned["user_id"] == place.host_id:
        ns.abort(400, "Hosts cannot review their own place")
    review = Review(place_id=place.id, **cleaned)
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

    @review_ns.expect(review_update)
    @review_ns.marshal_with(review_output)
    def put(self, review_id):
        """Change a review's rating or comment"""
        review = v.get_or_404(review_ns, "review", review_id)
        body = v.get_json_body(review_ns)
        review.update(v.clean_fields(review_ns, body, UPDATE_RULES, partial=True))
        data_manager.update(review)
        return review

    @review_ns.response(204, "Review deleted")
    def delete(self, review_id):
        """Delete a review"""
        v.get_or_404(review_ns, "review", review_id)
        data_manager.delete(review_id, "review")
        return "", 204
