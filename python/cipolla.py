import random
def power(x, y, p):
    res = 1
    x = x % p
    while y > 0:
        if y & 1:
            res = (res * x) % p
        y = y >> 1
        x = (x * x) % p
    return res

def legendre(a, p):
    return power(a, (p - 1) // 2, p)

def cipolla(n, p):
    if power(n, (p - 1) // 2, p) != 1:
        return "No solution"
    while True:
        a = random.randint(0, p - 1)
        t = (a * a - n) % p
        if power(t, (p - 1) // 2, p) == p - 1:
            break
    q = p - 1
    s = 0
    while q % 2 == 0:
        q //= 2
        s += 1
    w = power(a, q, p)
    x = (a + 1) // 2
    r = s
    while True:
        c = power(x, 2, p)
        c = (c - t + p) % p
        for i in range(r):
            c = power(c, 2, p)
        if c == 0:
            return x
        if c == 1:
            return "No solution"
        x = (x * w) % p
        w = power(w, 2, p)
        r = i

print(cipolla(10, 13))  