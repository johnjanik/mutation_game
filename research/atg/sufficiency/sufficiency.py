#!/usr/bin/env python3
"""Finite arithmetic expectations and recovery costs from ATG note 24.

Only elementary operations on small finite groups are needed. Group orders
and probabilities are exact. Logarithms and depth sums are floating point.
"""

import argparse
from fractions import Fraction
from itertools import combinations, product
from math import fsum, gcd, lcm, log, log1p, log2, prod

MODULUS_LIMIT = 1_000_000
ORDER_LIMIT = 100_000


def powers(m):
    """Return pairs (p, p**a) for the exact prime-power factors of m."""
    if m < 1:
        raise ValueError("The modulus must be positive")
    pairs = []
    p = 2
    while p * p <= m:
        power = 1
        while m % p == 0:
            m //= p
            power *= p
        if power > 1:
            pairs.append((p, power))
        p += 1
    if m > 1:
        pairs.append((m, m))
    return pairs


def generated(m, generators):
    """Generate the subgroup of units mod m by adjoining cyclic factors."""
    if not 2 <= m <= MODULUS_LIMIT:
        raise ValueError(f"Use a modulus between 2 and {MODULUS_LIMIT}")
    group = {1}
    for u in generators:
        u %= m
        if gcd(u, m) != 1:
            raise ValueError(f"{u} is not a unit modulo {m}")
        if u in group:
            continue
        old = frozenset(group)
        x = u
        while x not in old:
            if len(group) + len(old) > ORDER_LIMIT:
                raise ValueError(f"Group order exceeds {ORDER_LIMIT}")
            group.update(x * y % m for y in old)
            x = x * u % m
    return frozenset(group)


def sign_group(law, moduli):
    """Realize sign tuples by CRT. A sign at two needs modulus >= 4."""
    if law not in ("independent", "shared", "parity"):
        raise ValueError("Choose independent, shared or parity")
    if not 2 <= len(moduli) <= 14:
        raise ValueError("Choose 2 to 14 distinct places")
    factors = []
    for n in moduli:
        if not 3 <= n <= MODULUS_LIMIT or len(powers(n)) != 1:
            raise ValueError(f"Use prime powers between 3 and {MODULUS_LIMIT}")
        factors.extend(powers(n))
    if len(set(p for p, _ in factors)) != len(factors):
        raise ValueError("Use distinct primes")
    m = prod(moduli)
    basis = [(m // n) * pow(m // n, -1, n) for n in moduli]
    units = set()
    for signs in product((1, -1), repeat=len(moduli)):
        if law == "parity" and prod(signs) < 0:
            continue
        if law == "shared" and len(set(signs)) != 1:
            continue
        units.add(sum(x * y for x, y in zip(signs, basis)) % m)
    return m, frozenset(units), sorted(factors)


def image(group, n):
    return frozenset(x % n for x in group)


def hull(m, group, observations):
    """Largest subgroup with the same images at the listed divisors of m."""
    if not 2 <= m <= MODULUS_LIMIT or any(n < 2 or m % n for n in observations):
        raise ValueError("Use a small modulus and divisors greater than one")
    images = {n: image(group, n) for n in observations}
    return frozenset(x for x in range(1, m) if gcd(x, m) == 1
                     and all(x % n in values for n, values in images.items()))


def analyze(m, group, factors=None):
    """Compute (12)-(14), (18) for a given subgroup of units mod m."""
    if factors is None:
        factors = powers(m)
    fields = {p: len(image(group, p)) for p, _ in factors}
    local = {n: len(image(group, n)) for _, n in factors}
    phi = prod(n - n // p for p, n in factors)
    product_order = prod(local.values())
    order = len(group)
    d, remainder = divmod(product_order, order)
    if remainder:
        raise ValueError("Joint order must divide product order")
    return dict(modulus=m, order=order, product_order=product_order,
                field_orders=fields, local_orders=local, index=d,
                joint_price=log(phi // order),
                local_price=fsum(log((n - n // p) // local[n])
                                 for p, n in factors),
                nats=log(d), bits=log2(d), half_norm=Fraction(d - 1, d),
                field_sufficient=all(size == 1 for size in fields.values()),
                unique=all(gcd(x, y) == 1 for x, y in combinations(local.values(), 2)),
                dyadic=(order & (order - 1)) == 0)


def shells(first, limit=80):
    """Numerical version of (17) for a one-bit cost exactly at first | n."""
    if first < 2 or not 2 <= limit <= 500:
        raise ValueError("Use first >= 2 and 2 <= limit <= 500")
    weights = []
    period = 1
    for n in range(1, limit + 1):
        period = lcm(period, n)
        weights.append(log1p(1 / n) / period)
    z = fsum(weights)
    a = fsum(weights[first - 1::first]) * log(2) if first <= limit else 0.0
    tail = 2.0 ** (1 - limit)
    return dict(first=first, limit=limit, partial=a / z,
                lower=a / (z + tail), upper=(a + (limit + 2) * tail) / z,
                tail_allowance=(limit + 2) * tail / z)


def display(m, group, factors=None):
    result = analyze(m, group, factors)
    print(f"At modulus {m}, joint order {len(group)}, "
          f"product order {result['product_order']}, index {result['index']}")
    if len(group) <= 32:
        print("Joint residues", *sorted(group))
    print("Local orders by prime power", result["local_orders"])
    print("First-field losses in bits",
          {p: log2(size) for p, size in result["field_orders"].items()})
    print(f"Entropy in nats, joint {result['joint_price']:.12g}, "
          f"sum of local prices {result['local_price']:.12g}")
    print(f"Worst recovery loss {result['nats']:.12g} nats, "
          f"{result['bits']:.12g} bits, half-norm {result['half_norm']}")
    print("First-field sufficient", result["field_sufficient"])
    print("Unique extension at this precision", result["unique"])
    print("Exact dyadic matrix", result["dyadic"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    signs = commands.add_parser("signs", help="compare sign averages by CRT")
    signs.add_argument("law", choices=["shared", "independent", "parity"])
    signs.add_argument("moduli", type=int, nargs="+", metavar="prime_power")
    group = commands.add_parser("group", help="generate a finite averaging group")
    group.add_argument("modulus", type=int)
    group.add_argument("generators", type=int, nargs="+", metavar="unit")
    depth = commands.add_parser("shells", help="estimate weighted one-bit loss")
    depth.add_argument("first", type=int, help="first detecting modulus")
    depth.add_argument("--limit", type=int, default=80)
    args = parser.parse_args()
    try:
        if args.command == "signs":
            display(*sign_group(args.law, args.moduli))
        elif args.command == "group":
            display(args.modulus, generated(args.modulus, args.generators))
        else:
            values = shells(args.first, args.limit)
            print(f"One bit at multiples of {args.first} through shell {args.limit}")
            for key in ("partial", "lower", "upper", "tail_allowance"):
                print(f"{key:16} {values[key]:.16g} nats")
            print("Analytic tail estimates evaluated without outward rounding.")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
