"""Exact tests of modular equivalence and diagonal completion. Python 3.10+."""

import argparse
from fractions import Fraction as Q
from itertools import combinations, product
from math import gcd, log2, prod


def table(a):
    """Admissible table modulo 15, ordered by residues at 3 and 5."""
    return [[6 + a, 2 - a, -2 - a, 2 + a], [-2 - a, 2 + a, -2 + a, -6 - a]]


def reference(d, uniform=False):
    """Even distribution from the diagonal signs, or uniform on all units."""
    residues = units(d)
    if uniform:
        return [Q(1, len(residues))] * len(residues)
    return [Q((x == 1) + (x == d - 1), 2) for x in residues]


def border(matrix, left, right):
    if len(left) != len(matrix) or any(len(row) != len(right) for row in matrix):
        raise ValueError("wrong reference size")
    return [[0, *right]] + [[u, *row] for u, row in zip(left, matrix, strict=True)]


def rank(rows):
    """Exact rational elimination on dense rows or sparse dictionaries."""
    basis = {}
    for row in rows:
        entries = row.items() if isinstance(row, dict) else enumerate(row)
        current = {j: Q(x) for j, x in entries if x}
        while current:
            j = min(current)
            x = current[j]
            if j not in basis:
                basis[j] = {k: y / x for k, y in current.items()}
                break
            for k, y in basis[j].items():
                z = current.get(k, 0) - x * y
                if z:
                    current[k] = z
                else:
                    current.pop(k, None)
    return len(basis)


def projector_map(a):
    w = [1, -1, -1, 1]
    return [
        [int(i == j) + Q(a) * x * y / 8 for j, y in enumerate(w)]
        for i, x in enumerate(w)
    ]


def matmul(left, right):
    return [
        [
            sum(u * v for u, v in zip(row, col, strict=True))
            for col in zip(*right, strict=True)
        ]
        for row in left
    ]


def smith_two(matrix):
    """Full row rank two. The determinantal divisors give the Smith pair."""
    x, y = matrix
    first = gcd(*x, *y)
    second = gcd(
        *(x[i] * y[j] - x[j] * y[i] for i, j in combinations(range(len(x)), 2))
    )
    if not first or not second:
        raise ValueError("expected full row rank two")
    return first, second // first


def pair(a):
    matrix = table(a)
    raw = rank(matrix)
    diagonal = rank(border(matrix, reference(3), reference(5)))
    uniform = rank(border(matrix, reference(3, True), reference(5, True)))
    return matrix[0][0], raw, diagonal, uniform, 4 * abs(a), smith_two(matrix)


def units(m):
    return [i for i in range(m) if gcd(i, m) == 1]


def height_base(m, u):
    if m < 2 or gcd(m, u) != 1:
        raise ValueError("expected a unit at a modulus >= 2")
    best = m
    for b in range(1, m):
        if b >= best:
            break
        if gcd(b, m) == 1:
            residue = (b * u) % m
            best = min(best, max(b, min(residue, m - residue)))
    return best


def unit_tuples(primes):
    return list(product(*(units(p) for p in primes)))


