import math
from typing import List, Optional, Set

from sympy import Poly, Rational
from sympy.abc import x


def to_primitive_poly(poly: Poly) -> Poly:
    """转换为本原多项式（系数互素、首项为正）"""
    if poly.is_zero:
        return poly

    cont = poly.content()
    if cont == 0:
        return poly

    prim = poly // cont

    if prim.LC() < 0:
        prim = -prim

    return prim


def get_divisors(n: int) -> List[int]:
    """获取所有正因子"""
    n = abs(int(n))
    if n == 0:
        return []
    divs = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            divs.append(i)
            if i != n // i:
                divs.append(n // i)
        i += 1
    return sorted(divs)


def get_prime_factors(n: int) -> Set[int]:
    """获取n的所有素因子"""
    n = abs(n)
    if n == 0:
        return set()
    factors = set()
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.add(d)
            n //= d
        d += 1
    if n > 1:
        factors.add(n)
    return factors


def eisenstein_test(coeffs: List[int]) -> Optional[int]:
    """
    Eisenstein判别法（讲义定理）：
    若存在素数p满足：
    1. p ∤ a_n（首项）
    2. p | a_{n-1}, ..., p | a_0（其余各项）
    3. p² ∤ a_0（常数项）
    则多项式在整数环上不可约
    """
    if len(coeffs) < 2:
        return None

    an = coeffs[0]
    a0 = coeffs[-1]

    if a0 == 0:
        return None

    candidates = get_prime_factors(a0)

    for p in candidates:
        if an % p == 0:
            continue

        satisfies = True
        for coeff in coeffs[1:]:
            if coeff % p != 0:
                satisfies = False
                break
        if not satisfies:
            continue

        if a0 % (p * p) == 0:
            continue

        return p

    return None


def shift_polynomial(poly: Poly, c: int) -> Poly:
    """计算 f(x+c) - 使用 subs 方法确保类型安全"""
    expr = poly.as_expr()
    shifted_expr = expr.subs(x, x - c).expand()
    return Poly(shifted_expr, x, domain="QQ")


def check_irreducibility_strict(poly: Poly) -> str:
    """
    严格使用Eisenstein判别法判定有理数域上的可约性：
    1. 先检查可约性（有理根、二次分解）
    2. 再用Eisenstein判别法（直接和代换）判定不可约性
    3. 若Eisenstein不适用，返回"Eisenstein判别法不适用，不可约性无法判定"
    """
    if poly.degree() <= 1:
        return "不可约（一次或常数多项式）"

    prim = to_primitive_poly(poly)
    coeffs = [int(c) for c in prim.all_coeffs()]

    an, a0 = coeffs[0], coeffs[-1]
    if a0 == 0:
        return "可约（有根 x=0）"

    p_divs = get_divisors(a0)
    q_divs = get_divisors(an)

    for p in p_divs:
        for q in q_divs:
            for sign in [1, -1]:
                root_val = Rational(sign * p, q)
                if prim.eval(root_val) == 0:
                    return f"可约（有有理根 x={root_val}）"

    if prim.degree() == 2:
        disc = coeffs[1] ** 2 - 4 * coeffs[0] * coeffs[2]
        if disc < 0:
            return "Eisenstein判别法不适用，不可约性无法判定（判别式<0但Eisenstein不适用）"
        sqrt_disc = int(math.isqrt(abs(disc)))
        if sqrt_disc * sqrt_disc == disc:
            return "可约（判别式为完全平方数，可分解）"

    elif prim.degree() == 3:
        pass

    elif prim.degree() == 4:
        if has_quadratic_factor(prim):
            return "可约（可分解为两个二次式）"

    p = eisenstein_test(coeffs)
    if p is not None:
        return f"不可约（Eisenstein判别法，素数p={p}）"

    for c in range(1, 11):
        for sign in [1, -1]:
            shifted = shift_polynomial(prim, sign * c)
            shifted_coeffs = [int(co) for co in shifted.all_coeffs()]
            p = eisenstein_test(shifted_coeffs)
            if p is not None:
                op = "+" if sign > 0 else ""
                return f"不可约（Eisenstein判别法，经代换x→x{op}{sign*c}，素数p={p}）"

    if prim.degree() == 2:
        return "Eisenstein判别法不适用，不可约性无法判定（判别式非完全平方数但Eisenstein不适用）"
    if prim.degree() == 3:
        return "Eisenstein判别法不适用，不可约性无法判定（无有理根但Eisenstein不适用）"
    if prim.degree() == 4:
        return "Eisenstein判别法不适用，不可约性无法判定（无有理根且无二次因子但Eisenstein不适用）"
    return "Eisenstein判别法不适用，不可约性无法判定（高次多项式，Eisenstein平移检验未通过）"


def has_quadratic_factor(poly: Poly) -> bool:
    """检查四次多项式是否有二次有理因子 - 改进以处理有理系数"""
    if poly.degree() != 4:
        return False

    coeffs = poly.all_coeffs()
    try:
        int_coeffs = [int(c) for c in coeffs]
    except (ValueError, TypeError):
        return False

    if len(int_coeffs) != 5:
        return False

    a4, a3, a2, a1, a0 = int_coeffs
    if a4 != 1:
        return False

    for b in get_divisors(a0):
        for d in [a0 // b, -a0 // b]:
            if b * d != a0:
                continue

            A, B, C = 1, -a3, a2 - b - d
            disc = B * B - 4 * A * C

            if disc < 0:
                continue

            sqrt_disc = math.isqrt(disc)
            if sqrt_disc * sqrt_disc != disc:
                continue

            for sgn in [1, -1]:
                a_num = -B + sgn * sqrt_disc
                if a_num % (2 * A) == 0:
                    a = a_num // (2 * A)
                    c = a3 - a
                    if a * d + b * c == a1:
                        return True
    return False


def get_positive_upper_bound(poly: Poly) -> float:
    """讲义定理：正根上界 = 1 + (b/an)^(1/k)"""
    if poly.is_zero or poly.degree() == 0:
        return 1.0

    coeffs = poly.all_coeffs()
    an = coeffs[0]

    if an < 0:
        coeffs = [-c for c in coeffs]
        an = -an

    if all(c >= 0 for c in coeffs[1:]):
        return 1.0

    first_neg_idx = -1
    b = Rational(0)

    for i in range(1, len(coeffs)):
        if coeffs[i] < 0:
            if first_neg_idx == -1:
                first_neg_idx = i
            if -coeffs[i] > b:
                b = -coeffs[i]

    if first_neg_idx == -1 or b == 0:
        return 1.0

    k = first_neg_idx
    ratio = float(b) / float(an)
    return 1 + ratio ** (1.0 / k)


def get_left_bound(poly: Poly) -> float:
    """负根下界"""
    if poly.degree() <= 0:
        return -1.0

    orig_coeffs = poly.all_coeffs()[::-1]
    new_coeffs = []
    for i, c in enumerate(orig_coeffs):
        new_coeffs.append(c if i % 2 == 0 else -c)

    neg_poly = Poly.from_list(new_coeffs[::-1], x, domain="QQ")
    return -get_positive_upper_bound(neg_poly)


def get_right_bound(poly: Poly) -> float:
    return get_positive_upper_bound(poly)


def build_sturm_sequence(poly: Poly) -> List[Poly]:
    """构建 Sturm 序列"""
    if poly.is_zero:
        return [poly]

    seq = [poly, poly.diff()]

    while True:
        if seq[-1].is_zero:
            seq.pop()
            break

        if seq[-1].degree() == 0:
            break

        _q, r = divmod(seq[-2], seq[-1])

        if r.is_zero:
            break

        seq.append(-r)

    return seq


def count_sign_changes(seq: List[Poly], x_val: float) -> int:
    """计算变号数"""
    values = []
    for p in seq:
        val = float(p.eval(x_val))
        if abs(val) > 1e-12:
            values.append(val)

    changes = 0
    for i in range(len(values) - 1):
        if values[i] * values[i + 1] < 0:
            changes += 1
    return changes


def remove_multiple_roots(poly: Poly) -> Poly:
    """去除重根 - 使用 Poly 的 gcd 方法避免类型错误"""
    if poly.degree() <= 0:
        return poly

    d = poly.gcd(poly.diff())

    if d is None or d.degree() == 0:
        return poly

    q = poly // d
    return q


def find_roots_sturm(poly: Poly, left: float, right: float, eps: float = 1e-10) -> List[float]:
    """使用 Sturm 定理求所有实根"""
    poly_clean = remove_multiple_roots(poly)

    if poly_clean.degree() == 0:
        return []

    sturm_seq = build_sturm_sequence(poly_clean)
    roots = []

    def search_interval(a, b):
        if b - a < eps:
            roots.append((a + b) / 2)
            return

        va = count_sign_changes(sturm_seq, a)
        vb = count_sign_changes(sturm_seq, b)
        count = va - vb

        if count == 0:
            return
        if count == 1:
            root = refine_root(poly_clean, a, b, eps)
            if root is not None:
                roots.append(root)
        else:
            mid = (a + b) / 2
            search_interval(a, mid)
            search_interval(mid, b)

    search_interval(left, right)

    roots = sorted(set([round(r, 10) for r in roots]))
    return [r for r in roots if abs(float(poly.eval(r))) < 1e-6]


def refine_root(poly: Poly, a: float, b: float, eps: float) -> Optional[float]:
    """二分法+牛顿迭代"""
    fa = float(poly.eval(a))
    fb = float(poly.eval(b))

    if fa * fb > 0:
        return (a + b) / 2

    while b - a > eps:
        mid = (a + b) / 2
        fm = float(poly.eval(mid))

        if abs(fm) < eps:
            return mid

        if fa * fm < 0:
            b = mid
            fb = fm
        else:
            a = mid
            fa = fm

    x_val = (a + b) / 2
    deriv = poly.diff()

    for _ in range(10):
        fx = float(poly.eval(x_val))
        if abs(fx) < eps:
            return x_val

        dfx = float(deriv.eval(x_val))
        if abs(dfx) < eps:
            break

        x_new = x_val - fx / dfx
        if abs(x_new - x_val) < eps:
            return x_new

        x_val = x_new

    return x_val

