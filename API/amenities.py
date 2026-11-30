from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.permissions import get_changeable_or_404, login_required
from Models.amenity import Amenity
from Models.limits import NAME_LENGTH
from Persistence import data_manager

amenity_ns = Namespace("amenities", description="Features a place can offer")

amenity_input = amenity_ns.model("AmenityInput", {
    "name": fields.String(required=True, example="Hot tub"),
})
amenity_output = amenity_ns.model("Amenity", {
    "id": fields.String(readonly=True),
    "name": fields.String,
    "created_at": fields.DateTime(readonly=True),
    "updated_at": fields.DateTime(readonly=True),
})

RULES = {"name": v.text(NAME_LENGTH)}


def _ensure_name_available(name, current_id=None):
    for amenity in data_manager.get_all("amenity"):
        if amenity.name.lower() == name.lower() and amenity.id != current_id:
            amenity_ns.abort(409, f"Amenity '{name}' already exists")


@amenity_ns.route("/")
class AmenityList(Resource):
    @amenity_ns.marshal_list_with(amenity_output)
    def get(self):
        """List every amenity"""
        return data_manager.get_all("amenity")

    @login_required(amenity_ns)
    @amenity_ns.expect(amenity_input)
    @amenity_ns.marshal_with(amenity_output, code=201)
    @amenity_ns.response(409, "Amenity already exists")
    def post(self):
        """Create an amenity"""
        cleaned = v.clean_fields(amenity_ns, v.get_json_body(amenity_ns), RULES)
        _ensure_name_available(cleaned["name"])
        amenity = Amenity(**cleaned)
        data_manager.save(amenity)
        return amenity, 201


@amenity_ns.route("/<string:amenity_id>")
@amenity_ns.response(404, "Amenity not found")
class AmenityItem(Resource):
    @amenity_ns.marshal_with(amenity_output)
    def get(self, amenity_id):
        """Get one amenity"""
        return v.get_or_404(amenity_ns, "amenity", amenity_id)

    @login_required(amenity_ns)
    @amenity_ns.expect(amenity_input)
    @amenity_ns.marshal_with(amenity_output)
    def put(self, amenity_id):
        """Rename an amenity"""
        amenity = get_changeable_or_404(amenity_ns, "amenity", amenity_id)
        cleaned = v.clean_fields(amenity_ns, v.get_json_body(amenity_ns), RULES)
        _ensure_name_available(cleaned["name"], current_id=amenity.id)
        amenity.update(cleaned)
        data_manager.update(amenity)
        return amenity

    @login_required(amenity_ns)
    @amenity_ns.response(204, "Amenity deleted")
    def delete(self, amenity_id):
        """Delete an amenity and remove it from every place"""
        get_changeable_or_404(amenity_ns, "amenity", amenity_id)
        data_manager.delete(amenity_id, "amenity")
        return "", 204
