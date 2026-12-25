"""Exact finite tests of the product, parity and reconstruction arguments."""

from collections import Counter
from itertools import permutations, product
from math import prod
from pathlib import Path
from runpy import run_path

from leibniz import (
    add,
    blind_orbits,
    blocks,
    cases,
    difference,
    embed_unit,
    even_shift,
    factors,
    height_base,
    index,
    multiply,
    pair_cost,
    parity,
    point,
    product_rule,
    recover,
    reflect,
    sign,
    translate,
    units,
)


def check_bits():
    count = 0
    for P in range(2, 70):
        if len(blocks(P)) != 1:
            continue
        hits = []
        for a, b in product(units(P), repeat=2):
            T = add((1, point(P, a)), (-1, point(P, b)))
            if reflect(P, T) == add((4, sign(P))):
                hits.append((a, b))
            count += 1
        assert hits == [(1, P - 1)]
    for k in range(-4, 5):
        T = add((1, sign(5)), (k, even_shift(5, 2, 1)))
        assert sum(map(abs, T.values())) >= (4 if k else 2)
        assert reflect(5, T) == reflect(5, sign(5))
        assert index(15, "five", k)[1] == 6 - 4 * k
        assert pair_cost(15, index(15, "five", k)) == Counter({2: 16 * abs(k)})
        assert index(15, "ordinary", k)[1] == 6 + 2 * k
        assert pair_cost(15, index(15, "ordinary", k)) == Counter({2: 8 * abs(k)})
    print(f"Checked saturation for {count} labelled bits, plus both mod-15 families.")


def expanded(m, terms):
    """Independent direct expansion. Each product uses its signed labels."""
    entries = []
    for B, T in terms:
        entries.append([(u, x, k) for k, A in enumerate((B, T)) for u, x in A.items()])
    coeff = [Counter() for _ in range(len(terms) + 1)]
    for cells in product(*entries):
        r = prod(v[0] for v in cells) % m
        coeff[sum(v[2] for v in cells)][r] += prod(v[1] for v in cells)
    return coeff


def push(d, f):
    out = Counter()
    for u, x in f.items():
        out[u % d] += x
    return out


def check_product():
    projections = 0
    for mode in ("base", "five", "thirteen", "ordinary"):
        data = {}
        for m in range(1, 665):
            terms = list(factors(m, *cases(mode)).values())
            raw = expanded(m, terms)
            data[m] = raw
            assert product_rule(m, terms) == tuple(
                raw[:2] if terms else [raw[0], Counter()]
            )
            if m in (15, 65, 105, 210, 663):
                for ordered in permutations(terms):
                    for j in range(len(terms) + 1):
                        A, DA = product_rule(m, ordered[:j])
                        B, DB = product_rule(m, ordered[j:])
                        assert multiply(m, A, B) == raw[0]
                        assert (
                            add((1, multiply(m, DA, B)), (1, multiply(m, A, DB)))
                            == raw[1]
                        )
                        assert add(
                            (1, multiply(m, reflect(m, DA), B)),
                            (1, multiply(m, A, reflect(m, DB))),
                        ) == reflect(m, raw[1])
            for q, _ in blocks(m):
                d = m // q
                for j, f in enumerate(raw):
                    expected = data[d][j] if j < len(data[d]) else Counter()
                    if d % q:
                        expected = add((1, expected), (-1, translate(d, q, expected)))
                    assert push(d, f) == expected, (mode, m, q, j)
                    projections += 1
    print(
        f"Direct expansion and {projections} coefficient projections through 664 passed."
    )


def varied(P):
    # A deterministic, coherent local perturbation at every prime.
    p = blocks(P)[0][0]
    return even_shift(P, 1 + p, 1) if p == 2 else even_shift(P, 2, 1)


def mixed_index(m):
    changes = {p: varied for p, _ in blocks(m)}
    return reflect(m, product_rule(m, factors(m, changes).values())[1])


def check_pairs(prior):
    count = 0
    ranks = Counter()
    for m in range(2, 360):
        if len(blocks(m)) != 2:
            continue
        (p, P), (q, Q) = blocks(m)
        original = index(m)
        mu = mixed_index(m)
        delta = add((1, mu), (-1, original))
        dP = add((1, varied(P)), (-1, translate(P, q, varied(P))))
        dQ = add((1, varied(Q)), (-1, translate(Q, p, varied(Q))))
        if Q > 2:
            assert difference(P, Q, delta) == dP
        if P > 2:
            assert difference(Q, P, delta) == dQ
        for r in units(m):
            assert delta[r] == 2 * (
                dP[r % P] * sign(Q)[r % Q] + sign(P)[r % P] * dQ[r % Q]
            )
        expected = Counter()
        for D, E, T in ((P, dP, Q), (Q, dQ, P)):
            for r, x in E.items():
                b = height_base(D, r)
                if b > 1:
                    expected[b] += 2 * sum(map(abs, sign(T).values())) * abs(x)
        assert pair_cost(m, mu) == expected
        assert bool(delta) == any(expected.values()), (m, delta, expected)
        if prior:
            ref = prior["reference"]
            X = [
                [mu[(embed_unit(m, P, u) * embed_unit(m, Q, v)) % m] for v in units(Q)]
                for u in units(P)
            ]
            r = prior["rank"](prior["border"](X, ref(P), ref(Q)))
            assert r == 2 + int(bool(dP and Q > 2)) + int(bool(dQ and P > 2))
            ranks[r] += 1
        count += 1
    if prior:
        assert set(ranks) == {2, 3, 4}
    print(
        f"Pair formula and cost at {count} moduli. Completed rank counts {dict(ranks)}."
    )


