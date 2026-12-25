"""Modular flow, prime-power recovery and the coefficient tests of ATG note 19.

Uses only Python 3.10 and the standard library. Logarithms are natural.
"""
import argparse
import cmath
from fractions import Fraction
from math import fsum, isfinite, isqrt, lcm, log, log1p


def shell_data(count):
    """L_n, exact Haar volume, and floating-point density integral per shell."""
    if count < 1:
        raise ValueError("expected at least one shell")
    L = 1
    for n in range(1, count+1):
        L = lcm(L, n)
        yield L, Fraction(1, n*(n+1)*L), log1p(1/n)/L


def tail_bounds(n):
    """Upper bounds for omitted Haar volume and density integral."""
    f = Fraction(1, (n+1) * 2**n)
    return f, (n+2)*f


def clock(m, t=0.0, count=224):
    """Use positive sums for small tails and direct shell measurements for ratios."""
    if not 1 <= m <= count or not isfinite(t):
        raise ValueError("expected 1 <= m <= count and finite time")
    rows = list(shell_data(count))
    V = sum(row[1] for row in rows)
    Z = fsum(row[2] for row in rows)
    V_m = sum(row[1] for row in rows[m-1:])
    Z_m = fsum(row[2] for row in rows[m-1:])

    def d(j):
        return (rows[j-1][2] / Z) / log1p(1/j)

    freq = -log(m)
    return dict(V=V, Z=Z, trace=V_m/V, source=Z_m/Z, target=Z_m/(m*Z),
                shell_index=2*rows[m-1][1]/V,
                phase=cmath.exp(1j*t*freq), frequency=freq,
                L=rows[m-1][0], recovered_L=d(1)/d(m),
                ratio=d(m-1)/d(m) if m > 1 else None)


def sign_conductor(mark):
    if mark < 2 or any(mark % p == 0 for p in range(2, isqrt(mark)+1)):
        raise ValueError("the mark must be prime")
    return 4 if mark == 2 else mark


def band(mark, a):
    if a < 1:
        raise ValueError("the integral label must be positive")
    N = a*sign_conductor(mark)
    j = 1
    while 4**j < (N-1).bit_length():
        j += 1
    return j


def depths(mark, a):
    """Support of (6) from the two-adic exponents of the resolution balls."""
    j = band(mark, a)
    v2 = (a & -a).bit_length()-1
    return tuple(v2 + 2*4**k for k in range(j, 2*j))


def probe(support, d):
    """Normalized mass on the cylinder agreeing through d binary digits."""
    return sum(Fraction(1, 2**max(0, d-b)) for b in support)/len(support)


def invert(measurement, last):
    """Recover masses from three neighboring tests, without supplying the band."""
    previous, current = Fraction(1), measurement(0)
    masses = {}
    for d in range(last+1):
        following = measurement(d+1)
        mass = 3*current - previous - 2*following
        if mass:
            masses[d] = mass
        previous, current = current, following
    return masses


def separate(r, s, a):
    """One positive integer dilation separating two marks with the same a."""
    if r == s or a < 1:
        raise ValueError("choose distinct marks and a positive integral label")
    lo, hi = sorted([sign_conductor(r)*a, sign_conductor(s)*a])
    cutoff = 16
    while True:
        m = cutoff//hi + 1
        if m*lo <= cutoff:
            return m
        cutoff = cutoff**4


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    flow = commands.add_parser("clock", help="modular phase and projection weights")
    flow.add_argument("shift", type=int, metavar="M")
    flow.add_argument("--time", type=float, default=1)
    local = commands.add_parser("band", help="invert local probability measurements")
    local.add_argument("mark", type=int)
    local.add_argument("a", type=int)
    sep = commands.add_parser("separate", help="find a dilation separating two marks")
    sep.add_argument("mark", type=int)
    sep.add_argument("other", type=int)
    sep.add_argument("a", type=int)
    args = parser.parse_args()
    if args.mode == "clock":
        if not 1 <= args.shift <= 100 or not isfinite(args.time) or abs(args.time) > 10**6:
            parser.error("use an integer shift from 1 to 100 and |time| <= 10^6")
        data = clock(args.shift, args.time)
        print(f"V = {float(data['V']):.14f}     Z = {data['Z']:.14f}")
        print(f"Trace, both projections   {float(data['trace']):.12g}")
        print(f"State, source             {data['source']:.12g}")
        print(f"State, range              {data['target']:.12g}")
        print(f"Winding index on shell    {float(data['shell_index']):.12g}")
        print(f"Frequency                 {data['frequency']:.12g}")
        print(f"Phase at t = {args.time:g}          {data['phase']:.10f}")
        print(f"Exact LCM                 {data['L']}")
        print(f"LCM from shells (approx.) {data['recovered_L']:.12g}")
        if args.shift > 1:
            print(f"Adjacent density ratio    {data['ratio']:.12g}")
        return
    if max(args.mark, getattr(args, "other", 2)) > 10**6 or not 1 <= args.a <= 10**12:
        parser.error("use primes up to 10^6 and an integral label from 1 to 10^12")
    try:
        if args.mode == "band":
            support = depths(args.mark, args.a)
            mass = invert(lambda d: probe(support, d), max(support))
            for d, v in mass.items():
                print(f"Depth {d:5d}   recovered mass {v}")
            print("Band from inverse purity", 1/sum(v*v for v in mass.values()))
            print("Squared reference magnitude", Fraction(len(mass), 2**40))
        else:
            m = separate(args.mark, args.other, args.a)
            print("Separating dilation", m)
            for r in [args.mark, args.other]:
                print(f"Mark {r}, before {band(r,args.a)}, after {band(r,m*args.a)}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
