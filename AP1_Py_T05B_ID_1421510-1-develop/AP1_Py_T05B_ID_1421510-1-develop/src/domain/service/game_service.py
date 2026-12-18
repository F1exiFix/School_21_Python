import uuid
from domain.model.field import Field
from domain.model.game import Game
from domain.model.state import GameState, GameStateType
from domain.service.game_service_interface import GameServiceInterface
from domain.service.minimax import best_move, winner, full
from datasource.repository.game_repository import GameRepository

class GameService(GameServiceInterface):
    def __init__(self, repo: GameRepository):
        self.repo = repo

    def next_move(self, game: Game) -> Field:
        symbol = 1 if game.player_x else 2  # компьютер за "O"
        return best_move(game.field.copy(), 2)
    
    def get_top_players(self, n: int) -> list[dict]:
        return self.repo.get_top_players(n)  
    
    def validate_field(self, old: Field, new: Field) -> bool:
        changes = 0
        for i in range(3):
            for j in range(3):
                if old.cells[i][j] != new.cells[i][j]:
                    if old.cells[i][j] != 0:
                        return False
                    changes += 1
        return changes == 1
    
    def get_finished_games(self, user_id: uuid.UUID) -> list[Game]:
      return self.repo.find_finished_by_user(user_id)

    def check_finish(self, game: Game) -> Game:
        w = winner(game.field.cells)
        if w == 1:
            game.state = GameState(GameStateType.WIN, winner=game.player_x)
        elif w == 2:
            game.state = GameState(GameStateType.WIN, winner=game.player_o)
        elif full(game.field.cells):
            game.state = GameState(GameStateType.DRAW)
        return game