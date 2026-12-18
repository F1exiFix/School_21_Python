from functools import wraps
from flask import request, jsonify
from domain.service.auth_service import AuthService

class UserAuthenticator:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service
        self.public_endpoints = {"auth.sign_up", "auth.sign_in"}

    def protect(self, fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if request.endpoint in self.public_endpoints:
                return fn(*args, **kwargs)
            user_id = self.auth_service.sign_in(request.headers.get("Authorization"))
            if not user_id:
                return jsonify({"error": "Unauthorized"}), 401
            request.user_id = user_id
            return fn(*args, **kwargs)
        return wrapper