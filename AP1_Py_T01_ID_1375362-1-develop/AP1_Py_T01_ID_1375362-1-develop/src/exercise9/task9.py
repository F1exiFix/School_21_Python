first_line = input().split()
n = int(first_line[0])
x = float(first_line[1])
coefficients = []
for _ in range(n + 1):
    coefficients.append(float(input()))
derivative_value = 0.0
for i in range(n):
    power = n - i
    c = coefficients[i]
    derivative_value += c * power * (x ** (power - 1))
print(f"{derivative_value:.3f}")