from dataclasses import dataclass
import uuid
from domain.model.field import Field
from domain.model.state import GameState
from datetime import datetime

@dataclass
class Game:
    id: uuid.UUID
    field: Field
    state: GameState
    player_x: uuid.UUID | None
    player_o: uuid.UUID | None
    vs_computer: bool
    created_at: datetime