def table_vector(primes, correction):
    """Candidate examples, independently of the transfer matrix."""
    if primes == (3, 5):
        X = table(correction)
        return {pt: X[pt[0] - 1][pt[1] - 1] for pt in unit_tuples(primes)}
    if primes != (3, 5, 7):
        raise ValueError("example supports 15 or 105")
    # Directly enumerate marked signs and the remaining numerator choices.
    vector = {pt: 0 for pt in unit_tuples(primes)}
    for mark in primes:
        others = [p for p in primes if p != mark]
        for mask in product((0, 1), repeat=len(others)):
            active = {q for q, v in zip(others, mask, strict=True) if v}
            n = prod(active)
            for flip, orientation in product((1, -1), repeat=2):
                pt = tuple(
                    orientation
                    * (n // p if p in active else n)
                    * (flip if p == mark else 1)
                    % p
                    for p in primes
                )
                vector[pt] += 2 * orientation * flip * (-1) ** len(active)
    for pt in vector:
        vector[pt] += (
            4
            * correction
            * prod(
                int(x == 1) - int(x == p - 1) for p, x in zip(primes, pt, strict=True)
            )
        )
    return vector


def transfer_rows(primes, vector):
    """Build the full integer block matrix of equation (6) without Schur elimination."""
    group = unit_tuples(primes)
    d = len(group)
    s = len(primes)
    positions = {g: i for i, g in enumerate(group)}
    internal = 2 * (s + 1) * d
    rows = [{} for _ in range(internal + d)]

    def add(i, j, value):
        rows[i][j] = rows[i].get(j, 0) + value

    def translated(g, h):
        return positions[tuple(x * y % p for x, y, p in zip(g, h, primes, strict=True))]

    for i in range(internal):
        add(i, i, 1)
    for t, p in enumerate(primes):
        old = 2 * d * t
        new = old + 2 * d
        step = tuple(1 if q == p else p % q for q in primes)
        sign = tuple(q - 1 if q == p else 1 for q in primes)
        for j, g in enumerate(group):
            for offset in (0, d):
                add(new + offset + j, old + offset + j, -1)
                add(new + offset + translated(g, step), old + offset + j, 1)
            add(new + d + j, old + j, -1)
            add(new + d + translated(g, sign), old + j, 1)
    for j, g in enumerate(group):
        add(j, internal + j, 1)
        add(internal + j, internal - d + j, 2)
        add(internal + translated(g, (-1,) * s), internal - d + j, -2)
        for h, v in vector.items():
            if v:
                add(internal + translated(g, h), internal + j, v)
    return rows


def show():
    print("   a   index  raw rank  diagonal  uniform  cost/log2   Smith pair")
    for a in (-8, -4, -2, 0, 2, 4):
        index, raw, diag, uni, cost, smith = pair(a)
        print(f"{a:4} {index:7} {raw:9} {diag:9} {uni:8} {cost:10}   {smith}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode")
    p = commands.add_parser("pair", help="raw and bordered tables modulo 15")
    p.add_argument("a", type=int)
    t = commands.add_parser(
        "transfer", help="exact full matrix rank at modulus 15 or 105"
    )
    t.add_argument("modulus", type=int, choices=(15, 105))
    t.add_argument(
        "coefficient", type=int, help="a at 15, or number of triple corrections at 105"
    )
    h = commands.add_parser("height", help="separate and combined residue labels")
    for name in ("modulus", "residue", "power"):
        h.add_argument(name, type=int)
    args = parser.parse_args()
    if args.mode == "pair":
        index, raw, diag, uni, cost, smith = pair(args.a)
        print(*table(args.a), sep="\n")
        print(f"Index at 1 = {index}, cost = {cost} log(2), Smith pair = {smith}")
        print(f"Ranks: raw {raw}, diagonal {diag}, uniform {uni}")
        print(f"Diagonal completion costs {log2(diag):.9g} bits per copy")
        if args.a % 2:
            print("Formal admissible table. The construction only certifies even a.")
    elif args.mode == "transfer":
        primes = (3, 5) if args.modulus == 15 else (3, 5, 7)
        vector = table_vector(primes, args.coefficient)
        rows = transfer_rows(primes, vector)
        r = rank(rows)
        print(f"Index at 1 = {vector[(1,) * len(primes)]}")
        print(
            f"Size = {len(rows)}, rank = {r}, excess = {r - (len(rows) - len(vector))}"
        )
    elif args.mode == "height":
        m, u, n = args.modulus, args.residue, args.power
        if m < 2 or gcd(m, u) != 1 or n <= 0:
            parser.error("expected modulus >= 2, unit residue and positive power")
        print(f"Separate labels: {n} log({height_base(m, u)})")
        print(f"Product residue: log({height_base(m, pow(u, n, m))})")
    else:
        show()


if __name__ == "__main__":
    main()
