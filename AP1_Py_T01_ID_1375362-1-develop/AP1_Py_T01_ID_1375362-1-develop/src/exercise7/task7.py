def main():
    first_line = input().split()
    n = int(first_line[0])
    m = int(first_line[1])
    field = []
    for i in range(n):
        row = input().split()
        row_numbers = []
        for s in row:
            row_numbers.append(int(s))
        field.append(row_numbers)

    max_coins = []
    for i in range(n):
        row = []
        for j in range(m):
            row.append(0)
        max_coins.append(row)

    max_coins[0][0] = field[0][0]

    for j in range(1, m):
        max_coins[0][j] = max_coins[0][j - 1] + field[0][j]

    for i in range(1, n):
        max_coins[i][0] = max_coins[i - 1][0] + field[i][0]

    for i in range(1, n):
        for j in range(1, m):
            max_coins[i][j] = max(max_coins[i - 1][j], max_coins[i][j - 1]) + field[i][j]

    print(max_coins[n - 1][m - 1])

main()