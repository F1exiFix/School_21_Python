import uuid
from domain.service.user_service import UserService
from domain.service.jwt_provider import JwtProvider
from web.model.auth import JwtRequest, JwtResponse, RefreshJwtRequest

class SignUpRequest:
    def __init__(self, login: str, password: str):
        self.login = login
        self.password = password

class AuthService:
    def __init__(self, user_service: UserService, jwt_provider: JwtProvider):
        self.user_service = user_service
        self.jwt_provider = jwt_provider

    def sign_up(self, req: SignUpRequest) -> bool:
        return self.user_service.register(req.login, req.password)

    def sign_in(self, req: JwtRequest) -> JwtResponse | None:
        user_id = self.user_service.authenticate(req.login, req.password)
        if not user_id:
            return None
        return JwtResponse(
            type="Bearer",
            accessToken=self.jwt_provider.generate_access_token(user_id),
            refreshToken=self.jwt_provider.generate_refresh_token(user_id),
        )

    def refresh_access_token(self, req: RefreshJwtRequest) -> JwtResponse | None:
        if not self.jwt_provider.validate_refresh_token(req.refreshToken):
            return None
        user_id = self.jwt_provider.get_uuid(req.refreshToken)
        if not user_id:
            return None
        return JwtResponse(
            type="Bearer",
            accessToken=self.jwt_provider.generate_access_token(user_id),
            refreshToken=req.refreshToken,
        )

    def refresh_refresh_token(self, req: RefreshJwtRequest) -> JwtResponse | None:
        if not self.jwt_provider.validate_refresh_token(req.refreshToken):
            return None
        user_id = self.jwt_provider.get_uuid(req.refreshToken)
        if not user_id:
            return None
        return JwtResponse(
            type="Bearer",
            accessToken=self.jwt_provider.generate_access_token(user_id),
            refreshToken=self.jwt_provider.generate_refresh_token(user_id),
        )