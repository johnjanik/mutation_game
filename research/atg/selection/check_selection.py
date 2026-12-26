"""Finite consistency checks for the arguments of note 23. Run with python3."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import comb, floor, gcd, inf, isclose, log, log1p, prod

from selection import (arrow, finite_precision, normalized_ratio, polynomial,
                       precision, replicas, shell_index, signs)


def valuation(n, p):
    assert n > 0
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def check_arrows():
    tested = 0
    for j in range(1, 31):
        L = shell_index(j)
        for y in range(0, 301):
            assert (y % L == 0) == (finite_precision(y) >= log(j + .5))
        for b in range(1, 11):
            for n in range(1, min((j+1)*b, 45)):
                if gcd(n, b) != 1:
                    continue
                q = Q(n, b)
                t = arrow(j, q)
                u = 1/t["source"]
                k = t["target"]
                assert j < u < j+1 and k < u/q < k+1
                assert t["y"] % L == q*t["y"] % shell_index(k) == 0
                ratio = t["ratio"]
                assert (ratio > 1) == (q > 1) and (ratio == 1) == (q == 1)
                assert t["domain"]/t["image"] == ratio
                assert ratio * normalized_ratio(k, j, 1/q) == 1
                assert ratio * normalized_ratio(k, 1, Q(k)) == normalized_ratio(j, 1, q*k)
                assert isclose(log(u/q) + log(shell_index(k)) - log(u) - log(L),
                               -log(ratio), abs_tol=1e-12)
                for z in (0, 1, 2, n, b, ratio.denominator):
                    assert (q*L*z % shell_index(k) == 0) == (z % ratio.denominator == 0)
                # Use both finite and real differences for an independent metric test.
                real = inf if q == 1 else max(0, log(u/abs(q-1)))
                kf = finite_precision(int((q-1)*t["y"]))
                assert isclose(t["displacement"], 1/(1+min(real, kf)))
                assert (t["gap"] == 0) == (q == 2) == t["selected"]
                if q not in (1, 2):
                    levels = {1}
                    for number in range(2, 2*j+3):
                        p = next(d for d in range(2, number+1) if number % d == 0)
                        if p**valuation(number, p) == number:
                            levels.add(number)
                    delta = min(abs(log(u/l)) for l in levels)
                    assert t["gap"] + 1e-12 >= min(delta, log1p(1/max(n, b)))
                tested += 1
    for b in [3, 4, 11, 1000, 10**8]:
        assert isclose(arrow(2, 2 + Q(1, b))["gap"], log1p(1/b))
    for k in range(-4, 6):
        for j in range(max(1, 2**k), 52):
            a = arrow(j, Q(2)**k)["ratio"]
            assert valuation(a.numerator, 2) - valuation(a.denominator, 2) == 2*k
    assert replicas([(2, 2), (1, 1)]) == ([4, 1], False)
    assert replicas([(2, 2)]*3) == ([4, 4, 4], True)
    assert not replicas([(2, 2), (3, 2)])[1]
    assert arrow(2, 2)["image"] == Q(1, 4)
    # At two different depths, swapping the raw 2-parts can leave the window.
    assert 1 % shell_index(1) == 2 % shell_index(2) == 0
    assert 1 % shell_index(2) != 0
    print(tested, "rational arrows, metric gaps, shell domains and replica ratios checked")


def check_records():
    count = 0
    for p, a in ((2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3), (5, 2)):
        t = precision(p, a)
        assert t["residues"][0] != t["residues"][1]
        assert t["short"][0] == t["short"][1] and t["enough"][0] != t["enough"][1]
        m = p**t["digits"]
        seen = {}
        for pair in combinations_with_replacement(range(m), 2):
            poly = polynomial(pair, m)
            roots = sorted(x % p**a for x in pair)
            assert seen.setdefault(poly, roots) == roots
            count += 1
    # Two records with two fields. The mixed coefficient must be included.
    m = 8
    seen = {}
    for u, v in combinations_with_replacement(product(range(m), repeat=2), 2):
        (a, b), (c, d) = u, v
        poly = tuple(t % m for t in (a+c, b+d, a*c, b*d, a*d+b*c))
        roots = sorted((x % 4, y % 4) for x, y in (u, v))
        assert seen.setdefault(poly, roots) == roots
        count += 1
    for primes in [(2, 3), (3, 5), (2, 3, 5)]:
        m = prod(primes)
        for r in (2, 3):
            classes = set()
            for roots in combinations_with_replacement(range(m), r):
                classes.add(polynomial(roots, m))
            assert len(classes) == prod(comb(p+r-1, r) for p in primes)
            assert len(classes) < comb(m+r-1, r)
    print(count, "lifted pairs checked, plus orbit counts for squarefree rings")


def exchange_loss(t):
    """Compare the literal averaged kernel with the purity formula (11)."""
    k = len(next(iter(t)))
    total = sum(x*x for x in t.values())
    loss = purity = 0
    for a, b in product(t, repeat=2):
        average = 0
        for mask in range(2**k):
            left = tuple((b if mask >> j & 1 else a)[j] for j in range(k))
            right = tuple((a if mask >> j & 1 else b)[j] for j in range(k))
            average += t[left]*t[right]
        loss += (t[a]*t[b] - Q(average, 2**k))**2
    for mask in range(2**k):
        rows, cols = [], []
        for j in range(k):
            (rows if mask >> j & 1 else cols).append(j)
        gram = {}
        for a, b in product(t, repeat=2):
            if all(a[j] == b[j] for j in cols):
                key = tuple((a[j], b[j]) for j in rows)
                gram[key] = gram.get(key, 0) + t[a]*t[b]
        purity += sum(x*x for x in gram.values())
    assert Q(loss, total**2) == 1 - Q(purity, 2**k * total**2)
    return Q(loss, total**2)


def check_channels():
    # Uniform averaging on either finite sign subgroup is idempotent.
    for group in ((1, 14), (1, 4, 11, 14)):
        composites = [u*v % 15 for u, v in product(group, repeat=2)]
        assert all(composites.count(u) == len(group) for u in group)
        for p in (3, 5):
            assert sum(u % p == 1 for u in group) == len(group)//2
    assert signs(Q(1, 2))["defect"] == Q(1, 8)
    assert exchange_loss({r: prod(v+1 for v in r) for r in product(range(2), repeat=3)}) == 0
    assert exchange_loss({r: sum(r)-1 for r in product(range(2), repeat=3)}) > 0
    for d in range(1, 14):
        for n in range(d+1):
            q = Q(n, d)
            t = signs(q)
            kl = 0.0
            for name in ("independent", "shared"):
                a = t[name]
                assert tuple(map(sum, a)) == tuple(map(sum, zip(*a))) == (1-q, q)
                det = a[0][0]*a[1][1]-a[0][1]*a[1][0]
                assert det/2 == (t["defect"] if name == "shared" else 0)
                assert (exchange_loss({(i, j): a[i][j] for i, j in product(range(2), repeat=2)}) == 0) == (det == 0)
                # At each modulus use one reference column; extend by multiplication.
                for x in range(15):
                    law = [Q(0)]*15
                    for i, j in product(range(2), repeat=2):
                        u = next(u for u in range(15)
                                 if (u - (-1)**i) % 3 == (u - (-1)**j) % 5 == 0)
                        law[x*u % 15] += a[i][j]
                    assert sum(law) == 1
                    if x == 1:
                        assert [[law[1], law[4]], [law[11], law[14]]] == [list(row) for row in a]
            for i, j in product(range(2), repeat=2):
                v = t["shared"][i][j]
                if v:
                    kl += float(v)*log(v/t["independent"][i][j])
            assert isclose(kl, t["nats"], abs_tol=1e-14)
            if t["exponent"] is not None:
                assert (t["defect"]*2**t["exponent"]) % 1 == Q(1, 2)
    t = signs(Q(1, 4))
    assert (t["rank"], t["defect"], t["exponent"]) == (2, Q(3, 32), 4)
    assert isclose(t["nats"], 0.5623351446188083)
    print("Joint-kernel projection, purities, CRT signs, marginal laws and entropy checked")


def check_probes():
    def distance(x):
        return abs(x-round(x))

    for n in range(2, 30):
        d = Q(2)**-(n//2)
        assert distance(d * 2**(n//2-1)) == Q(1, 2)
        assert max(distance(d * Q(2)**(n*j)) for j in range(-4, 5)) == d
        for r in (2, 3, 5):
            for j in range(-n, n+1):
                k = r*floor(Q(j, r))
                assert distance(d * Q(2)**j) <= 2**(r-1)*distance(d * Q(2)**k)
        x = Q(2)**-n
        assert exchange_loss({(0, 0): 1, (1, 1): x, (1, 0): 0, (0, 1): 0}) == x*x/(1+x*x)**2
        assert distance(2**n * x/2) == Q(1, 2)
    print("Fixed and growing replica strides and exponentially small defects checked")


if __name__ == "__main__":
    check_arrows()
    check_records()
    check_channels()
    check_probes()
