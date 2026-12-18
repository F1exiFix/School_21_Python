import uuid
from datasource.model.game import GameModel
from domain.model.game import Game
from domain.model.field import Field
from domain.model.state import GameState, GameStateType

def to_domain(m: GameModel) -> Game:
    return Game(
        id=m.id,
        created_at=m.created_at,
        field=Field([row[:] for row in m.field]),
        state=GameState(
            type=GameStateType(m.state_type),
            current_player=uuid.UUID(m.current_player) if m.current_player else None,
            winner=uuid.UUID(m.winner) if m.winner else None,
        ),
        player_x=uuid.UUID(m.player_x) if m.player_x else None,
        player_o=uuid.UUID(m.player_o) if m.player_o else None,
        vs_computer=m.vs_computer,
    )

def to_model(g: Game) -> GameModel:
    return GameModel(
        id=g.id,
        created_at=g.created_at,
        field=[row[:] for row in g.field.cells],
        state_type=g.state.type.value,
        current_player=str(g.state.current_player) if g.state.current_player else None,
        winner=str(g.state.winner) if g.state.winner else None,
        player_x=str(g.player_x) if g.player_x else None,
        player_o=str(g.player_o) if g.player_o else None,
        vs_computer=g.vs_computer,
    )