def check_recovery():
    recovered = 0
    for P in range(2, 51):
        if len(blocks(P)) == 1:
            assert recover(P, mixed_index) == varied(P)
            recovered += 1
    for mode, P in (("five", 5), ("five", 25), ("thirteen", 13)):
        assert recover(P, lambda m, mode=mode: index(m, mode)) == cases(mode)[0][
            blocks(P)[0][0]
        ](P)
    assert blind_orbits(13, [3, 17]) == [[1, 3, 4, 9, 10, 12], [2, 5, 6, 7, 8, 11]]
    assert len(blind_orbits(13, [3, 17, 5])) == 1
    for P in (3, 5, 7):
        assert len(blind_orbits(P, [q for q in (3, 5, 7) if q != P])) == 1
    assert len(blind_orbits(2, [3])) == 1
    for P in (4, 8, 9, 13, 16, 25):
        for partners in ([3, 17], [5, 7], [11, 13]):
            selected = [q for q in partners if P % q]
            orbits = blind_orbits(P, selected)
            assert sorted(u for orbit in orbits for u in orbit) == units(P)
            assert len({len(orbit) for orbit in orbits}) == 1
            for orbit in orbits:
                for q in [-1, *selected]:
                    assert {(u * q) % P for u in orbit} == set(orbit)
    print(f"Reconstructed local coefficients at {recovered} prime powers through 50.")


def all_odd(m, f):
    for _, P in blocks(m):
        f = parity(m, P, f, True)
    return f


def check_higher():
    for m in (3, 13, 17, 39, 51, 221):
        assert index(m, "thirteen") == index(m)
    m = 663
    assert index(m)[1] == 6 and index(m, "thirteen")[1] == 8
    change = add((1, index(m, "thirteen")), (-1, index(m)))
    assert len(change) == 96
    N = reflect(51, product_rule(51, factors(51).values())[0])
    assert N[1] == 2 and len(N) == 8
    E = cases("thirteen")[0][13](13)
    assert all(change[r] == E[r % 13] * N[r % 51] for r in units(m))
    assert (index(65)[1], index(65, "thirteen")[1]) == (4, 8)
    for m in (15, 35, 45, 105, 165, 195, 231, 385, 663):
        for candidate in (mixed_index(m), index(m, "five"), index(m, "thirteen")):
            assert all_odd(m, candidate) == all_odd(m, index(m))
    C = Counter({r: 4 * prod(sign(p)[r % p] for p in (3, 5, 7)) for r in units(105)})
    assert C[1] == 4 and C == all_odd(105, C)
    assert all(push(d, C) == Counter() for d in (15, 21, 35))
    print("Triple at 663 and obstruction at 105 passed.")


def check_previous(old):
    for m in range(1, 665):
        base = old["base_index"](m)
        assert index(m) == base
        for mode, keys in (
            ("five", [[(5, 2, 1)], [(5, -2, -1)]]),
            (
                "thirteen",
                [
                    [(13, sgn * u, sgn * v)]
                    for sgn in (1, -1)
                    for u, v in ((1, 2), (3, 5), (4, 6))
                ],
            ),
            ("ordinary", [[(5, 1, 2), (p, 1, -1)] for p, _ in blocks(m) if p != 5]),
        ):
            expected = old["combine"](
                (1, base), *((1, old["contrast_index"](m, key)) for key in keys)
            )
            assert index(m, mode) == expected, (m, mode)
            if len(blocks(m)) == 2:
                assert pair_cost(m, expected) == old["pair_cost"](m, expected)
    print(
        "All four models agree with the earlier operator contrast calculator through 664."
    )


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    previous = root / "correlations" / "correlations.py"
    comparison = root / "comparison" / "comparison.py"
    check_bits()
    check_product()
    check_pairs(run_path(str(comparison)) if comparison.exists() else None)
    check_recovery()
    check_higher()
    if previous.exists():
        check_previous(run_path(str(previous)))
    if not (previous.exists() and comparison.exists()):
        print("Missing sibling calculator. Some cross-version checks skipped.")
