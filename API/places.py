from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.permissions import current_user_id, get_changeable_or_404, login_required, require_owner
from API.reviews import create_review, person_summary, review_input, review_output
from Models.limits import ADDRESS_LENGTH, LONG_TEXT_LENGTH, MAX_COUNT, TITLE_LENGTH
from Models.place import Place
from Persistence import data_manager

place_ns = Namespace("places", description="Rental listings")

place_fields = {
    "name": fields.String(required=True, example="Beachfront Studio"),
    "description": fields.String(required=True, example="Steps from the sand."),
    "address": fields.String(required=True, example="5 Calle Marina"),
    "city_id": fields.String(required=True, description="Must match an existing city"),
    "latitude": fields.Float(required=True, min=-90, max=90, example=18.47),
    "longitude": fields.Float(required=True, min=-180, max=180, example=-66.11),
    "number_of_rooms": fields.Integer(required=True, min=0, example=1),
    "number_of_bathrooms": fields.Integer(required=True, min=0, example=1),
    "price_per_night": fields.Float(required=True, min=0, example=99.0),
    "max_guests": fields.Integer(required=True, min=1, example=2),
    "amenity_ids": fields.List(fields.String, description="Ids of existing amenities"),
}
place_input = place_ns.model("PlaceInput", place_fields)
place_output = place_ns.model("Place", {
    "id": fields.String(readonly=True),
    **place_fields,
    "host_id": fields.String(readonly=True, description="The user who created the place"),
    "host": fields.Nested(person_summary),
    "city": fields.Nested(place_ns.model("CitySummary", {"id": fields.String, "name": fields.String})),
    "country": fields.Nested(
        place_ns.model("CountrySummary", {"code": fields.String, "name": fields.String}),
        attribute="city.country"),
    "amenities": fields.List(fields.Nested(
        place_ns.model("AmenitySummary", {"id": fields.String, "name": fields.String}))),
    "created_at": fields.DateTime(readonly=True),
    "updated_at": fields.DateTime(readonly=True),
})

REQUIRED_RULES = {
    "name": v.text(TITLE_LENGTH),
    "description": v.possibly_empty_text(LONG_TEXT_LENGTH),
    "address": v.text(ADDRESS_LENGTH),
    "city_id": v.text(ADDRESS_LENGTH),
    "latitude": v.number(-90, 90),
    "longitude": v.number(-180, 180),
    "number_of_rooms": v.integer(0, MAX_COUNT),
    "number_of_bathrooms": v.integer(0, MAX_COUNT),
    "price_per_night": v.number(minimum=0),
    "max_guests": v.integer(1, MAX_COUNT),
}
OPTIONAL_RULES = {"amenity_ids": v.id_list}


def _clean(data, partial):
    cleaned = v.clean_fields(place_ns, data, REQUIRED_RULES, partial=partial)
    cleaned.update(v.clean_fields(place_ns, data, OPTIONAL_RULES, partial=True))
    if "city_id" in cleaned:
        v.require_reference(place_ns, "city", cleaned["city_id"], "city_id")
    if "amenity_ids" in cleaned:
        cleaned["amenities"] = [_get_amenity(amenity_id) for amenity_id in cleaned.pop("amenity_ids")]
    return cleaned


def _get_amenity(amenity_id):
    v.require_reference(place_ns, "amenity", amenity_id, "amenity_ids")
    return data_manager.get(amenity_id, "amenity")


@place_ns.route("/")
class PlaceList(Resource):
    @place_ns.marshal_list_with(place_output)
    def get(self):
        """List every place"""
        return data_manager.get_all("place")

    @login_required(place_ns)
    @place_ns.expect(place_input)
    @place_ns.marshal_with(place_output, code=201)
    def post(self):
        """Create a place hosted by the logged-in user"""
        place = Place(host_id=current_user_id(), **_clean(v.get_json_body(place_ns), partial=False))
        data_manager.save(place)
        return place, 201


@place_ns.route("/<string:place_id>")
@place_ns.response(404, "Place not found")
class PlaceItem(Resource):
    @place_ns.marshal_with(place_output)
    def get(self, place_id):
        """Get one place"""
        return v.get_or_404(place_ns, "place", place_id)

    @login_required(place_ns)
    @place_ns.expect(place_input)
    @place_ns.marshal_with(place_output)
    def put(self, place_id):
        """Update any of your place's fields"""
        place = _get_own_place(place_id)
        place.update(_clean(v.get_json_body(place_ns), partial=True))
        data_manager.update(place)
        return place

    @login_required(place_ns)
    @place_ns.response(204, "Place and its reviews deleted")
    def delete(self, place_id):
        """Delete your place and its reviews"""
        _get_own_place(place_id)
        data_manager.delete(place_id, "place")
        return "", 204


def _get_own_place(place_id):
    place = get_changeable_or_404(place_ns, "place", place_id)
    require_owner(place_ns, place.host_id, "change places you host")
    return place


@place_ns.route("/<string:place_id>/reviews")
@place_ns.response(404, "Place not found")
class PlaceReviews(Resource):
    @place_ns.marshal_list_with(review_output)
    def get(self, place_id):
        """List a place's reviews"""
        v.get_or_404(place_ns, "place", place_id)
        return data_manager.find("review", place_id=place_id)

    @login_required(place_ns)
    @place_ns.expect(review_input)
    @place_ns.marshal_with(review_output, code=201)
    def post(self, place_id):
        """Review a place as the logged-in user (hosts cannot review their own)"""
        place = v.get_or_404(place_ns, "place", place_id)
        return create_review(place_ns, place, v.get_json_body(place_ns)), 201
