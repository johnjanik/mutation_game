"""First derivatives of signed Euler products on unit groups. Python 3.10+."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import gcd


@lru_cache(None)
def blocks(m):
    """Full prime powers with their underlying primes."""
    if m < 1:
        raise ValueError("the modulus must be positive")
    result = []
    p = 2
    while p * p <= m:
        if m % p == 0:
            P = 1
            while m % p == 0:
                m //= p
                P *= p
            result.append((p, P))
        p += 1 if p == 2 else 2
    if m > 1:
        result.append((m, m))
    return tuple(result)


def units(m):
    return [r for r in range(m) if gcd(m, r) == 1]


def add(*terms):
    """Sum of scaled signed distributions. Keep negative coefficients."""
    out = Counter()
    for a, f in terms:
        for u, x in f.items():
            out[u] += a * x
    return Counter({u: x for u, x in out.items() if x})


def point(m, u):
    if gcd(m, u) != 1:
        raise ValueError(f"{u} is not a unit at modulus {m}")
    return Counter({u % m: 1})


def translate(m, u, f):
    if gcd(m, u) != 1:
        raise ValueError("translation requires a unit")
    return Counter({u * x % m: a for x, a in f.items()})


def multiply(m, f, h):
    return add(*[(a, translate(m, u, h)) for u, a in f.items()])


def embed_unit(m, P, u):
    """Lift u at P and 1 on the complementary blocks."""
    rest = m // P
    return (1 + rest * ((u - 1) * pow(rest, -1, P) % P)) % m


def embed(m, P, f):
    return add(*[(a, point(m, embed_unit(m, P, u))) for u, a in f.items()])


def sign(P):
    return add((1, point(P, 1)), (-1, point(P, -1)))


def even_shift(P, u, v):
    """[u]+[-u]-[v]-[-v]. Also works at the coincident signs modulo 2."""
    return add(*[(a, point(P, t)) for a, x in ((1, u), (-1, v)) for t in (x, -x)])


def cases(mode, amount=1):
    """Return prime-indexed changes to marked and ordinary factors."""
    if mode == "base":
        return {}, {}
    if mode == "five":
        return {5: lambda P: add((amount, even_shift(P, 2, 1)))}, {}
    if mode == "thirteen":
        return {
            13: lambda P: add(
                *[(amount, even_shift(P, u, v)) for u, v in ((1, 2), (3, 5), (4, 6))]
            )
        }, {}
    if mode == "ordinary":
        return {}, {5: lambda P: add((amount, point(P, 1)), (-amount, point(P, 2)))}
    raise ValueError("unknown example")


def factors(m, marked=None, ordinary=None):
    """B and T in the group ring at the fixed ambient modulus."""
    marked = marked or {}
    ordinary = ordinary or {}
    result = {}
    for p, P in blocks(m):
        J = point(m, 1)
        g = (p + (1 - p) * (m // P) * pow(m // P, -1, P)) % m
        B = add((1, J), (-1, point(m, g)))
        if p in ordinary:
            change = ordinary[p](P)
            if sum(change.values()):
                raise ValueError("ordinary correction needs zero total")
            B = add((1, B), (1, embed(m, P, change)))
        T = sign(P)
        if p in marked:
            change = marked[p](P)
            if sum(change.values()) or change != translate(P, -1, change):
                raise ValueError("marked correction must be even and have zero total")
            T = add((1, T), (1, change))
        result[p] = B, embed(m, P, T)
    return result


def product_rule(m, terms):
    """Constant and first-order coefficient. Updates use the old constant."""
    constant, first = point(m, 1), Counter()
    for B, T in terms:
        first = add((1, multiply(m, first, B)), (1, multiply(m, constant, T)))
        constant = multiply(m, constant, B)
    return constant, first


def reflect(m, value):
    return add((2, value), (-2, translate(m, -1, value)))


def index(m, mode="base", amount=1):
    components = factors(m, *cases(mode, amount))
    return reflect(m, product_rule(m, components.values())[1])


def parity(m, P, f, odd):
    return add(
        (Fraction(1, 2), f),
        (Fraction(-1 if odd else 1, 2), translate(m, embed_unit(m, P, -1), f)),
    )


def height_base(P, u):
    """Exponential of the least rational logarithmic height of a unit."""
    if gcd(u, P) != 1 or P <= 1:
        raise ValueError("expected a unit and a modulus greater than one")
    best = P
    for b in range(1, P):
        if b >= best:
            break
        if gcd(b, P) == 1:
            a = b * u % P
            best = min(best, max(b, min(a, P - a)))
    return best


def pair_cost(m, value):
    if len(blocks(m)) != 2 or translate(m, -1, value) != add((-1, value)):
        raise ValueError("expected a signed odd table on two prime powers")
    cost = Counter()
    for _, P in blocks(m):
        for u, x in parity(m, P, value, False).items():
            h = height_base(P, u)
            if h > 1:
                cost[h] += abs(x)
    return cost


def difference(P, Q, error):
    """Read (1-[q])e_P from the even-in-P part of a pair correction."""
    if Q <= 2 or gcd(P, Q) != 1 or len(blocks(P)) != 1 or len(blocks(Q)) != 1:
        raise ValueError("use distinct prime powers and Q greater than 2")
    section = parity(P * Q, P, error, False)
    return Counter(
        {r: x / 2 for r in units(P) if (x := section[embed_unit(P * Q, P, r)])}
    )


def recover(P, read):
    """Recover the marked correction from a finite set of observed pairs.

    read(m) returns the full unit index at m, using ordinary factors B.
    The consistency of an arbitrary input must be checked separately.
    """
    if len(blocks(P)) != 1:
        raise ValueError("P must be a prime power")
    data = {}
    total = Counter()
    for g in units(P):
        prefix = 1
        for q, D in blocks(g):
            if q not in data:
                Q = 4 if q == 2 else q
                observed = read(P * Q)
                data[q] = difference(P, Q, add((1, observed), (-1, index(P * Q))))
            while D > 1:
                total = add((1, total), (1, translate(P, prefix, data[q])))
                prefix = prefix * q % P
                D //= q
    return add((Fraction(1, len(units(P))), total))


def blind_orbits(P, partners):
    """Orbits under -1 and the supplied partner primes."""
    if len(blocks(P)) != 1:
        raise ValueError("P must be a prime power")
    if any(q < 2 or gcd(q, P) != 1 or blocks(q) != ((q, q),) for q in partners):
        raise ValueError("each partner must be a different prime from the base of P")
    todo = set(units(P))
    orbits = []
    while todo:
        orbit = {min(todo)}
        frontier = orbit.copy()
        while frontier:
            a = frontier.pop()
            for u in [-1, *partners]:
                b = a * u % P
                if b not in orbit:
                    orbit.add(b)
                    frontier.add(b)
        orbits.append(sorted(orbit))
        todo -= orbit
    return orbits


def readout(m, mode, amount=1, table=False):
    base = index(m)
    mu = index(m, mode, amount)
    delta = add((1, mu), (-1, base))
    print(
        f"M={m}, {mode} x {amount}. Index at 1: {base[1 % m]} -> {mu[1 % m]}. Changed unit cells: {len(delta)}."
    )
    if len(blocks(m)) == 2:
        print(
            "Height penalty:",
            " + ".join(f"{x} log({h})" for h, x in sorted(pair_cost(m, mu).items()))
            or "0",
        )
        if table:
            (_, P), (_, Q) = blocks(m)
            print(f"Rows at {P}, columns at {Q}: {units(Q)}")
            for r in units(P):
                print(
                    r,
                    [
                        mu[embed_unit(m, P, r) * embed_unit(m, Q, s) % m]
                        for s in units(Q)
                    ],
                )
    elif table:
        print("Nonzero changes by residue:", dict(sorted(delta.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command")
    options = ("base", "five", "thirteen", "ordinary")
    p = command.add_parser("index", help="evaluate a first derivative on unit residues")
    p.add_argument("m", type=int)
    p.add_argument("mode", choices=options)
    p.add_argument("--amount", type=int, default=1)
    p.add_argument("--table", action="store_true")
    p = command.add_parser(
        "recover", help="read a local change from all required pairs"
    )
    p.add_argument("P", type=int)
    p.add_argument("mode", choices=options[:3])
    p = command.add_parser("orbits", help="list unit orbits for given partner primes")
    p.add_argument("P", type=int)
    p.add_argument("partners", nargs="+", type=int)
    args = parser.parse_args()
    try:
        if args.command == "index":
            readout(args.m, args.mode, args.amount, args.table)
        elif args.command == "recover":
            e = recover(args.P, lambda m: index(m, args.mode))
            print("Recovered local change:", {u: str(x) for u, x in sorted(e.items())})
        elif args.command == "orbits":
            sets = blind_orbits(args.P, args.partners)
            print("Orbits:", sets)
            print("Dimension undetected:", len(sets) - 1)
        else:
            for mode in options:
                readout(15 if mode != "thirteen" else 663, mode)
            for m in (39, 51, 221, 65):
                readout(m, "thirteen")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
