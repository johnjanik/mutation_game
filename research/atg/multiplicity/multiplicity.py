"""Ground-window multiplicities for the calibrated ATG contrast family. Python 3.10+."""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import product
from math import gcd, prod

MODELS = ("diagonal", "cancel", "balanced", "aligned", "triple", "neutral")


@cache
def blocks(n):
    """Return the prime powers in the denominator, as pairs (prime, power)."""
    if n <= 0:
        raise ValueError("expected a positive denominator")
    p = 2
    out = []
    while p * p <= n:
        if n % p == 0:
            P = 1
            while n % p == 0:
                n //= p
                P *= p
            out.append((p, P))
        p += 1 if p == 2 else 2
    if n > 1:
        out.append((n, n))
    return tuple(out)


def powerset(seq):
    seq = tuple(seq)
    for flags in product((False, True), repeat=len(seq)):
        yield tuple(q for q, take in zip(seq, flags, strict=True) if take)


def units(B):
    return [u for u in range(B) if gcd(u, B) == 1]


def lift(B, values):
    """Residue with the specified components, using the prime as key."""
    return sum(values[p] * (B // P) * pow(B // P, -1, P) for p, P in blocks(B)) % B


def separation(p, u, v):
    if p < 2 or blocks(p) != ((p, p),) or u == v or u % p == 0 or v % p == 0:
        raise ValueError("a contrast needs a prime and distinct local units")
    d = p
    while (u - v) % d == 0:
        d *= p
    return d


@dataclass(frozen=True)
class Sector:
    changes: tuple[tuple[int, int, int], ...]
    orientation: int = 1

    def __post_init__(self):
        if self.orientation not in (-1, 1) or len(self.changes) != len(
            {p for p, _, _ in self.changes}
        ):
            raise ValueError("use one contrast per marked prime and orientation +/-1")
        for t in self.changes:
            separation(*t)

    @property
    def conductor(self):
        return prod(separation(*t) for t in self.changes)


def sectors(B, model):
    """The active sectors at B. The diagonal contains one contrast per prime."""
    if model not in MODELS:
        raise ValueError("unknown model")
    result = [Sector(((p, 1, -1),)) for p, _ in blocks(B)]
    if model == "cancel":
        result.extend(Sector(((5, 1, -1),), sgn) for sgn in (1, -1))
    if model in ("balanced", "aligned"):
        for sgn in (1, -1 if model == "balanced" else 1):
            result.extend((Sector(((5, 2, 1),), sgn), Sector(((5, -2, -1),), sgn)))
    if model == "triple":
        result.append(Sector(((3, 1, -1), (5, 1, -1), (7, 1, -1))))
    if model == "neutral":
        result.append(Sector(()))
    return [c for c in result if B % c.conductor == 0]


def ground_labels(B, sector):
    """(b, active bits, residue of B*y, orientation) for n=1/b."""
    if B % sector.conductor:
        return
    marked = {p: (u, v) for p, u, v in sector.changes}
    for E in powerset(p for p, _ in blocks(B)):
        a = prod(p for p in E if p not in marked)
        b = B // a
        coordinates = {}
        for p, _ in blocks(B):
            if p in marked:
                coordinates[p] = a * marked[p][int(p in E)]
            else:
                coordinates[p] = a // p if p in E else a
        yield b, E, lift(B, coordinates), sector.orientation * (-1) ** len(E)


def counts(B, active):
    """Threshold ranks of the two signs, including the four position copies."""
    positive, negative = Counter(), Counter()
    for c in active:
        for _, _, u, s in ground_labels(B, c):
            for r, weight in ((u, s), (-u % B, -s)):
                (positive if weight == 1 else negative)[r] += 2
    return positive, negative


def ranks(B, model="diagonal"):
    return counts(B, sectors(B, model))


def total(B, model="diagonal"):
    return sum(sum(v.values()) for v in ranks(B, model))


def cumulative(B, measure):
    scale = 4 * 2 ** len(blocks(B))
    value, rem = divmod(measure(B), scale)
    if rem:
        raise ValueError("total is incompatible with the calibrated family")
    return value


def invert(B, measure):
    """Recover the number of sectors with conductor exactly B from window ranks."""
    return sum(
        (-1) ** len(S) * cumulative(B // prod(S), measure)
        for S in powerset(p for p, _ in blocks(B))
    )


def describe(B, model, table):
    pos, neg = ranks(B, model)

    def read(n):
        return total(n, model)

    print(
        f"{model}, B={B}. N={read(B)}, cumulative={cumulative(B, read)}, new={invert(B, read)}."
    )
    print(
        f"At 1: positive={pos[1 % B]}, negative={neg[1 % B]}, index={pos[1 % B] - neg[1 % B]}."
    )
    if table:
        print("    u     n+     n-  count  index")
        for u in units(B):
            print(
                f"{u:5d} {pos[u]:6d} {neg[u]:6d} {pos[u] + neg[u]:6d} {pos[u] - neg[u]:6d}"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("denominator", nargs="?", type=int)
    parser.add_argument("--model", choices=MODELS, default="diagonal")
    parser.add_argument("--table", action="store_true", help="show all unit residues")
    args = parser.parse_args()
    if args.denominator is None:
        for model in MODELS:
            for B in (5, 15, 105):
                describe(B, model, False)
    elif args.denominator < 1:
        parser.error("denominator must be positive")
    else:
        describe(args.denominator, args.model, args.table)


if __name__ == "__main__":
    main()
