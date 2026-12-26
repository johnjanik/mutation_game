"""Exact level labels, multiplicities and cylinder pairings for the ATG note.

Python 3.10+. The CLI uses only the standard library. The program keeps the
finite Haar ranks symbolic. Decimal values are for display, not comparisons.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
from math import ceil, gcd, isqrt, log, sqrt

METRIC_SCALE = 4096
INDEX_SCALE = 2**20


def levels(x):
    """Smallest j >= 1 with |x| <= 2^(4^j), using integers only."""
    exponent = max(0, ceil(abs(x)) - 1).bit_length()
    j = 1
    while 4**j < exponent:
        j += 1
    return j


def ell(r):
    return (max(abs(r.numerator), r.denominator) - 1).bit_length()


def primes_in(n):
    """Prime exponents used by a finite arithmetic label."""
    if n < 1:
        raise ValueError("positive integers only")
    p = 2
    while p * p <= n:
        if n % p == 0:
            count = 0
            while n % p == 0:
                n //= p
                count += 1
            yield p, count
        p = 3 if p == 2 else p + 2
    if n > 1:
        yield n, 1


def divisors(n):
    parts = [[p**k for k in range(e + 1)] for p, e in primes_in(n)]
    for powers in product(*parts):
        value = 1
        for factor in powers:
            value *= factor
        yield value


def seed(n, xi):
    """Return the exact squared level and decimal squared Clifford coefficients."""
    if n <= 0:
        raise ValueError("n must be positive")
    a = n.numerator
    k = levels(a) if a > 1 else 0
    weights = {p: k * e * log(p) / log(a) for p, e in primes_in(a)}
    return k + levels(xi), weights


def local_value(a, bits, p):
    if p == 3:
        return -a if 3 in bits else a
    return a // p if p in bits else a


def seed_index(modulus, residues):
    if modulus <= 0:
        raise ValueError("modulus must be positive")
    target = {r % modulus for r in residues}
    local_moduli = [(p, p**e) for p, e in primes_in(modulus)]
    answer = 0
    for a in divisors(modulus):
        labels = sorted({3} | {p for p, _ in primes_in(a)})
        for flags in product((0, 1), repeat=len(labels)):
            bits = {p for p, flag in zip(labels, flags, strict=True) if flag}
            if any(
                all(
                    (local_value(a, bits, p) - r) % power == 0
                    for p, power in local_moduli
                )
                for r in target
            ):
                answer += (-1) ** len(bits)
    return answer


def pairing(modulus, residues):
    residues = tuple(residues)
    h = seed_index(modulus, residues)
    reflected = seed_index(modulus, [-r for r in residues])
    return h, reflected, 2 * (h - reflected)


def escape_ratio(real, finite):
    """exp(k(z)) for z=(real; finite,finite,...)."""
    if not real and not finite:
        raise ValueError("the displacement cannot be zero")
    costs = []
    if real:
        costs.append(max(Q(1), 1 / abs(Q(real))))
    if finite:
        if finite.denominator != 1:
            costs.append(Q(1))
        else:
            m = 2
            while finite.numerator % m == 0:
                m += 1
            costs.append(Q(m))
    return min(costs)


def rational_root(r):
    u, v = isqrt(r.numerator), isqrt(r.denominator)
    return Q(u, v) if u * u == r.numerator and v * v == r.denominator else None


@dataclass(frozen=True)
class Label:
    """i, r, alpha, beta, j, branch e of page 15."""

    i: int
    r: Q
    alpha: Q
    beta: Q
    j: int
    e: int

    def __post_init__(self):
        if self.i < 1 or self.j < 1 or self.r <= 0 or self.e not in (0, 1):
            raise ValueError("require i,j >= 1, r > 0, and e = 0 or 1")
        if not self.alpha and not self.beta:
            raise ValueError("the displacement cannot be zero")

    def components(self):
        n = self.i + ell(self.r) + ell(self.alpha) + ell(self.beta)
        ratio = escape_ratio(self.r * self.alpha, self.r * self.beta)
        coeff = Q(2 * self.e * (self.i - 1), self.i)
        if coeff == 0 or ratio == 1:
            ratio, coeff = Q(1), Q(0)
        return n + Q(2 * self.e * (self.i - 1), self.i), ratio, coeff

    def energy(self):
        c, ratio, coefficient = self.components()
        radicand = Q(self.j, (METRIC_SCALE * self.i) ** 2)
        root = rational_root(radicand)
        if root is not None:
            c += root
            radicand = Q(0)
        return Energy(c, radicand, ratio, coefficient)


@dataclass(frozen=True)
class Energy:
    """Exact c + sqrt(u) + t log(q), rational square roots folded into c."""

    c: Q
    u: Q
    q: Q
    t: Q

    def __str__(self):
        terms = [str(self.c)]
        if self.u:
            terms.append(f"sqrt({self.u})")
        if self.t:
            terms.append(f"{self.t} log({self.q})")
        return " + ".join(terms)

    def approx(self):
        return (
            float(self.c)
            + sqrt(self.u)
            + float(self.t) * (log(self.q.numerator) - log(self.q.denominator))
        )

    def index_level(self):
        root = INDEX_SCALE * self.c
        if self.t or self.u or root.denominator != 1:
            return None
        return root.numerator**2

    def matches_log(self, q, t):
        if self.t == 0 or t == 0:
            return self.t == t
        left = self.t.numerator * t.denominator
        right = t.numerator * self.t.denominator
        d = gcd(left, right)
        return self.q ** (left // d) == q ** (right // d)


def rationals(budget, positive_only=False):
    for height in range(budget + 1):
        top = 2**height
        for b in range(1, top + 1):
            for a in range(1 if positive_only else -top, top + 1):
                if gcd(a, b) == 1 and (height == 0 or max(abs(a), b) > top // 2):
                    yield Q(a, b), height


def multiplicity(level):
    """None denotes infinite. Otherwise return coefficients of d_j, per sign.

    The height search grows exponentially. Use small c for enumeration.
    """
    if level.index_level() is not None:
        return None
    answer = Counter()
    bound = level.c.numerator // level.c.denominator
    for i in range(1, bound + 1):
        for r, hr in rationals(bound - i, True):
            for alpha, ha in rationals(bound - i - hr):
                for beta, _ in rationals(bound - i - hr - ha):
                    if not alpha and not beta:
                        continue
                    for e in (0, 1):
                        c, q, t = Label(i, r, alpha, beta, 1, e).components()
                        if c > level.c or not level.matches_log(q, t):
                            continue
                        delta = level.c - c
                        if delta and level.u:
                            continue
                        j = (level.u + delta**2) * (METRIC_SCALE * i) ** 2
                        if j > 0 and j.denominator == 1:
                            answer[j.numerator] += 4
    return dict(sorted(answer.items()))


def describe(label, count):
    level = label.energy()
    print(f"±({level})  ≈ ±{level.approx():.12g}")
    m = level.index_level()
    if m is not None:
        print(f"Infinite multiplicity, coinciding with index level m={m}.")
    elif count:
        print(
            "Total multiplicity per sign: "
            + " + ".join(f"{c} d_{j}" for j, c in multiplicity(level).items())
        )
    else:
        print(
            f"This label contributes 4 d_{label.j} per sign. Use --count for all coincidences."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command")
    cyl = sub.add_parser("cylinder", help="evaluate a union of residue classes")
    cyl.add_argument("modulus", type=int)
    cyl.add_argument("residues", type=int, nargs="+")
    seed_cmd = sub.add_parser(
        "seed", help="energy at a positive rational and a real frequency"
    )
    seed_cmd.add_argument("n", type=Q)
    seed_cmd.add_argument("xi", type=Q)
    metric = sub.add_parser("metric", help="evaluate a geometric label")
    for name, kind in zip(
        ("i", "r", "alpha", "beta", "j", "e"), (int, Q, Q, Q, int, int), strict=True
    ):
        metric.add_argument(name, type=kind)
    metric.add_argument(
        "--count",
        action="store_true",
        help="exact symbolic count, exponential in the height budget",
    )
    a = parser.parse_args()
    try:
        if a.command == "cylinder":
            h, hminus, total = pairing(a.modulus, a.residues)
            print(f"h(E) = {h}, h(-E) = {hminus}, combined index = {total}")
        elif a.command == "seed":
            m, weights = seed(a.n, a.xi)
            print(f"Seed ±sqrt({m}), scaled index levels ±sqrt({m})/{INDEX_SCALE}")
            print("Squared coefficients of finite Clifford flips:", weights)
        elif a.command == "metric":
            describe(Label(a.i, a.r, a.alpha, a.beta, a.j, a.e), a.count)
        else:
            for modulus, residue in ((3, 1), (9, 1), (9, 4), (9, -1)):
                print(
                    f"{residue} mod {modulus}: index {pairing(modulus, [residue])[2]}"
                )
            for i, j, e in [(1, 1, 0), (1, 2, 1), (2, 1, 1)]:
                print(f"i={i}, r=1, (alpha,beta)=(0,1), j={j}, e={e}")
                describe(Label(i, Q(1), Q(0), Q(1), j, e), True)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
