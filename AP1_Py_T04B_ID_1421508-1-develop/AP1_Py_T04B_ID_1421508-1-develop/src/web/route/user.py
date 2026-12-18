from flask import Blueprint, jsonify

def make_user_bp(user_service, authenticator):
    bp = Blueprint("user", __name__)

    @bp.route("/users/<uuid:user_id>", methods=["GET"])
    @authenticator.protect
    def get_user(user_id):
        u = user_service.get_by_id(user_id)
        if not u:
            return jsonify({"error": "Not found"}), 404
        return jsonify({"id": str(u.id), "login": u.login})

    return bp