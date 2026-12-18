from domain.model.game_board import (
    BOARD_SIZE,
    CROSS,
    EMPTY,
    NOUGHT,
    PLAYERS,
    GameBoard,
)
from domain.service.errors import InvalidGameError


def other_player(player: int) -> int:
    return NOUGHT if player == CROSS else CROSS


class BoardValidator:
    def validate_shape(self, board: GameBoard) -> None:
        if len(board.matrix) != BOARD_SIZE:
            raise InvalidGameError(
                f"game board must be {BOARD_SIZE}x{BOARD_SIZE} matrix"
            )
        for row in board.matrix:
            if len(row) != BOARD_SIZE:
                raise InvalidGameError(
                    f"game board must be {BOARD_SIZE}x{BOARD_SIZE} matrix"
                )
            for cell in row:
                if cell not in (EMPTY,) + PLAYERS:
                    raise InvalidGameError(
                        "game board cells must be 0 (empty), 1 (cross) or 2 (nought)"
                    )

    def validate_move(self, previous: GameBoard | None, current: GameBoard) -> None:
        self.validate_shape(current)

        if previous is None:
            self.__validate_first_move(current)
            return

        if previous.winner() is not None or previous.is_filled():
            raise InvalidGameError("game is already finished, no moves allowed")

        altered = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                before = previous.cell(row, col)
                after = current.cell(row, col)
                if before != EMPTY and before != after:
                    raise InvalidGameError(
                        f"previous moves have been altered at position ({row}, {col})"
                    )
                if before != after:
                    altered.append((row, col, after))

        if len(altered) != 1:
            raise InvalidGameError(
                f"game board must contain exactly one new move, got {len(altered)}"
            )

        row, col, value = altered[0]
        expected = self.__expected_player(previous)
        if value != expected:
            raise InvalidGameError(
                f"cell ({row}, {col}) must be filled by player {expected}, got {value}"
            )

    def __validate_first_move(self, current: GameBoard) -> None:
        if current.is_blank():
            return

        crosses = current.count(CROSS)
        noughts = current.count(NOUGHT)
        if crosses != 1 or noughts != 0:
            raise InvalidGameError(
                "first move of a new game must put a single cross on an empty board"
            )

    def __expected_player(self, board: GameBoard) -> int:
        crosses = board.count(CROSS)
        noughts = board.count(NOUGHT)
        if crosses == noughts:
            return CROSS
        if crosses == noughts + 1:
            return NOUGHT
        raise InvalidGameError("game board has an inconsistent number of moves")
