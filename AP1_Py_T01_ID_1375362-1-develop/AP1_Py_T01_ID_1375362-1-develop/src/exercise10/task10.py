def solve():
    try:
        first_line = input().split()
        if len(first_line) != 2:
            print("Error")
            return
            
        n = int(first_line[0])
        required_time = int(first_line[1])

        if n <= 0 or required_time <= 0:
            print("Error")
            return

        by_year = {}

        for _ in range(n):
            line = input().split()
            if len(line) != 3:
                print("Error")
                return

            year = int(line[0])
            price = int(line[1])
            time = int(line[2])

            if year <= 0 or price <= 0 or time <= 0:
                print("Error")
                return

            if year not in by_year:
                by_year[year] = []
            by_year[year].append((price, time))

    except (ValueError, IndexError, EOFError):
        print("Error")
        return

    min_total_price = float('inf')

    for year, devices in by_year.items():
        num_devices = len(devices)
        if num_devices < 2:
            continue

        for i in range(num_devices):
            for j in range(i + 1, num_devices):
                price1, time1 = devices[i]
                price2, time2 = devices[j]

                if time1 + time2 == required_time:
                    current_price = price1 + price2
                    if current_price < min_total_price:
                        min_total_price = current_price

    print(min_total_price)

if __name__ == "__main__":
    solve()
