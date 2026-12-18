from dataclasses import dataclass

from web.model.game_board import GameBoardModel


@dataclass
class CurrentGameModel:
    uuid: str | None
    board: GameBoardModel

    @classmethod
    def from_dict(cls, data: dict) -> "CurrentGameModel":
        if not isinstance(data, dict):
            raise TypeError("current game must be a JSON object")
        board = data.get("board")
        if board is None:
            raise ValueError("current game must contain a 'board' field")
        uuid = data.get("uuid", data.get("game_id"))
        if uuid is not None and not isinstance(uuid, str):
            raise TypeError("current game 'uuid' must be a string")
        return cls(uuid=uuid, board=GameBoardModel.from_dict(board))

    def to_dict(self) -> dict:
        return {"uuid": self.uuid, "board": self.board.to_dict()}
