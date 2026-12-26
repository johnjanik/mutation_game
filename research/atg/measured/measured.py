"""ATG note 20. Rational height, cylinder transport and the trace and state.

The CLI accepts integer numerators, denominators and moduli up to 10^9.
Transport weights and primitive coordinates are exact. Logs use natural units.
"""
import argparse
import cmath
import sys
from fractions import Fraction as Q
from math import exp, fsum, gcd, isfinite, lcm, log, log1p


def factors(n):
    """Prime exponents of a positive integer."""
    if n < 1:
        raise ValueError("a positive integer is required")
    exps = {}
    p = 2
    while p*p <= n:
        while n % p == 0:
            exps[p] = exps.get(p, 0)+1
            n //= p
        p += 1 if p == 2 else 2
    if n > 1:
        exps[n] = 1
    return exps


def real_log(x):
    """Use log1p when a ratio is nearly one."""
    a, b = x.numerator, x.denominator
    return log1p((a-b)/b) if b <= 2*a <= 3*b else log(a) - log(b)


def arrow(q, time=1.0):
    """Local increments, modular phase and three readings of height."""
    q = Q(q)
    if q <= 0 or not isfinite(time):
        raise ValueError("use a positive rational and a finite time")
    a, b = q.numerator, q.denominator
    changes = {"real": -real_log(q)}
    changes.update({p: n*log(p) for p, n in factors(a).items()})
    changes.update({p: -n*log(p) for p, n in factors(b).items()})
    freq = changes["real"]
    positive = fsum(t for t in changes.values() if t > 0)
    ia, ib = Q(1, a), Q(1, b)
    return dict(q=q, changes=changes, frequency=freq, phase=cmath.exp(1j*time*freq),
                height=positive, max_height=log(max(a, b)),
                relative_indices=(ia, ib), index_height=-real_log(min(ia, ib)))


def distance(b, r, c, s):
    """First disagreement weights and optimal ATG cost for two residue cylinders."""
    B = C = 1
    M = Q(1)
    failures = {}
    left, right = factors(b), factors(c)
    events = sorted((p**k, p, k) for p in left.keys() | right.keys()
                    for k in range(1, 1+max(left.get(p, 0), right.get(p, 0))))
    for threshold, p, k in events:
        if k <= left.get(p, 0):
            B *= p
        if k <= right.get(p, 0):
            C *= p
        overlap = Q(0) if (r-s) % gcd(B, C) else Q(min(B, C), lcm(B, C))
        if overlap != M:
            failures[threshold] = M - overlap
        M = overlap
        if M == 0:
            break
    cost = fsum(float(mass)/(1+log(t)) for t, mass in failures.items())
    return dict(first=failures, equal=M, distance=cost)


def tensor(entries):
    """Coefficient height in the specified bases. Skip zeros in local minima."""
    entries = [Q(t) for t in entries]
    if not any(entries):
        raise ValueError("the zero tensor has no projective height")
    den = lcm(*(t.denominator for t in entries))
    integral = [int(t*den) for t in entries]
    common = gcd(*integral)
    primitive = tuple(k//common for k in integral)
    norm2 = sum(k*k for k in primitive)
    changes = [arrow(abs(t))["changes"] for t in entries if t]
    primes = set().union(*(row.keys() for row in changes)) - {"real"}
    finite = {p: max(-row.get(p, 0) for row in changes) for p in sorted(primes)}
    # Compute half the logarithm of the sum of squares without numerical overflow.
    maximum = max(-row["real"] for row in changes)
    real = maximum + .5*log(fsum(exp(2*(-row["real"]-maximum))
                                for row in changes))
    return dict(primitive=primitive, norm2=norm2, real=real, finite=finite,
                height=fsum([real, *finite.values()]), primitive_height=.5*log(norm2))


def states(count=180):
    """Finite sums in (1), (10) and the relative entropies on page 11."""
    if not 2 <= count <= 450:
        raise ValueError("use between 2 and 450 shells")
    L = 1
    volumes, weights, means, depths_t, depths_s = [], [], [], [], []
    for n in range(1, count+1):
        L = lcm(L, n)
        width = log1p(1/n)
        volumes.append(Q(1, n*(n+1)*L))
        weights.append(width/L)
        means.append(Q(2*n+1, 2*n*n*(n+1)**2*L))
        depths_t.append(((log(n)+1)/n-(log(n+1)+1)/(n+1))/L)
        depths_s.append(width*(log(n)+log(n+1))/(2*L))
    V, Z = float(sum(volumes)), fsum(weights)
    c = V/Z
    tau_mean = float(sum(means))/V
    tau_depth, psi_depth = fsum(depths_t)/V, fsum(depths_s)/Z
    tv = (1-c)/V+log(c)/Z
    scale = log(2)/2
    return dict(V=V, Z=Z, c=c, trace_mean=tau_mean, state_mean=c,
                distance_lower=tau_mean-c, distance_upper=tv,
                coefficient_scale=scale, coefficient_distance=tv/scale,
                trace_depth=tau_depth, state_depth=psi_depth,
                state_vs_trace=log(c)+psi_depth, trace_vs_state=-log(c)-tau_depth)


def rational(text):
    try:
        x = Q(text)
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError("expected a rational such as 101/100")
    if max(abs(x.numerator), x.denominator) > 10**9:
        raise argparse.ArgumentTypeError("use terms at most 10^9 in absolute value")
    return x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    q = sub.add_parser("arrow", help="shift by a positive rational")
    q.add_argument("q", type=rational)
    q.add_argument("--time", type=float, default=1)
    d = sub.add_parser("distance", help="classes r mod b and s mod c")
    for key in ("b", "r", "c", "s"):
        d.add_argument(key, type=int)
    t = sub.add_parser("tensor", help="nonzero rational array in a fixed basis")
    t.add_argument("entries", nargs="+", type=rational)
    sub.add_parser("states", help="spectral bounds, coefficient metric and entropy")
    # argparse otherwise treats a negative fraction such as -3/5 as an option.
    argv = sys.argv[1:]
    if (argv[:1] == ["tensor"] and "--" not in argv
            and any(x.startswith("-") and "/" in x for x in argv[1:])):
        argv.insert(1, "--")
    args = parser.parse_args(argv)
    try:
        if args.command == "arrow":
            if not abs(args.time) <= 10**6:
                parser.error("use |time| at most 10^6")
            a = arrow(args.q, args.time)
            print("Reduced shift", a["q"])
            for p, value in a["changes"].items():
                print(f"  {str(p):>6}   {value:+.12f}")
            print("Normalized indices", *(str(z) for z in a["relative_indices"]))
            print(f"Modular phase {a['phase']:.10f}")
            for key in ("height", "index_height", "max_height"):
                print(f"{key:16} {a[key]:.12f}")
        elif args.command == "distance":
            if max(args.b, args.c) > 10**9:
                parser.error("use moduli up to 10^9")
            x = distance(args.b, args.r, args.c, args.s)
            for n, mass in x["first"].items():
                print(f"First differ at {n:<10} mass {mass}")
            print("Exact match", x["equal"])
            print(f"Distance    {x['distance']:.12f}")
        elif args.command == "tensor":
            x = tensor(args.entries)
            print("Primitive coordinates", *x["primitive"])
            print("Squared Euclidean norm", x["norm2"])
            print(f"Real contribution {x['real']:.12f}")
            for p, value in x["finite"].items():
                print(f"Prime {p:<11} {value:.12f}")
            print(f"Height            {x['height']:.12f}")
        else:
            for key, value in states().items():
                print(f"{key:18} {value:.12f}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
