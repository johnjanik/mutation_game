"""Finite checks for the local reconstruction note. Python 3.10+, stdlib."""

from cmath import exp
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd, pi, prod, sqrt
from pathlib import Path
from runpy import run_path

from reconstruction import (
    blocks,
    bounds,
    counts,
    entry,
    first_labels,
    level,
    local_rank,
    mesh,
    parity,
    routes,
    separating,
    transport,
)


def check_layers():
    b = bounds()
    assert b["packet_error"] < 0.057 and b["negative_mass"] < 0.047
    assert b["tail_mass"] < 0.01 and b["eligible_lower"] > 0.906
    assert b["fourier_upper"] < 0.126 and b["other_upper"] < 0.718
    for j in range(1, 5):
        assert level(mesh(j)) == j and level(mesh(j) + 1) == j + 1
    seen = set(first_labels())
    eligible = set()
    primes = (2, 3, 5, 7, 11, 13)
    for p, a, d in product(primes, range(1, 17), range(1, 17)):
        n = Fraction(a, d)
        if gcd(a, d) == 1 and entry(p, n, ()) == 1:
            for size in range(7):
                for E in combinations(primes, size):
                    assert entry(p, n, E) == 1
                    eligible.add((p, n, E))
    assert seen == eligible and len(seen) == 19904
    assert any((n * separating(p)).numerator > 1 for p, n, E in seen)
    print("Packet bounds and all 19,904 first-level labels passed.")


def check_transfer():
    """The finite self-dual group Z/729, Haar mass 1/27 per point.

    H = 27 Z/729 is self-annihilating, the probes are +/-9+H.
    The three balls at z have subgroups 81 Z, 243 Z and 729 Z.
    """
    N, h = 729, 27
    roots = [exp(2j * pi * k / N) for k in range(N)]

    def char(t):
        return roots[t % N]

    for z, direction in product((0, 1, 53, 85, 728), (-1, 1)):
        psi = [
            char(-9 * direction * (y - z)) if (y - z) % h == 0 else 0 for y in range(N)
        ]
        # Check the whole inverse Fourier support and phase, including the sign.
        for y, value in enumerate(psi):
            inv = sum(char((z - y) * (9 * direction + h * i)) for i in range(h)) / h
            assert abs(inv - value) < 1e-13
        balls = [{(z + y) % N for y in range(0, N, d)} for d in (81, 243, 729)]
        tiny = balls[-1]
        for C in balls:
            vol = len(C) / h
            g = {y: 1 / sqrt(vol) for y in C}
            amplitude = sum(g[y] for y in tiny) / len(tiny)
            paired = sum(g[y] * psi[y] * amplitude for y in C) / h
            assert abs(paired - 1) < 1e-13
        assert balls[1] - balls[2] and not ((balls[1] - balls[2]) & balls[2])
    # Norm contraction in the input support argument. Ratios grow by at least 4096.
    assert sum(Fraction(1, 4096**j) for j in range(1, 17)) < Fraction(1, 4095)
    print("Nested-ball column transfer and the two Fourier supports passed.")


def check_clifford():
    for p in (2, 3, 5, 17):
        ordinary = [q for q in (2, 3, 5, 7, 17) if q != p]
        for beta, c in product(range(2), repeat=2):
            bits, sgn, j = transport(p, beta, c, ordinary)
            for perm in permutations(ordinary):
                inv = sum(a > b for a, b in combinations(perm, 2))
                assert transport(p, beta, c, perm) == (bits, sgn * parity(inv), j)
    print("All 384 ordered four-flip paths have the exterior sign.")


def check_denominators():
    path = Path(__file__).resolve().parent.parent / "profiles" / "profiles.py"
    last = run_path(str(path)) if path.exists() else None
    totals = 0
    for B in [*range(1, 1001), 2310, 65536, 65537, 2**17 * 3, 2 * 3 * 5 * 7 * 11 * 13]:
        rows = list(routes(B))
        totals += len(rows)
        data = counts(rows)
        # Independently identify each target label and read all prime-power digits.
        target = {(a.p, a.n, a.i, a.beta, a.c, a.flips) for a in rows}
        assert len(target) == len(rows) == local_rank(B)
        for a in rows:
            assert a.r in range(B) and gcd(a.r, B) == 1
            assert a.n.numerator == 1 and a.n.denominator * prod(a.flips) == B
            assert a.final_dilation.numerator == 1
            assert a.winding == a.local_sign * parity(len(a.flips))
            for q, Q in blocks(B):
                value = B * a.n * parity(a.i)
                if q == a.p:
                    value *= parity(a.beta)
                elif q in a.flips:
                    value /= q
                assert value.denominator == 1 and (a.r - value) % Q == 0
        pop = Counter(a.winding for a in rows)
        assert pop[1] == pop[-1]
        for r, (pos, neg, w) in data.items():
            assert data[-r % B] == (neg, pos, -w)
        if last:
            assert data == last["table"](B, "diagonal")
            assert len(rows) == last["reference"](B)
    assert not list(routes(1)) and not list(routes(2))
    assert counts(routes(4)) == {1: (4, 0, 4), 3: (0, 4, -4)}
    assert counts(routes(5)).get(2, (0, 0, 0))[-1] == 0
    assert counts(routes(15))[11] == (2, 4, -2)
    assert sum(abs(w) for pos, neg, w in counts(routes(15)).values()) == 24
    if last:
        assert last["count"](5, "opposite") == 24
        assert last["count"](15, "trimmed") == 24
        print("All denominator tables agree with the independent profile calculator.")
    print(f"1,005 denominators and {totals:,} individual routes passed.")


if __name__ == "__main__":
    check_layers()
    check_transfer()
    check_clifford()
    check_denominators()
