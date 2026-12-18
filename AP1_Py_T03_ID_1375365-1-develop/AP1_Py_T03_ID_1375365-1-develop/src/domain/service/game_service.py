from abc import ABC, abstractmethod

from domain.model.current_game import CurrentGame


class GameService(ABC):
    @abstractmethod
    def next_move(self, game: CurrentGame) -> CurrentGame:
        """Return the current game with the computer's move applied."""

    @abstractmethod
    def validate(self, game: CurrentGame) -> None:
        """Check that the previous moves of the current game were not altered."""

    @abstractmethod
    def is_finished(self, game: CurrentGame) -> bool:
        """Check whether the current game has ended."""
