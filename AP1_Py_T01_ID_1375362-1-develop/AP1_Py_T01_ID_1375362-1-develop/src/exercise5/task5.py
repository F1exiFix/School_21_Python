DIGITS = "0123456789"

s = input()

i = 0
sign = 1
if i < len(s) and s[i] in "+-":
    if s[i] == '-':
        sign = -1
    i += 1

int_part = ""
while i < len(s) and s[i] in DIGITS:
    int_part += s[i]
    i += 1

frac_part = ""
if i < len(s) and s[i] == '.':
    i += 1
    while i < len(s) and s[i] in DIGITS:
        frac_part += s[i]
        i += 1

if i != len(s) or not (int_part or frac_part):
    print("Error")
else:
    mantissa = 0
    for ch in int_part + frac_part:
        mantissa = mantissa * 10 + (ord(ch) - 48)
    value = mantissa / 10 ** len(frac_part)
    print(f"{sign * value * 2:.3f}")