"""Compare ATG one-flip information rates with gravitational entropy in bits.

Uses a physical energy U per ATG unit and a radius R = chi times the
Schwarzschild radius. chi = 1 refers to the black hole area formula.
All constants use SI and the ordinary (unreduced) Planck energy.
"""

from argparse import ArgumentParser
from fractions import Fraction
from math import isfinite, log, log2, pi, sqrt

C = 299_792_458
HBAR = 6.62607015e-34 / (2 * pi)
G = 6.67430e-11  # 2022 CODATA central value
EP = sqrt(HBAR * C**5 / G)
LP = sqrt(HBAR * G / C**3)
BH = 4 * pi / log(2)
DELTA = 2.0**-20
GROUND = 0.5


def bekenstein_bits(energy_j, radius_m):
    return 2 * pi * energy_j * radius_m / (HBAR * C * log(2))


def radius(energy_j):
    return 2 * G * energy_j / C**4


def area_bits(energy_j):
    return 4 * pi * radius(energy_j) ** 2 / (4 * LP**2 * log(2))


def atg_price(t=DELTA):
    return 2 / t**2


def match(t=DELTA, chi=1.0):
    """Physical energy per ATG unit, expressed as a multiple of EP."""
    return sqrt(atg_price(t) / (chi * BH))


def area_increase(k, t=DELTA, g=GROUND):
    """Schwarzschild entropy increase in bits at matched U, affine law."""
    return 2 * k + 4 * (g / t - 1) * k / (sqrt(k + 1) + 1)


def counts(k):
    """Exact direction count by the primorial cutoff, k through 10."""
    if not 1 <= k <= 10:
        raise ValueError("choose a level from 1 to 10")
    bits = 4**k
    n = 2 * bits + 32
    sieve = bytearray(b"\x01") * (n + 1)
    limit = 1 << bits
    product = 1
    r = 0
    for p in range(2, n + 1):
        if not sieve[p]:
            continue
        if p * p <= n:
            sieve[p * p :: p] = b"\x00" * ((n - p * p) // p + 1)
        product *= p
        if product > limit:
            return r
        r += 1
    raise ArithmeticError("prime sieve exhausted")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--slope",
        type=Fraction,
        default=Fraction(1, 2**20),
        help="ATG slope, default 1/1048576",
    )
    parser.add_argument(
        "--unit",
        type=float,
        help="physical energy per ATG unit in Planck energies, default matched",
    )
    parser.add_argument(
        "--chi", type=float, default=1.0, help="R/Rs, use 1 for the black hole area law"
    )
    parser.add_argument("--level", type=int, default=10, choices=range(1, 11))
    args = parser.parse_args()
    try:
        t = float(args.slope)
        chi = args.chi
        if not 0 < t <= GROUND or not (isfinite(chi) and chi >= 1):
            parser.error("use 0 < slope <= 1/2 and finite chi >= 1")
        required = match(t, chi)
        u = required if args.unit is None else args.unit
        if not (isfinite(u) and u > 0):
            parser.error("unit must be finite and positive")
        gamma = atg_price(t)
        cap = BH * chi * u**2
        k = args.level
        r = counts(k)
        print(
            f"Planck energy = {EP:.7g} J    Schwarzschild coefficient = {BH:.11g} bits per EP^2"
        )
        print(f"ATG rate = {gamma:.13g} bits per ATG unit squared")
        print(
            f"Matched U/EP = {required:.10g}    matched physical slope/EP = {required * t:.10g}"
        )
        print(f"Chosen U/EP = {u:.10g}    R/Rs = {chi:.9g}    U = {u * EP:.7g} J")
        print(
            f"Capacity coefficient in ATG units = {cap:.13g}    ATG / capacity = {gamma / cap:.10g}"
        )
        print(
            f"Level k = {k}    directions = {r:,}    ATG label cost = {log2(r):.9g} bits"
        )
        print(f"Total capacity at the ground = {cap * GROUND**2:.12g} bits")
        increase = cap / gamma * area_increase(k, t)
        print(f"Change of capacity for affine law = {increase:.12g} bits")
        if chi == 1:
            print(
                f"Limiting Schwarzschild area step in Planck areas = {4 * log(2) * cap * t * t:.10g}"
            )
        else:
            print("The weak-gravity interpretation requires chi much greater than one.")
        print(
            "Physical comparisons assume the chosen energy and radius identification."
        )
    except (OverflowError, ZeroDivisionError) as exc:
        parser.error(f"parameters outside numeric range ({exc})")


if __name__ == "__main__":
    main()
