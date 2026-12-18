import threading
from typing import Self

from datasource.model.current_game import CurrentGameModel


class GameStorage:
    __instance: Self | None = None
    __instance_lock = threading.Lock()
    __data: dict[str, CurrentGameModel]
    __lock: threading.RLock

    def __new__(cls) -> Self:
        with cls.__instance_lock:
            instance = cls.__instance
            if instance is None:
                instance = super().__new__(cls)
                instance.__data = {}
                instance.__lock = threading.RLock()
                cls.__instance = instance
        return instance

    def put(self, game: CurrentGameModel) -> None:
        with self.__lock:
            self.__data[game.id] = game

    def find(self, game_id: str) -> CurrentGameModel | None:
        with self.__lock:
            return self.__data.get(game_id)

    def remove(self, game_id: str) -> None:
        with self.__lock:
            self.__data.pop(game_id, None)

    def clear(self) -> None:
        with self.__lock:
            self.__data.clear()

    @classmethod
    def reset_instance(cls) -> None:
        with cls.__instance_lock:
            cls.__instance = None
