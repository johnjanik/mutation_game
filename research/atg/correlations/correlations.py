"""Signed ATG winding tables on finite unit groups. Python 3.10+, standard library."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import gcd, prod


@lru_cache(None)
def blocks(m):
    """Tuples (prime, full prime power) in the modulus."""
    if m < 1:
        raise ValueError("the modulus must be positive")
    result = []
    p = 2
    while p * p <= m:
        pp = 1
        while m % p == 0:
            m //= p
            pp *= p
        if pp > 1:
            result.append((p, pp))
        p = 3 if p == 2 else p + 2
    if m > 1:
        result.append((m, m))
    return tuple(result)


def divisors(m):
    factors = []
    for p, P in blocks(m):
        terms = [1]
        while terms[-1] < P:
            terms.append(terms[-1] * p)
        factors.append(terms)
    return sorted(prod(values) for values in product(*factors))


def units(m):
    return [u for u in range(m) if gcd(u, m) == 1]


def crt(m, residues, default=1):
    """Use the prime as key. Unspecified blocks take the given default value."""
    return (
        sum(
            residues.get(p, default) * (m // P) * pow(m // P, -1, P)
            for p, P in blocks(m)
        )
        % m
    )


def clean(table):
    return Counter({k: v for k, v in table.items() if v})


def combine(*terms):
    """Signed linear combination. Ordinary Counter addition discards negatives."""
    table = Counter()
    for coefficient, vector in terms:
        for r, x in vector.items():
            table[r] += coefficient * x
    return clean(table)


def move(m, vector, u):
    if gcd(u, m) != 1:
        raise ValueError("multiplication requires a unit")
    return Counter({(u * r) % m: x for r, x in vector.items()})


def reduce_to(d, vector):
    out = Counter()
    for r, x in vector.items():
        out[r % d] += x
    return clean(out)


def g(m, p):
    """Unit part of the positive diagonal scalar p in every block."""
    if p not in dict(blocks(m)):
        raise ValueError("p must be a prime dividing the modulus")
    return crt(m, {p: 1}, p)


def atom(m, contrasts=()):
    """Seed for (p,u,v) differences, with other primes acting by 1 - [g_q]."""
    labels = {}
    for p, u, v in contrasts:
        if p in labels or p < 2 or blocks(p) != ((p, p),) or (u * v) % p == 0 or u == v:
            raise ValueError(
                "use distinct primes and two distinct local units per prime"
            )
        labels[p] = (u, v)
    if not labels.keys() <= dict(blocks(m)).keys():
        return Counter()
    value = Counter({1 % m: 1})
    for p, P in blocks(m):
        if p in labels:
            u, v = labels[p]
            if (u - v) % P == 0:
                return Counter()
            left, right = crt(m, {p: u}), crt(m, {p: v})
        else:
            left, right = 1, g(m, p)
        value = combine((1, move(m, value, left)), (-1, move(m, value, right)))
    return value


def symmetrize_index(m, h):
    """Two copies of the difference between the seed and its sign reversal."""
    return combine((2, h), (-2, move(m, h, -1)))


def base_index(m):
    seeds = [(1, atom(m, [(p, 1, -1)])) for p, _ in blocks(m)]
    return symmetrize_index(m, combine(*seeds))


def contrast_index(m, contrasts):
    return symmetrize_index(m, atom(m, contrasts))


def winding(m, r, contrasts=None):
    """All-prime model, optionally adding one extra displayed seed."""
    blocks(m)
    d = gcd(m, r)
    m, r = m // d, (r // d) % (m // d)
    value = base_index(m)[r]
    if contrasts is not None:
        value += contrast_index(m, contrasts)[r]
    return value


def phi(P):
    return prod((n // p) * (p - 1) for p, n in blocks(P))


def new_rank(m):
    """Total and reflection-odd ranks after fixing every proper divisor."""
    all_rank = trace = 1
    for p, P in blocks(m):
        all_rank *= phi(P) - phi(P // p)
        trace *= int(P <= 2) - int(P // p <= 2)
    return all_rank, (all_rank - trace) // 2


def detail_basis(d):
    """New local unit digits minus a fixed representative of their parent."""
    choices = []
    for p, P in blocks(d):
        parent = P // p
        values = []
        for u in units(P):
            v = 1 if parent == 1 else u % parent
            if u != v:
                values.append((p, u, v))
        choices.append(values)
    return product(*choices)


def synthesize(m, coordinates):
    return combine(
        *((coefficient, atom(m, key)) for key, coefficient in coordinates.items())
    )


def analyze(m, family):
    """Triangular integer expansion of compatible signed data on divisors of m."""
    coordinates = {}
    for d in divisors(m):
        residual = combine((1, family[d]), (-1, synthesize(d, coordinates)))
        for key in detail_basis(d):
            leading = crt(d, {p: u for p, u, _ in key})
            coefficient = residual[leading]
            if coefficient:
                coordinates[key] = coefficient
        if synthesize(d, coordinates) != clean(family[d]):
            raise ValueError(f"inconsistent unit data at modulus {d}")
    return coordinates


@lru_cache(None)
def height_base(m, r):
    """Return exp of the minimum rational log height in a unit residue."""
    if gcd(m, r) != 1:
        raise ValueError("expected a unit")
    if m == 1:
        return 1
    # For a given b take the smallest absolute numerator. Cancelling any
    # common factor preserves the residue and only decreases the height.
    best = m
    for b in range(1, m):
        if b >= best:
            break
        if gcd(b, m) == 1:
            a = r * b % m
            best = min(best, max(b, min(a, m - a)))
    return best


def pair_cost(m, mu):
    """Exact coefficients of log(height base) for the two parity components."""
    if len(blocks(m)) != 2 or move(m, mu, -1) != combine((-1, mu)):
        raise ValueError("expected an odd table and two prime powers")
    (p, P), (_, Q) = blocks(m)
    f = crt(m, {p: -1})
    terms = Counter()
    for r in set(mu) | set(move(m, mu, f)):
        x, y = mu.get(r, 0), mu.get(f * r % m, 0)
        for D, weight in [(Q, abs(x - y)), (P, abs(x + y))]:
            h = height_base(D, r % D)
            if h > 1:
                terms[h] += Fraction(weight, 2)
    return clean(terms)


def demo():
    print("M     index at 1     neutral addition     new odd rank")
    for m in (3, 5, 12, 15, 21, 35, 45, 105):
        print(
            f"{m:<5} {winding(m, 1):>10} {contrast_index(m, ())[1]:>20} {new_rank(m)[1]:>16}"
        )
    for extra in (0, 1):
        mu = combine((1, base_index(15)), (extra, contrast_index(15, ())))
        print(f"M=15: index {mu[1]}, height cost {pair_cost(15, mu)[2]} log(2)")
    triple = [(p, 1, -1) for p in (3, 5, 7)]
    print(
        "Three sign changes at M=105:", winding(105, 1), "->", winding(105, 1, triple)
    )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("modulus", nargs="?", type=int)
    parser.add_argument("residue", nargs="?", default=1, type=int)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--neutral", action="store_true", help="add the empty contrast")
    group.add_argument(
        "--contrast",
        type=int,
        action="append",
        nargs=3,
        metavar=("P", "U", "V"),
        help="repeat to tensor several local differences within one extra seed",
    )
    parser.add_argument(
        "--table", action="store_true", help="show every nonzero unit coefficient"
    )
    args = parser.parse_args()
    if args.modulus is None:
        if args.neutral or args.contrast or args.table:
            parser.error("a modulus is required")
        demo()
        return
    try:
        m = args.modulus
        key = () if args.neutral else args.contrast
        value = winding(m, args.residue, key)
        print(f"Index at {args.residue} modulo {m} = {value}")
        print(f"New odd rank at this modulus = {new_rank(m)[1]}")
        if args.table:
            table = base_index(m)
            if key is not None:
                table = combine((1, table), (1, contrast_index(m, key)))
            print("Nonzero unit entries:", dict(sorted(table.items())))
            if len(blocks(m)) == 2:
                cost = pair_cost(m, table)
                print(
                    "Height cost:",
                    " + ".join(f"{x} log({h})" for h, x in sorted(cost.items())) or "0",
                )
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
