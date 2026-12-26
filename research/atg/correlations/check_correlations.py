"""Independent finite checks for Correlations between primes. Python 3.10+."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import gcd, prod
from pathlib import Path
from random import Random
from runpy import run_path

from correlations import (
    analyze,
    atom,
    base_index,
    blocks,
    combine,
    contrast_index,
    crt,
    detail_basis,
    divisors,
    height_base,
    move,
    new_rank,
    pair_cost,
    reduce_to,
    synthesize,
    units,
    winding,
)


def test_earlier():
    path = Path(__file__).resolve().parents[1] / "diagonal" / "diagonal.py"
    if not path.exists():
        print("Previous calculator missing. Skipped the cross-version check.")
        return
    previous = run_path(str(path))["seed_sums"]
    count = 0
    for m in range(1, 181):
        for marked in (True, False):
            prior = previous(m, marked)
            for r in range(m):
                d = gcd(r, m)
                actual = (base_index(m // d) if marked else contrast_index(m // d, ()))[
                    (r // d) % (m // d)
                ]
                assert actual == 2 * (prior[r] - prior[-r % m]), (m, r)
                count += 1
    print(f"Earlier divisor sums agree in {count} tests, including nonunit residues.")


def valuation(n, p):
    assert n
    count = 0
    while n % p == 0:
        count += 1
        n //= p
    return count


def brute(m, key):
    """All integral seed blocks up to 2M. Scan the residues without CRT."""
    pairs = {p: (u, v) for p, u, v in key}
    out = Counter()
    for a in range(1, 2 * m + 1):
        bits = list(pairs.keys() | {p for p, _ in blocks(a)})
        for flags in product([0, 1], repeat=len(bits)):
            selected = dict(zip(bits, flags, strict=True))
            for r in units(m):
                for p, P in blocks(m):
                    if p in pairs:
                        y = a * pairs[p][selected[p]]
                    else:
                        y = a // p if selected.get(p) else a
                    if (y - r) % P:
                        break
                else:
                    out[r] += (-1) ** sum(flags)
    return out


def test_atoms():
    keys = [
        (),
        ((3, 1, 2), (5, 1, 3)),
        ((3, 1, 4),),
        ((2, 1, -1), (3, 1, -1)),
        ((3, 1, 4), (5, 1, 3)),
        ((3, 1, -1), (5, 1, -1), (7, 1, -1)),
    ]
    for C in keys:
        for m in (1, 2, 3, 4, 6, 9, 12, 15, 18, 30, 45):
            assert atom(m, C) == brute(m, C), (m, C)
        d = prod(p ** (1 + valuation(u - v, p)) for p, u, v in C)
        for a, b in product(range(1, 12), range(1, 14)):
            n = F(a, b)
            factors = []
            for p in set(dict(blocks(a))) | {p for p, u, v in C}:
                difference = next(
                    (n * (u - v) for ell, u, v in C if p == ell), n * (1 - F(1, p))
                )
                w = max(
                    0,
                    1
                    + valuation(difference.numerator, p)
                    - valuation(difference.denominator, p),
                )
                factors.append(p**w)
            assert prod(factors) == (d * n).numerator
    for m in (105,):
        assert atom(m, keys[-1]) == brute(m, keys[-1])
    print("Direct integral bit scans and the local conductor identities passed.")


def test_projections():
    examples = [
        (),
        ((3, 1, 4), (5, 1, 3)),
        ((2, 1, 3),),
        ((3, 1, -1), (5, 1, -1), (7, 1, -1)),
    ]
    for m in range(1, 241):
        data = [base_index(m)] + [atom(m, key) for key in examples]
        assert move(m, data[0], -1) == combine((-1, data[0]))
        for q, _ in blocks(m):
            d = m // q
            smaller = [base_index(d)] + [atom(d, key) for key in examples]
            for big, small in zip(data, smaller, strict=True):
                expected = small.copy()
                if d % q:
                    expected.subtract(move(d, small, q))
                assert reduce_to(d, big) == expected
    print("All one-step unit projections through modulus 240 passed.")


def exact_rank(rows):
    """Sparse rational row elimination."""
    pivots = {}
    for row in rows:
        row = {a: F(v) for a, v in row.items() if v}
        while row:
            p = min(row)
            v = row[p]
            if p not in pivots:
                pivots[p] = {k: x / v for k, x in row.items()}
                break
            for k, x in pivots[p].items():
                y = row.get(k, 0) - v * x
                if y:
                    row[k] = y
                else:
                    row.pop(k, None)
    return len(pivots)


def test_ranks():
    for m in range(1, 161):
        U = units(m)
        # Include every proper divisor directly in the constraint matrix.
        rows = [
            {r: 1 for r in U if r % d == a}
            for d in range(1, m)
            if m % d == 0
            for a in units(d)
        ]
        kernel = len(U) - exact_rank(rows)
        rows.extend(Counter([r, -r % m]) for r in U)
        odd = len(U) - exact_rank(rows)
        assert new_rank(m) == (kernel, odd), (m, kernel, odd)
        assert kernel == len(list(detail_basis(m)))
    print("Exact ranks agree with independent projection matrices through modulus 160.")


def test_expansion():
    rng = Random(714)
    for m in (1, 2, 3, 4, 6, 8, 12, 15, 27, 35, 45, 60, 72, 105, 140, 225, 315, 420):
        direct = {
            c: rng.choice((-7, -1, 1, 3, 5))
            for d in divisors(m)
            for c in detail_basis(d)
        }
        family = {d: synthesize(d, direct) for d in divisors(m)}
        assert analyze(m, family) == direct
        for f in (base_index, lambda d: contrast_index(d, ())):
            known = {d: f(d) for d in divisors(m)}
            weights = analyze(m, known)
            assert all(synthesize(d, weights) == known[d] for d in known)
    try:
        analyze(3, {1: Counter(), 3: Counter({1: 1})})
    except ValueError:
        pass
    else:
        raise AssertionError("inconsistent family accepted")
    print("Integer reconstruction and rejection of inconsistent data passed.")


def test_minimum():
    for m in range(2, 51):
        for x in units(m):
            best = min(
                max(abs(a), b)
                for a in range(-m, m + 1)
                for b in range(1, m + 1)
                if a and gcd(a, b) == gcd(b, m) == 1 and (a - b * x) % m == 0
            )
            assert height_base(m, x) == best
    count = 0
    for m in range(1, 310):
        if len(blocks(m)) != 2:
            continue
        (p, P), (q, Q) = blocks(m)
        mu = base_index(m)
        assert not pair_cost(m, mu)
        for a, b in product(units(P), units(Q)):
            alpha = base_index(P)[a] - base_index(P)[(a * pow(q, -1, P)) % P]
            beta = base_index(Q)[b] - base_index(Q)[(b * pow(p, -1, Q)) % Q]
            expected = alpha * (int(b == 1) + int(b == Q - 1)) + beta * (
                int(a == 1) + int(a == P - 1)
            )
            assert 2 * mu[crt(m, {p: a, q: b})] == expected
        count += 1
    W = {
        r: (1 if r % 3 == 1 else -1) * (1 if r % 5 in (1, 4) else -1) for r in units(15)
    }
    assert contrast_index(15, ()) == combine((2, W))
    for a in range(-12, 13):
        mu = combine((1, base_index(15)), (a, W))
        assert pair_cost(15, mu)[2] == 4 * abs(a)
        assert sum(mu[r] * W[r] for r in W) == 16 + 8 * a
    print(
        f"Verified the height formula on {count} two-prime moduli and 25 joint tables at 15."
    )


def test_higher():
    key = ((3, 1, -1), (5, 1, -1), (7, 1, -1))
    assert winding(105, 1) == 6 and winding(105, 1, key) == 10
    for m in range(1, 401):
        if m % 105:
            assert not contrast_index(m, key)
    assert sum(abs(x) for x in contrast_index(105, key).values()) == 32
    heights = Counter(height_base(105, r) for r in contrast_index(105, key))
    assert heights == {1: 2, 11: 2, 13: 2, 19: 2}
    assert 11 * 13 * 19 == 2717
    assert winding(15, 1, ()) == winding(15, 1, [(3, 1, 2), (5, 1, 3)]) == 8
    assert winding(35, 1, ()) != winding(35, 1, [(3, 1, 2), (5, 1, 3)])
    # Check the shared sign formula independently of the contrast basis.
    for m in (30, 60, 105, 140, 210, 315, 385, 1155):
        expected = Counter()
        for p, P in blocks(m):
            term = Counter()
            for r in units(m):
                rest = m // P
                if r % P in (1, P - 1) and r % rest in (1, rest - 1):
                    term[r] = (
                        2
                        * (int(r % P == 1) - int(r % P == P - 1))
                        * (1 + int(rest == 2))
                    )
            for q, Q in blocks(m):
                if q == p:
                    continue
                step = next(
                    x for x in units(m) if x % Q == 1 and (x - q) % (m // Q) == 0
                )
                term = combine((1, term), (-1, move(m, term, step)))
            expected.update(term)
        assert expected == base_index(m)
    print("Shared signs on three and four blocks and the 6 -> 10 transition passed.")


if __name__ == "__main__":
    test_earlier()
    test_atoms()
    test_projections()
    test_ranks()
    test_expansion()
    test_minimum()
    test_higher()
