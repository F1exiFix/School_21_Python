from domain.model.game import Game
from domain.model.field import Field
from domain.model.state import GameState, GameStateType
from web.model.game import GameModel, FieldModel

def to_web(g: Game) -> dict:
    return {
        "id": str(g.id),
        "field": {"cells": [row[:] for row in g.field.cells]},
        "state_type": g.state.type.value,
        "current_player": str(g.state.current_player) if g.state.current_player else None,
        "winner": str(g.state.winner) if g.state.winner else None,
        "player_x": str(g.player_x) if g.player_x else None,
        "player_o": str(g.player_o) if g.player_o else None,
        "vs_computer": g.vs_computer,
        "created_at": g.created_at.isoformat() if g.created_at else None,
    }