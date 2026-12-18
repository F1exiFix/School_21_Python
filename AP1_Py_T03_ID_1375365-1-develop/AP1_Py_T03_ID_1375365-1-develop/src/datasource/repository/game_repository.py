from uuid import UUID

from datasource.mapper.game_mapper import GameMapper
from datasource.storage.game_storage import GameStorage
from domain.model.current_game import CurrentGame


class GameRepository:
    def __init__(self, storage: GameStorage):
        self.__storage = storage
        self.__mapper = GameMapper()

    def save(self, game: CurrentGame) -> None:
        self.__storage.put(self.__mapper.to_datasource_game(game))

    def get(self, game_id: UUID) -> CurrentGame | None:
        stored = self.__storage.find(str(game_id))
        if stored is None:
            return None
        return self.__mapper.to_domain_game(stored)

    def exists(self, game_id: UUID) -> bool:
        return self.__storage.find(str(game_id)) is not None
