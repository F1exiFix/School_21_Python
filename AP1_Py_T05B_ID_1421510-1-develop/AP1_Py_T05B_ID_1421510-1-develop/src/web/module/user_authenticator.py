from functools import wraps
from flask import request, jsonify
from domain.service.jwt_provider import JwtProvider

class UserAuthenticator:
    def __init__(self, jwt_provider: JwtProvider):
        self.jwt_provider = jwt_provider
        self.public_endpoints = {"auth.sign_up", "auth.sign_in", "auth.refresh_access"}

    def protect(self, fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if request.endpoint in self.public_endpoints:
                return fn(*args, **kwargs)
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "Unauthorized"}), 401
            token = auth_header[7:]
            if not self.jwt_provider.validate_access_token(token):
                return jsonify({"error": "Unauthorized"}), 401
            user_id = self.jwt_provider.get_uuid(token)
            if not user_id:
                return jsonify({"error": "Unauthorized"}), 401
            request.user_id = user_id
            return fn(*args, **kwargs)
        return wrapper