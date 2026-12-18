from flask import Blueprint, request, jsonify
from web.model.auth import JwtRequest, RefreshJwtRequest
from domain.service.auth_service import SignUpRequest

def make_auth_bp(auth_service, authenticator):
    bp = Blueprint("auth", __name__)

    @bp.route("/sign-up", methods=["POST"])
    @authenticator.protect
    def sign_up():
        data = request.json
        ok = auth_service.sign_up(SignUpRequest(data["login"], data["password"]))
        return jsonify({"success": ok}), (200 if ok else 400)

    @bp.route("/sign-in", methods=["POST"])
    @authenticator.protect
    def sign_in():
        req = JwtRequest(**request.json)
        response = auth_service.sign_in(req)
        if not response:
            return jsonify({"error": "Invalid credentials"}), 401
        return jsonify(response.model_dump()), 200

    @bp.route("/refresh-access", methods=["POST"])
    @authenticator.protect
    def refresh_access():
        req = RefreshJwtRequest(**request.json)
        response = auth_service.refresh_access_token(req)
        if not response:
            return jsonify({"error": "Invalid refresh token"}), 401
        return jsonify(response.model_dump()), 200

    @bp.route("/refresh-refresh", methods=["POST"])
    @authenticator.protect
    def refresh_refresh():
        req = RefreshJwtRequest(**request.json)
        response = auth_service.refresh_refresh_token(req)
        if not response:
            return jsonify({"error": "Invalid refresh token"}), 401
        return jsonify(response.model_dump()), 200

    return bp