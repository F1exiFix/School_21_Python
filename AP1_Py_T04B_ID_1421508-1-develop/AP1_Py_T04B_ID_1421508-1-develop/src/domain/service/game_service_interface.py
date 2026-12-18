from abc import ABC, abstractmethod
import uuid
from domain.model.field import Field
from domain.model.game import Game

class GameServiceInterface(ABC):
    @abstractmethod
    def next_move(self, game: Game) -> Field: ...

    @abstractmethod
    def validate_field(self, old: Field, new: Field) -> bool: ...

    @abstractmethod
    def check_finish(self, game: Game) -> Game: ...