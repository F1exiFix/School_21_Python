from domain.model.game_board import EMPTY, GameBoard
from domain.service.board_validator import other_player


class MinimaxAlgorithm:
    def is_finished(self, board: GameBoard) -> bool:
        return board.winner() is not None or board.is_filled()

    def best_move(self, board: GameBoard, player: int) -> tuple[int, int] | None:
        opponent = other_player(player)
        best: tuple[int, int] | None = None
        best_score: int | None = None

        for row in range(board.size):
            for col in range(board.size):
                if board.cell(row, col) != EMPTY:
                    continue
                board.set_cell(row, col, player)
                score = self.__minimax(board, opponent, player, 1, -100, 100)
                board.set_cell(row, col, EMPTY)
                if best_score is None or score > best_score:
                    best_score = score
                    best = (row, col)

        return best

    def __minimax(
        self,
        board: GameBoard,
        turn: int,
        ai_player: int,
        depth: int,
        alpha: int,
        beta: int,
    ) -> int:
        winner = board.winner()
        if winner == ai_player:
            return 10 - depth
        if winner is not None:
            return depth - 10
        if board.is_filled():
            return 0

        maximizing = turn == ai_player
        best = -100 if maximizing else 100

        for row in range(board.size):
            for col in range(board.size):
                if board.cell(row, col) != EMPTY:
                    continue
                board.set_cell(row, col, turn)
                score = self.__minimax(
                    board, other_player(turn), ai_player, depth + 1, alpha, beta
                )
                board.set_cell(row, col, EMPTY)

                if maximizing:
                    best = max(best, score)
                    alpha = max(alpha, score)
                else:
                    best = min(best, score)
                    beta = min(beta, score)
                if beta <= alpha:
                    break
            else:
                continue
            break

        return best
