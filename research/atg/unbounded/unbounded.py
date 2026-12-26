"""Finite computations for the unbounded product in ATG note 18.

python3 unbounded.py block 3 10 --frequency 1/2
python3 unbounded.py block 3 1/3
python3 unbounded.py bands 8
"""
from argparse import ArgumentParser
from fractions import Fraction
from math import log, sqrt

SLOPE = Fraction(1, 2**20)
GROUND = Fraction(1, 2)


def occupations(n):
    """Exponents of the prime factors of a small positive integer."""
    if n < 1:
        raise ValueError("expected a positive integer")
    result = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            result[p] = result.get(p, 0) + 1
            n //= p
        p = 3 if p == 2 else p + 2
    if n > 1:
        result[n] = 1
    return result


def corrected(mark, n):
    if occupations(mark) != {mark: 1}:
        raise ValueError("the mark must be a prime")
    if n <= 0:
        raise ValueError("the rational label must be positive")
    return (Fraction(n) * (4 if mark == 2 else mark)).numerator


def band(x):
    """First j >= 1 with |x| <= 2^(4^j), including the right endpoint."""
    x = abs(Fraction(x))
    j, limit = 1, 16
    while x > limit:
        j += 1
        limit = limit**4
    return j


def kappa(n):
    if n < 1:
        raise ValueError("N must be positive")
    return 0 if n == 1 else band(n)


def coefficients(n, compressed=False):
    """Finite Clifford coefficients, before the final slope and phase shift."""
    scale = kappa(n) / log(n) if compressed and n != 1 else 1
    return {p: sqrt(scale * e * log(p)) for p, e in occupations(n).items()}


def action(weights, bits):
    """The signed finite flips, including the parity of frozen bits."""
    bits = frozenset(bits)
    return {bits ^ {p}: (-1)**sum(q < p for q in bits) * w for p, w in weights.items()}


def real_term(frequency, bits, reflected=False, slower=False):
    """R times grading with the copy sign. Use slower=True for the first factor."""
    orientation = 1 if frequency < 0 else -1
    return orientation * (-1)**(len(bits) + reflected) * band(frequency)**(
        0.25 if slower else 0.5)


def energy(level, slope=SLOPE, ground=GROUND):
    if level < 1:
        raise ValueError("the level must be positive")
    return float(ground) + float(slope) * (sqrt(level) - 1)


def band_pair(k):
    """Logarithms suffice, even when the corrected integers are enormous."""
    if k < 1:
        raise ValueError("k must be positive")
    lower_exponent, upper_exponent = 4**(k-1) + 1, 4**k
    lo, hi = sqrt(lower_exponent * log(2)), sqrt(upper_exponent * log(2))
    return lower_exponent, upper_exponent, lo, hi, (hi - lo) / 2


def show_block(r, n, frequency):
    N = corrected(r, n)
    j, k = band(frequency), kappa(N)
    weights, short = coefficients(N), coefficients(N, True)
    print(f"Mark {r}   label {n}   frequency {frequency}")
    print(f"Corrected numerator N = {N}    j = {j}    kappa = {k}    level = {j+k}")
    print("Prime         Raw square       Band square")
    for p, w in weights.items():
        print(f"{p:5d}   {w*w:16.9f}  {short[p]**2:16.9f}")
    if not weights:
        print("No active finite flip.")
    print(f"Original product magnitude       {sqrt(j + log(N)):.12f}")
    print(f"Band product magnitude           {sqrt(j + k):.12f}")
    print(f"Calibrated index magnitude       {energy(j+k):.12f}")
    if n.denominator == 1:
        print(f"Original marked magnitude        {sqrt(log(N)):.12f}")
        print(f"Modified marked magnitude        {float(SLOPE)*sqrt(k):.12f}")
    else:
        print("The label lies outside the integral marked corner.")


def main():
    parser = ArgumentParser(description="Inspect ATG unbounded product blocks.")
    commands = parser.add_subparsers(dest="mode", required=True)
    block = commands.add_parser("block", help="evaluate one rational label")
    block.add_argument("prime", type=int)
    block.add_argument("n", type=Fraction, help="positive rational label")
    block.add_argument("--frequency", type=Fraction, default=Fraction(1, 2))
    pairs = commands.add_parser("bands", help="two distinct marked energies per level")
    pairs.add_argument("count", type=int, help="last k, from 1 through 40")
    args = parser.parse_args()
    if args.mode == "block":
        if not (2 <= args.prime <= 10**6 and 0 < args.n.numerator <= 10**7):
            parser.error("use a prime up to 10^6 and a positive label with numerator up to 10^7")
        try:
            show_block(args.prime, args.n, args.frequency)
        except ValueError as exc:
            parser.error(str(exc))
    else:
        if not 1 <= args.count <= 40:
            parser.error("use 1 through 40 bands")
        print("Mark 2, first real band. Both corrected integers are powers of 2.")
        print(" k   m    low energy       high energy      minimum worst error")
        for k in range(1, args.count + 1):
            _, _, lo, hi, error = band_pair(k)
            print(f"{k:2d} {k+1:3d} {lo:14.8g}    {hi:14.8g}      {error:14.8g}")
        print("Half the separation bounds the error of any common level energy.")


if __name__ == "__main__":
    main()
