from flask import Blueprint, jsonify, request  # добавили request

def make_user_bp(user_service, authenticator):
    bp = Blueprint("user", __name__)

    @bp.route("/users/<uuid:user_id>", methods=["GET"])
    @authenticator.protect
    def get_user(user_id):
        u = user_service.get_by_id(user_id)
        if not u:
            return jsonify({"error": "Not found"}), 404
        return jsonify({"id": str(u.id), "login": u.login})

    @bp.route("/users/me", methods=["GET"])  # <- отступ!
    @authenticator.protect                  # <- отступ!
    def get_me():                           # <- отступ!
        u = user_service.get_by_id(request.user_id)
        if not u:
            return jsonify({"error": "Not found"}), 404
        return jsonify({"id": str(u.id), "login": u.login})

    return bp