from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.cities import city_output
from Persistence import data_manager

country_ns = Namespace("countries", description="Read-only list of supported countries")

country_output = country_ns.model("Country", {
    "code": fields.String(example="PR"),
    "name": fields.String(example="Puerto Rico"),
})


@country_ns.route("/")
class CountryList(Resource):
    @country_ns.marshal_list_with(country_output)
    def get(self):
        """List every supported country"""
        return data_manager.get_all("country")


@country_ns.route("/<string:country_code>")
@country_ns.response(404, "Country not found")
class CountryItem(Resource):
    @country_ns.marshal_with(country_output)
    def get(self, country_code):
        """Get a country by its ISO code"""
        return v.get_or_404(country_ns, "country", country_code.upper())


@country_ns.route("/<string:country_code>/cities")
@country_ns.response(404, "Country not found")
class CountryCities(Resource):
    @country_ns.marshal_list_with(city_output)
    def get(self, country_code):
        """List the cities in a country"""
        country = v.get_or_404(country_ns, "country", country_code.upper())
        return data_manager.find("city", country_code=country.code)
