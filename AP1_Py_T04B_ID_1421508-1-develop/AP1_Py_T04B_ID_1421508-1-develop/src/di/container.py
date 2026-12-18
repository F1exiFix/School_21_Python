from datasource.repository.user_repository import UserRepository
from datasource.repository.game_repository import GameRepository
from domain.service.user_service import UserService
from domain.service.auth_service import AuthService
from domain.service.game_service import GameService
from web.module.user_authenticator import UserAuthenticator

class Container:
    def __init__(self):
        self.user_repository = UserRepository()
        self.game_repository = GameRepository()   # singleton через один экземпляр
        self.user_service = UserService(self.user_repository)
        self.auth_service = AuthService(self.user_service)
        self.game_service = GameService(self.game_repository)
        self.authenticator = UserAuthenticator(self.auth_service)

container = Container()