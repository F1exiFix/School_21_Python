import base64
import uuid
from domain.service.user_service import UserService

class SignUpRequest:
    def __init__(self, login: str, password: str):
        self.login = login
        self.password = password

class AuthService:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def sign_up(self, req: SignUpRequest) -> bool:
        return self.user_service.register(req.login, req.password)

    def sign_in(self, auth_header: str | None) -> uuid.UUID | None:
        if not auth_header or not auth_header.startswith("Basic "):
            return None
        try:
            decoded = base64.b64decode(auth_header[6:]).decode("utf-8")
            login, password = decoded.split(":", 1)
        except Exception:
            return None
        return self.user_service.authenticate(login, password)