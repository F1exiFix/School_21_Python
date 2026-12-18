from datasource.repository.user_repository import UserRepository
from datasource.repository.game_repository import GameRepository
from domain.service.user_service import UserService
from domain.service.auth_service import AuthService
from domain.service.game_service import GameService
from domain.service.jwt_provider import JwtProvider
from web.module.user_authenticator import UserAuthenticator

class Container:
    def __init__(self):
        self.user_repository = UserRepository()
        self.game_repository = GameRepository()
        self.jwt_provider = JwtProvider()
        self.user_service = UserService(self.user_repository)
        self.auth_service = AuthService(self.user_service, self.jwt_provider)
        self.game_service = GameService(self.game_repository)
        self.authenticator = UserAuthenticator(self.jwt_provider)
        
container = Container()