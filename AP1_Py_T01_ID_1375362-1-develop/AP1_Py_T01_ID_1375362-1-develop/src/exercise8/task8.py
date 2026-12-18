n = int(input())
unique = []
for i in range(n):
    num = int(input())
    if num not in unique:
        unique.append(num)
print(len(unique))