"""Explore numerical energy laws above the same dimensionless ATG bands.

All arithmetic reconstruction of rational ratios uses exact integers. Floating
point is used for display, analytic bounds and the illustrative real spectra.
"""

import argparse
from fractions import Fraction
from math import gcd, isqrt, log, pi, sin, sqrt

GAP = Fraction(1, 2)
DELTA = Fraction(1, 2**20)
COST = 278920


def check_positive(value, label):
    if value <= 0:
        raise ValueError(f"{label} must be positive")


def affine_excess(m, t=DELTA):
    """E_m - E_1 for the affine law."""
    check_positive(m, "level")
    return float(t) * (sqrt(m) - 1)


def graded_excess(m, s=DELTA, g=GAP):
    """Rationalized square root avoids subtracting two nearly equal energies."""
    check_positive(m, "level")
    check_positive(g, "ground magnitude")
    q = float(s) ** 2 * (m - 1)
    return q / (sqrt(float(g) ** 2 + q) + float(g))


def spacing(m, t=DELTA):
    check_positive(m, "level")
    return float(t) / (sqrt(m + 1) + sqrt(m))


def level_count(prefix, steps, q):
    """Count E_m <= g + t*steps after a square-root prefix of length prefix.

    The new exponent is 1/(2q). Taking an even power makes the boundary
    rational so the count includes an exact equality at the cutoff.
    """
    check_positive(prefix, "prefix length")
    check_positive(q, "half reciprocal exponent")
    if steps < 0:
        raise ValueError("expected a nonnegative cutoff in slope units")
    square = (1 + Fraction(steps)) ** 2
    if square <= prefix:
        return int(square)
    return int(square**q / prefix ** (q - 1))


def safe_bound(t=DELTA, g=GAP):
    if not 0 < t <= g:
        raise ValueError("expected 0 < t <= g")
    return COST * float(t) + sqrt(2) * float(g - t)


def edge_bound(eps=1 / 8):
    if not 0 < eps <= 1:
        raise ValueError("packet width must be in (0,1]")
    x = pi * eps / 2
    return eps / 2 * (sin(x) / x) ** 2 - 4 * pi**2 * eps**3 / 3


def primitive_pair(ratio, k):
    """Reduced diagonal entries for the ratio E_((k+1)^2) / E_1."""
    check_positive(ratio, "slope to ground ratio")
    check_positive(k, "square step")
    z = 1 + k * Fraction(ratio)
    return z.denominator, z.numerator


def determinant(ratio, k):
    x, y = primitive_pair(ratio, k)
    return x * y


def recover(first, second):
    """Recover t/g from two primitive determinants, with consistency checks."""
    if min(first, second) <= 0 or first == second:
        raise ValueError("expected distinct positive determinants")
    c = 1 if second > first else 4
    b2 = 2 * first - c * second
    if b2 <= 0:
        raise ValueError("inconsistent determinants")
    b = isqrt(b2)
    if b * b != b2 or first % b:
        raise ValueError("no integral denominator")
    a = first // b - b
    if a <= 0 or gcd(a, b) != 1:
        raise ValueError("no reduced positive ratio")
    ratio = Fraction(a, b)
    if (determinant(ratio, 1), determinant(ratio, 2)) != (first, second):
        raise ValueError("the second determinant is inconsistent")
    return ratio


def loss(det, p, scale=1):
    """Local loss for Smith factors (1, det), with p a prime supplied by the caller."""
    if det < 1 or p < 2 or scale <= 0:
        raise ValueError("expected positive determinant, prime and scale")
    v = 0
    while det % p == 0:
        v += 1
        det //= p
    return log(2 / (1 + p ** (-scale * v)))


def ambiguous_ratios(N=2**21):
    if N < 1 or N % 3 == 0:
        raise ValueError("N must be positive and coprime to 3")
    x, y = Fraction(N + 1, N), Fraction(2 * N + 3, 2 * N + 1)
    return x * y - 1, x / y - 1


def real_level(x):
    """Level j(x) for a nonnegative integral real frequency or numerator."""
    if x < 0:
        raise ValueError("use the absolute frequency")
    j, L = 1, 16
    while x > L:
        j += 1
        L = L**4
    return j


def from_phase(low, active):
    """Invert the squared even fractions at low frequency and on the K=1 sector."""
    low, active = Fraction(low), Fraction(active)
    if not 0 <= low < 1 or not 0 < active < 1:
        raise ValueError("invalid squared components")
    k, j = low / (1 - low), 1 / active - 1
    if k.denominator != 1 or j.denominator != 1:
        raise ValueError("expected integral levels")
    return int(k), int(j), int(j + k)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--slope",
        type=Fraction,
        default=DELTA,
        help="positive rational, e.g. 1/2097152",
    )
    parser.add_argument(
        "--ground",
        type=Fraction,
        default=GAP,
        help="positive rational ground magnitude",
    )
    parser.add_argument(
        "--levels", type=int, nargs="+", default=[1, 2, 3, 4, 9, 16, 100]
    )
    parser.add_argument(
        "--count",
        nargs=2,
        metavar=("PREFIX", "STEPS"),
        help="keep the first PREFIX levels and count up to g + t*STEPS",
    )
    parser.add_argument(
        "--recover",
        nargs=2,
        type=int,
        metavar=("D1", "D2"),
        help="read the slope from measured primitive determinants and --ground",
    )
    parser.add_argument(
        "--ambiguity",
        action="store_true",
        help="display two calibrations with identical first finite losses",
    )
    parser.add_argument(
        "--phase",
        type=Fraction,
        nargs=2,
        metavar=("LOW", "ACTIVE"),
        help="read K,j and m from squared even fractions",
    )
    args = parser.parse_args()
    try:
        g = args.ground
        check_positive(g, "ground")
        if args.count:
            check_positive(args.slope, "slope")
            prefix, steps = int(args.count[0]), Fraction(args.count[1])
            counts = [level_count(prefix, steps, q) for q in (1, 2, 3)]
            print(
                f"Common prefix = {prefix}    inclusive cutoff = {g + args.slope * steps}"
            )
            for q, n in enumerate(counts, start=1):
                print(f"Exponent 1/{2 * q}    {n:,} distinct positive index levels")
            return
        if args.recover:
            ratio = recover(*args.recover)
            print(f"t/g = {ratio}    t = {ratio * g}    (given g = {g})")
            return
        if args.phase:
            k, j, m = from_phase(*args.phase)
            print(f"K = {k}    j = {j}    m = {m}    energy law still unspecified")
            return
        if args.ambiguity:
            for ratio in ambiguous_ratios():
                print(
                    f"t/g = {ratio}    t = {float(g * ratio):.10g}    D1 = {determinant(ratio, 1)}    D2 = {determinant(ratio, 2)}"
                )
            return
        t = args.slope
        bound = safe_bound(t, g)
        print(f"g = {g}    t = s = {t}    primitive transfer = {2 * g}")
        print(
            f"Sufficient cone bound = {bound:.9g}    certified = {bound <= 1 and g < 1}"
        )
        print(f"Adjacent compression lower bound = {edge_bound():.9g}")
        print(" level     affine excess     graded excess    next affine step")
        for m in args.levels:
            print(
                f"{m:6}    {affine_excess(m, t):14.8g}    {graded_excess(m, t, g):14.8g}    {spacing(m, t):16.8g}"
            )
        d1, d2 = (determinant(t / g, k) for k in (1, 2))
        print(
            f"Affine ratios    D1 = {d1}    D2 = {d2}    recovered t/g = {recover(d1, d2)}"
        )
    except (ValueError, ZeroDivisionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
