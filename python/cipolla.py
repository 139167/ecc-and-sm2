"""Cipolla 算法：在模奇素数 p 下求平方根。

椭圆曲线上要从 x 反解 y（满足 y² = x³ + ax + b mod p），就需要这个算法。

思路：
    先找一个 a，使得 t = a² − n 是模 p 的二次非剩余。
    于是 √t 不在 F_p 里，但一定在二次扩域 F_p(√t) = {u + v√t} 里。
    在扩域里算 (a + √t)^((p+1)/2)，虚部会消掉，实部就是 √n。

原来的版本用"逐次平方法"找根，`r = i` 那一步在循环变量上取值，遇到某些 a
会死循环不返回。本实现改用扩域快速幂，不会卡住。
"""

import random


def power(x, y, p):
    """快速幂：x^y mod p"""
    res = 1
    x %= p
    while y > 0:
        if y & 1:
            res = (res * x) % p
        y >>= 1
        x = (x * x) % p
    return res


def legendre(a, p):
    """勒让德符号：1 表示二次剩余，-1 表示非剩余，0 表示 a ≡ 0"""
    r = power(a, (p - 1) // 2, p)
    if r == p - 1:
        return -1
    return r


def _mul(u, v, t, p):
    """扩域乘法：(u0 + u1√t)(v0 + v1√t)"""
    real = (u[0] * v[0] + u[1] * v[1] % p * t) % p
    imag = (u[0] * v[1] + u[1] * v[0]) % p
    return real, imag


def cipolla(n, p):
    """返回 n 在模 p 下的一个平方根（另一个是 p - 它）。

    要求 p 是奇素数，且 n 是二次剩余；否则抛 ValueError。
    """
    n %= p
    if n == 0:
        return 0
    if p == 2:
        return n % 2
    if legendre(n, p) != 1:
        raise ValueError(f'{n} 不是模 {p} 的二次剩余，没有平方根')

    # 找一个使 a² - n 为非剩余的 a
    while True:
        a = random.randrange(p)
        t = (a * a - n) % p
        if t != 0 and legendre(t, p) == -1:
            break

    # 在 F_p(√t) 里计算 (a + √t)^((p+1)/2)
    result = (1, 0)
    base = (a, 1)
    exp = (p + 1) // 2
    while exp:
        if exp & 1:
            result = _mul(result, base, t, p)
        base = _mul(base, base, t, p)
        exp >>= 1

    return result[0] % p


def _self_test():
    """对一批素数验证：返回的根平方后确实等于 n"""
    cases = [(10, 13), (5, 41), (2, 7), (3, 11), (0, 17), (961, 1009)]
    for n, p in cases:
        try:
            root = cipolla(n, p)
        except ValueError as e:
            print(f'n={n:<5} p={p:<5} -> {e}')
            continue
        ok = (root * root - n) % p == 0
        print(f'n={n:<5} p={p:<5} -> root={root:<5} 校验 {"通过" if ok else "失败"}')

    # 非剩余应当报错
    try:
        cipolla(3, 7)
    except ValueError:
        print('n=3     p=7    -> 正确拒绝（3 是模 7 的非剩余）')


if __name__ == '__main__':
    _self_test()
