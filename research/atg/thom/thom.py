"""Integral cylinder coordinates and Connes-Thom pairings for ATG note 17.

Examples: python3 thom.py 15 1
          python3 thom.py 15 1 --subtract 3 1
          python3 thom.py 105 1 --scale 2
Only the Python standard library is needed.
"""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import product
from math import gcd, prod


@lru_cache(maxsize=4096)
def factors(m):
    """Prime and exact prime power pairs for a small positive modulus."""
    if m < 1:
        raise ValueError("the modulus must be positive")
    result = []
    p = 2
    while p*p <= m:
        power = 1
        while m % p == 0:
            m //= p
            power *= p
        if power > 1:
            result.append((p, power))
        p = 3 if p == 2 else p + 2
    if m > 1:
        result.append((m, m))
    return tuple(result)


def combine(*terms):
    """Linear combination of signed sparse coordinates, retaining negatives."""
    out = Counter()
    for scalar, coords in terms:
        for key, value in coords.items():
            out[key] += scalar * value
    return {key: out[key] for key in sorted(out) if out[key]}


def cylinder(m, r):
    """Coordinates of 1_(r+m Zhat) in the coinvariant basis of note 17."""
    if m < 1:
        raise ValueError("the modulus must be positive")
    return dict(_cylinder(m, r % m))


@lru_cache(maxsize=8192)
def _cylinder(m, r):
    # Freeze cached results. Each step lowers the modulus or removes one
    # omitted digit at the same modulus, without changing the other digits.
    g = gcd(m, r)
    if g > 1:
        return _cylinder(m // g, r // g)
    for p, pk in factors(m):
        step = pk // p
        if r % pk < pk - step:
            continue
        parent = m // p
        terms = [(1, cylinder(parent, r))]
        if step == 1:
            # Removing the nonunit child dilates the remaining coordinates.
            shifted = r * pow(p, -1, parent) if parent > 1 else 0
            terms.append((-1, cylinder(parent, shifted)))
        other = m // pk
        lift = other * pow(other, -1, pk)
        # At depth one the zero child was already removed above.
        for j in range(1, p - int(step == 1)):
            terms.append((-1, cylinder(m, r - j * step * lift)))
        return tuple(combine(*terms).items())
    return (((m, r), 1),)


def reflect(coords):
    """Finite involution y -> -y, without reversing the real coordinate."""
    return combine(*((c, cylinder(m, -r)) for (m, r), c in coords.items()))


@lru_cache(maxsize=8192)
def marked(m, r):
    """Seed h on a unit cylinder, with the mark and all other bits summed.

    For a unit output the integer a is square-free, coprime to the mark.
    Every ordinary prime dividing a must have its division bit switched on.
    """
    total = 0
    local = factors(m)
    for mark, _ in local:
        others = [p for p, _ in local if p != mark]
        for flags in product((0, 1), repeat=len(others)):
            a = prod(p for p, flag in zip(others, flags) if flag)
            for sign in (1, -1):
                for p, pk in local:
                    y = sign * a if p == mark else (a // p if a % p == 0 else a)
                    if (y - r) % pk:
                        break
                else:
                    total += sign * (-1)**sum(flags)
    return total


def pairing(coords):
    return sum(c * marked(m, r) for (m, r), c in coords.items())


def transfer(coords):
    """Regular transfer of a positive-real suspension in adelic K_1."""
    return combine((1, coords), (-1, reflect(coords)))


def display(coords):
    if not coords:
        return "0"
    parts = []
    for (m, r), c in coords.items():
        sign = (" - " if parts else "-") if c < 0 else (" + " if parts else "")
        size = "" if abs(c) == 1 else str(abs(c)) + "*"
        label = "[all]" if m == 1 else f"[{r} mod {m}]"
        parts.append(sign + size + label)
    return "".join(parts)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("M", type=int, help="residue modulus")
    parser.add_argument("R", type=int, help="residue")
    parser.add_argument("--subtract", nargs=2, type=int, metavar=("N", "S"),
                        help="subtract a second cylinder S modulo N")
    parser.add_argument("--scale", type=int, default=1, help="dilate both cylinders")
    args = parser.parse_args()
    inputs = [(1, args.M, args.R)]
    if args.subtract:
        inputs.append((-1, *args.subtract))
    if args.scale < 1 or any(m < 1 or m * args.scale > 10000 for _, m, _ in inputs):
        parser.error("use a positive scale and scaled moduli between 1 and 10000")
    coords = combine(*((c, cylinder(m, r)) for c, m, r in inputs))
    scaled = combine(*((c, cylinder(args.scale*m, args.scale*r)) for c, m, r in inputs))
    reflected = reflect(coords)
    moved = transfer(coords)
    print("Integral coordinates, labelled by residue cylinders")
    print("  Input        ", display(coords))
    print("  Reflection   ", display(reflected))
    print("  Transfer     ", display(moved))
    if args.scale != 1:
        print(f"  Dilation by {args.scale} preserves coordinates: {coords == scaled}")
    print(f"Marked even index                        {pairing(coords):5d}")
    print(f"Reflected even index                     {pairing(reflected):5d}")
    print(f"Induced class on the adelic algebra      {pairing(moved):5d}")
    print(f"Full self-dual winding index             {2*pairing(moved):5d}")


if __name__ == "__main__":
    main()
