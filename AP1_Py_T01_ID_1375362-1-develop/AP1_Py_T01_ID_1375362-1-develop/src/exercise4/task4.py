def main():
    try:
        N = int(input("Введите количество строк: "))
    except ValueError:
        print("Natural number was expected")
        return

    if N <= 0:
        print("Natural number was expected")
        return

    P = []
    for i in range(N):
        row = [1] * (i + 1)
        for j in range(i + 1):
            if j != 0 and j != i:
                row[j] = P[i-1][j-1] + P[i-1][j]
        P.append(row)

    for r in P:
        print(*r)

main()