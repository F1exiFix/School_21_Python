with open('input.txt') as file:
    matrix = []
    for line in file:
        if line.strip():
            matrix.append(line.split())

n = len(matrix)
visited = []
for _ in range(n):
    visited.append([False] * n)

square_count = 0
circle_count = 0

def find_figure(start_i, start_j):
    queue = [(start_i, start_j)]
    visited[start_i][start_j] = True
    cells = []
    while queue:
        i, j = queue.pop()
        cells.append((i, j))
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ni, nj = i + di, j + dj
            if 0 <= ni < n and 0 <= nj < n:
                if matrix[ni][nj] == '1' and not visited[ni][nj]:
                    visited[ni][nj] = True
                    queue.append((ni, nj))
    return cells

for i in range(n):
    for j in range(n):
        if matrix[i][j] == '1' and not visited[i][j]:
            cells = find_figure(i, j)
            
            rows = [c[0] for c in cells]
            cols = [c[1] for c in cells]
            top, bottom = min(rows), max(rows)
            left, right = min(cols), max(cols)
            
            corners = [
                matrix[top][left],
                matrix[top][right],
                matrix[bottom][left],
                matrix[bottom][right],
            ]
            
            if all(c == '1' for c in corners):
                square_count += 1
            else:
                circle_count += 1

print(square_count, circle_count)