from domain.model.field import Field

WIN_LINES = [(0,0,1,0,2,0),(0,1,1,1,2,1),(0,2,1,2,2,2),
             (0,0,0,1,0,2),(1,0,1,1,1,2),(2,0,2,1,2,2),
             (0,0,1,1,2,2),(0,2,1,1,2,0)]

def winner(cells):
    for a,b,c,d,e,f in WIN_LINES:
        if cells[a][b] != 0 and cells[a][b] == cells[c][d] == cells[e][f]:
            return cells[a][b]
    return 0

def full(cells):
    return all(cells[i][j] != 0 for i in range(3) for j in range(3))

def minimax(cells, is_max):
    w = winner(cells)
    if w == 1: return 1
    if w == 2: return -1
    if full(cells): return 0
    best = -2 if is_max else 2
    for i in range(3):
        for j in range(3):
            if cells[i][j] == 0:
                cells[i][j] = 1 if is_max else 2
                score = minimax(cells, not is_max)
                cells[i][j] = 0
                best = max(best, score) if is_max else min(best, score)
    return best

def best_move(field: Field, computer_symbol: int) -> Field:
    best_score, move = -2, None
    for i in range(3):
        for j in range(3):
            if field.cells[i][j] == 0:
                field.cells[i][j] = computer_symbol
                score = minimax(field.cells, False)
                field.cells[i][j] = 0
                if score > best_score:
                    best_score, move = score, (i, j)
    if move:
        field.cells[move[0]][move[1]] = computer_symbol
    return field