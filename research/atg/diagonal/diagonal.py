"""Arithmetic for the diagonal ATG operator. Python 3.10+, standard library."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import product
from math import ceil, log, sqrt

DELTA = Fraction(1, 2**20)
GAP = Fraction(1, 2)
BOUND = 4096 + (128 + 4096) + 2 * 4100 * 33


def factors(n):
    """Finite prime powers of a positive integer, by trial division."""
    if n <= 0:
        raise ValueError("expected a positive integer")
    p = 2
    while p * p <= n:
        exponent = 0
        while n % p == 0:
            exponent += 1
            n //= p
        if exponent:
            yield p, exponent
        p = 3 if p == 2 else p + 2
    if n > 1:
        yield n, 1


def conductor(p):
    """First p-power distinguishing the two diagonal units."""
    if list(factors(p)) != [(p, 1)]:
        raise ValueError("expected a prime")
    return 4 if p == 2 else p


def least_sign_prime():
    """No prime greater than 3 can beat either candidate."""
    return min((2, 3), key=conductor)


def level(x):
    """First j >= 1 such that |x| <= 2^(4^j)."""
    exponent = max(ceil(abs(x)) - 1, 0).bit_length()
    j = 1
    while 4**j < exponent:
        j += 1
    return j


def seed(p, n, xi):
    """Exact numerator, prime exponents and squared energy before calibration."""
    if n <= 0:
        raise ValueError("expected n > 0")
    a = (conductor(p) * Fraction(n)).numerator
    kappa = level(a) if a > 1 else 0
    return a, dict(factors(a)), kappa + level(xi)


def coefficients(a):
    """Squared finite Clifford coefficients for the corrected numerator."""
    return {p: level(a) * e * log(p) / log(a) for p, e in factors(a)}


def energy(m):
    if m < 1:
        raise ValueError("expected m >= 1")
    return float(GAP) + float(DELTA) * (sqrt(m) - 1)


def matching_level(c):
    """Index level m at a rational positive energy c, or None."""
    root = 1 + (Fraction(c) - GAP) / DELTA
    if root < 1 or root.denominator != 1:
        return None
    return root.numerator**2


def certified(t):
    """Test t*C + (1/2 - t)*sqrt(2) <= 1 exactly for 0 <= t <= 1/2."""
    t = Fraction(t)
    remainder = 1 - BOUND * t
    return 0 <= t <= GAP and remainder >= 0 and 2 * (GAP - t) ** 2 <= remainder**2


def seed_sums(modulus, marked=True, minimum=False):
    """Signed winding values by residue. The optional neutral seed has no sign bit."""
    if minimum and not marked:
        raise ValueError("the neutral seed has no sign prime")
    powers = {p: p**k for p, k in factors(modulus)}
    primes = tuple(powers) if marked else (None,)
    if minimum:
        primes = tuple(p for p in powers if p == least_sign_prime())
    basis = {}
    for p, pk in powers.items():
        other = modulus // pk
        basis[p] = other * pow(other, -1, pk)
    answers = Counter()
    for exponents in product(*(range(k + 1) for _, k in factors(modulus))):
        a = 1
        active = set()
        for p, e in zip(powers, exponents, strict=True):
            a *= p**e
            if e:
                active.add(p)
        for sign_prime in primes:
            allowed = sorted(active | ({sign_prime} if marked else set()))
            for flags in product((False, True), repeat=len(allowed)):
                value = a
                for p, bit in zip(allowed, flags, strict=True):
                    if bit:
                        local = -a if p == sign_prime else a // p
                        value += (local - a) * basis[p]
                answers[value % modulus] += (-1) ** sum(flags)
    return Counter({r: s for r, s in answers.items() if s})


def pairing(modulus, residues, marked=True, minimum=False):
    """Return (seed, reflected seed, final index) on a union of residues."""
    h = seed_sums(modulus, marked, minimum)
    wanted = {r % modulus for r in residues}
    a = sum(h[r] for r in wanted)
    b = sum(h[-r % modulus] for r in wanted)
    return a, b, 2 * (a - b)


def main():
    parser = ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode")
    cylinder = commands.add_parser(
        "cylinder", help="winding on a union of residue classes"
    )
    cylinder.add_argument("modulus", type=int)
    cylinder.add_argument("residues", nargs="+", type=int)
    choice = cylinder.add_mutually_exclusive_group()
    choice.add_argument(
        "--minimum", action="store_true", help="keep only the least-cost sign prime"
    )
    choice.add_argument(
        "--neutral",
        action="store_true",
        help="only the additional seed with no sign prime",
    )
    block = commands.add_parser(
        "seed", help="prime, positive rational label, real frequency"
    )
    block.add_argument("p", type=int)
    block.add_argument("n", type=Fraction)
    block.add_argument("xi", type=Fraction)
    spectral = commands.add_parser("level", help="signed level after calibration")
    spectral.add_argument("m", type=int)
    args = parser.parse_args()
    try:
        if args.mode == "cylinder":
            a, b, i = pairing(
                args.modulus, args.residues, not args.neutral, args.minimum
            )
            print(f"h(E) = {a}, h(-E) = {b}, index = {i}")
        elif args.mode in ("seed", "level"):
            if args.mode == "seed":
                a, exponents, m = seed(args.p, args.n, args.xi)
                print(f"s_p = {conductor(args.p)}, A = {a}, exponents = {exponents}")
                print(f"squared finite coefficients ~ {coefficients(a)}")
            else:
                m = args.m
            value = energy(m)
            print(f"+/- (1/2 + (sqrt({m}) - 1)/2^20) ~ +/- {value:.14g}")
        else:
            print(f"Least-cost sign prime = {least_sign_prime()}")
            print("M   residue   h(E)   h(-E)   index   additional neutral index")
            for m, r in [(2, 1), (4, 1), (4, 3), (3, 1), (5, 1), (9, 4), (15, 1)]:
                a, b, i = pairing(m, [r])
                print(
                    f"{m:<3} {r:>7}   {a:>4}   {b:>5}   {i:>5}   {pairing(m, [r], False)[2]:>5}"
                )
            print(f"C = {BOUND}, t = {DELTA}, certified = {certified(DELTA)}")
            print(f"ground pair = +/- {GAP}, spacing = {2 * GAP}")
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
