from flask import Blueprint, request, jsonify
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
        user_id = auth_service.sign_in(request.headers.get("Authorization"))
        if not user_id:
            return jsonify({"error": "Invalid credentials"}), 401
        return jsonify({"user_id": str(user_id)}), 200

    return bp