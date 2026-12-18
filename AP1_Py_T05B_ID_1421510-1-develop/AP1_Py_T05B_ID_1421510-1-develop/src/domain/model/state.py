from enum import Enum
from dataclasses import dataclass
import uuid

class GameStateType(Enum):
    WAITING = "waiting"
    MOVE = "move"
    DRAW = "draw"
    WIN = "win"

@dataclass
class GameState:
    type: GameStateType
    current_player: uuid.UUID | None = None
    winner: uuid.UUID | None = None