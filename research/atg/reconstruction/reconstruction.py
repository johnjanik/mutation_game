"""Trace the calibrated diagonal reconstruction. Python 3.10+, standard library.

The local lines are the output of the analytic extraction in the note.
This calculator propagates their labels and exact signs, without discretizing
an infinite Hilbert space or computing an unknown phase from its index.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import gcd, pi, prod, sin, sqrt


def mesh(j):
    if j < 1:
        raise ValueError("mesh levels start at 1")
    return 2 ** (4**j)


def level(x):
    j = 1
    while mesh(j) < x:
        j += 1
    return j


def separating(p):
    return 4 if p == 2 else p


@cache
def blocks(B):
    if B < 1:
        raise ValueError("positive denominator required")
    remaining = B
    q = 2
    result = []
    while q * q <= remaining:
        if remaining % q == 0:
            power = 1
            while remaining % q == 0:
                remaining //= q
                power *= q
            result.append((q, power))
        q = 3 if q == 2 else q + 2
    if remaining > 1:
        result.append((remaining, remaining))
    return tuple(result)


def subsets(values):
    values = tuple(values)
    for size in range(len(values) + 1):
        yield from combinations(values, size)


def entry(p, n, bits):
    """First admissible Haar level, including the corrected numerator."""
    f = separating(p)
    return level(
        max(n.numerator, n.denominator, f, (f * n).numerator, max(bits, default=0))
    )


def parity(m):
    return -1 if m % 2 else 1


def transport(p, beta, c, order):
    """Return the final bit set, isometry sign in proof coordinates and peak level."""
    bits = {p} if beta else set()
    f = separating(p)
    sign = 1
    peak = level(f)
    for q in order:
        if q == p or q in bits:
            raise ValueError("ordinary primes must be new")
        n = Fraction(q, f)
        if (n * f).numerator != q or n.numerator % q or (n / q).denominator % q == 0:
            raise ArithmeticError("unit filter does not isolate the new bit")
        sign *= parity(c + sum(r < q for r in bits))
        bits.add(q)
        peak = max(peak, entry(p, n, bits))
    return tuple(sorted(bits)), sign, peak


def residue(B, p, i, beta, flips):
    """Assemble the physical center digit by digit, including even-copy reversal."""
    e = prod(flips)
    x, m = 0, 1
    for q, Q in blocks(B):
        digit = e * parity(beta) if q == p else (e // q if q in flips else e)
        x += m * (((parity(i) * digit - x) * pow(m, -1, Q)) % Q)
        m *= Q
    return x


@dataclass(frozen=True)
class Route:
    p: int
    i: int
    beta: int
    c: int
    flips: tuple[int, ...]
    n: Fraction
    j: int
    r: int
    winding: int
    transport_sign: int

    @property
    def local_sign(self):
        return parity(self.i + self.beta)

    @property
    def final_dilation(self):
        return separating(self.p) * self.n


def routes(B):
    """One route per direction of the finite window in equation (9)."""
    factors = blocks(B)
    for p, P in factors:
        if P < separating(p):
            continue
        ordinary = (q for q, _ in factors if q != p)
        for flips in subsets(ordinary):
            n = Fraction(prod(flips), B)
            for i, beta, c in product(range(2), repeat=3):
                bits, sign, peak = transport(p, beta, c, flips)
                j = entry(p, n, bits)
                if j < peak or (n * separating(p)).numerator != 1:
                    raise ArithmeticError("invalid insertion path")
                yield Route(
                    p,
                    i,
                    beta,
                    c,
                    flips,
                    n,
                    j,
                    residue(B, p, i, beta, flips),
                    parity(i + len(bits)),
                    sign,
                )


def counts(rows):
    signs = Counter((v.r, v.winding) for v in rows)
    result = {}
    for r in sorted({key[0] for key in signs}):
        pos, neg = signs[r, 1], signs[r, -1]
        result[r] = pos, neg, pos - neg
    return result


def local_rank(B):
    primes = blocks(B)
    return 4 * (2 ** len(primes)) * sum(P >= separating(p) for p, P in primes)


def first_labels():
    """Enumerate every (p, n, E) needed for equation (8) before symmetry copies."""
    limit = mesh(1)
    primes = tuple(p for p in range(2, limit + 1) if blocks(p) == ((p, p),))
    for p in primes:
        for a, b in product(range(1, limit + 1), repeat=2):
            if gcd(a, b) == 1 and (separating(p) * Fraction(a, b)).numerator <= limit:
                for bits in subsets(primes):
                    yield p, Fraction(a, b), bits


def bounds():
    """Uniform packet bounds from the continuous Fourier estimates, page 7."""
    x = pi / (2 * mesh(1))
    error = sqrt(2 - 2 * sin(x) / x)
    left = (1 / (2 * pi) + error) ** 2
    tail = (sqrt((1 / 15.5 + 1 / 16.5) / (8 * pi**2)) + error) ** 2
    return {
        "packet_error": error,
        "negative_mass": left,
        "tail_mass": tail,
        "eligible_lower": 1 - 2 * left,
        "other_upper": 1 / sqrt(2) + tail,
        "fourier_upper": 2 * (1 / mesh(1) + 1 / (mesh(2) - 1)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("B", nargs="?", type=int, default=15, help="exact denominator")
    parser.add_argument(
        "--residue", type=int, help="show both reflection copies of each route here"
    )
    parser.add_argument("--details", action="store_true", help="show every route")
    parser.add_argument(
        "--bounds",
        action="store_true",
        help="also print separation and first-level counts",
    )
    args = parser.parse_args()
    B = args.B
    if B <= 0:
        parser.error("B must be a positive integer")
    if args.residue is not None and gcd(args.residue, B) != 1:
        parser.error("the residue must be a unit at B")
    rows = list(routes(B))
    table = counts(rows)
    print(
        f"B = {B}    reference = {local_rank(B)}    reconstructed = {len(rows)}"
        f"    sum of absolute indices = {sum(abs(w) for _, _, w in table.values())}"
    )
    print("residue   positive   negative    total    index")
    for r, (pos, neg, w) in table.items():
        print(f"{r:7} {pos:10} {neg:10} {pos + neg:8} {w:+8}")
    if args.details or args.residue is not None:
        print(
            "\nmark   i  beta  c   local   ordinary flips    n     final dilation   level   residue   winding   map sign"
        )
        for a in rows:
            if args.residue is not None and a.r != args.residue % B:
                continue
            seq = ",".join(map(str, a.flips)) or "-"
            print(
                f"{a.p:4} {a.i:3} {a.beta:5} {a.c:2} {a.local_sign:+7} {seq:>16} {a.n!s:>7}"
                f" {a.final_dilation!s:>14} {a.j:7} {a.r:9} {a.winding:+9} {a.transport_sign:+10}"
            )
    if args.bounds:
        for k, v in bounds().items():
            print(f"{k} = {v:.8f}")
        print(
            f"first-level labels before symmetry copies = {sum(1 for _ in first_labels())}"
        )


if __name__ == "__main__":
    main()
