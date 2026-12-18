from datasource.repository.game_repository import GameRepository
from datasource.service.game_service_impl import GameServiceImpl
from datasource.storage.game_storage import GameStorage
from domain.service.game_service import GameService


class Container:
    def __init__(self) -> None:
        self.__storage: GameStorage | None = None
        self.__repository: GameRepository | None = None
        self.__service: GameService | None = None

    @property
    def storage(self) -> GameStorage:
        if self.__storage is None:
            self.__storage = GameStorage()
        return self.__storage

    @property
    def repository(self) -> GameRepository:
        if self.__repository is None:
            self.__repository = GameRepository(self.storage)
        return self.__repository

    @property
    def service(self) -> GameService:
        if self.__service is None:
            self.__service = GameServiceImpl(self.repository)
        return self.__service
