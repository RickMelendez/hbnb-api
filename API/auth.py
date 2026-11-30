from flask_jwt_extended import create_access_token
from flask_restx import Namespace, Resource, fields

from API import validation as v
from API.permissions import current_user_id, login_required
from API.users import user_private_output
from Models.limits import PASSWORD_LENGTH
from Persistence import data_manager

auth_ns = Namespace("auth", description="Log in, then use the token on writes")

login_input = auth_ns.model("LoginInput", {
    "email": fields.String(required=True, example="ana@example.com"),
    "password": fields.String(required=True, example="change-me-please"),
})
token_output = auth_ns.model("AccessToken", {
    "access_token": fields.String(description="Send as: Authorization: Bearer <token>"),
})

LOGIN_RULES = {"email": v.email, "password": v.text(PASSWORD_LENGTH)}
INVALID_LOGIN_MESSAGE = "Invalid email or password"


@auth_ns.route("/login")
class Login(Resource):
    @auth_ns.expect(login_input)
    @auth_ns.marshal_with(token_output)
    @auth_ns.response(401, INVALID_LOGIN_MESSAGE)
    def post(self):
        """Exchange email and password for an access token"""
        credentials = v.clean_fields(auth_ns, v.get_json_body(auth_ns), LOGIN_RULES)
        matches = data_manager.find("user", email=credentials["email"])
        # One message for both cases, so the response doesn't reveal which emails exist.
        if not matches or not matches[0].check_password(credentials["password"]):
            auth_ns.abort(401, INVALID_LOGIN_MESSAGE)
        return {"access_token": create_access_token(identity=matches[0].id)}


@auth_ns.route("/me")
class CurrentUser(Resource):
    @login_required(auth_ns)
    @auth_ns.marshal_with(user_private_output)
    def get(self):
        """Get the logged-in user's own profile"""
        return v.get_or_404(auth_ns, "user", current_user_id())
