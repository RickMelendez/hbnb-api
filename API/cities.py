from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.permissions import get_changeable_or_404, login_required
from Models.city import City
from Models.limits import NAME_LENGTH
from Persistence import data_manager

city_ns = Namespace("cities", description="Cities that places belong to")

city_input = city_ns.model("CityInput", {
    "name": fields.String(required=True, example="Ponce"),
    "country_code": fields.String(required=True, example="PR"),
})
city_output = city_ns.model("City", {
    "id": fields.String(readonly=True),
    "name": fields.String,
    "country_code": fields.String,
    "created_at": fields.DateTime(readonly=True),
    "updated_at": fields.DateTime(readonly=True),
})

RULES = {"name": v.text(NAME_LENGTH), "country_code": v.text(NAME_LENGTH)}


def _clean(data, partial):
    cleaned = v.clean_fields(city_ns, data, RULES, partial=partial)
    if "country_code" in cleaned:
        cleaned["country_code"] = cleaned["country_code"].upper()
        v.require_reference(city_ns, "country", cleaned["country_code"], "country_code")
    return cleaned


def _ensure_name_available(name, country_code, current_id=None):
    for city in data_manager.find("city", country_code=country_code):
        if city.name.lower() == name.lower() and city.id != current_id:
            city_ns.abort(409, f"{name} already exists in {country_code}")


@city_ns.route("/")
class CityList(Resource):
    @city_ns.marshal_list_with(city_output)
    def get(self):
        """List every city"""
        return data_manager.get_all("city")

    @login_required(city_ns)
    @city_ns.expect(city_input)
    @city_ns.marshal_with(city_output, code=201)
    @city_ns.response(409, "City already exists in that country")
    def post(self):
        """Create a city"""
        cleaned = _clean(v.get_json_body(city_ns), partial=False)
        _ensure_name_available(cleaned["name"], cleaned["country_code"])
        city = City(**cleaned)
        data_manager.save(city)
        return city, 201


@city_ns.route("/<string:city_id>")
@city_ns.response(404, "City not found")
class CityItem(Resource):
    @city_ns.marshal_with(city_output)
    def get(self, city_id):
        """Get one city"""
        return v.get_or_404(city_ns, "city", city_id)

    @login_required(city_ns)
    @city_ns.expect(city_input)
    @city_ns.marshal_with(city_output)
    def put(self, city_id):
        """Rename a city or move it to another country"""
        city = get_changeable_or_404(city_ns, "city", city_id)
        cleaned = _clean(v.get_json_body(city_ns), partial=True)
        _ensure_name_available(
            cleaned.get("name", city.name),
            cleaned.get("country_code", city.country_code),
            current_id=city.id,
        )
        city.update(cleaned)
        data_manager.update(city)
        return city

    @login_required(city_ns)
    @city_ns.response(204, "City deleted")
    @city_ns.response(409, "City still has places")
    def delete(self, city_id):
        """Delete a city that has no places"""
        get_changeable_or_404(city_ns, "city", city_id)
        if data_manager.find("place", city_id=city_id):
            city_ns.abort(409, "Delete or move this city's places first")
        data_manager.delete(city_id, "city")
        return "", 204
