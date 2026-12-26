"""Relative entropy and ATG comparison. All logs are natural.

Exact phase distances and integer threshold checks. Entropy values, continuous
optimization and error estimates use ordinary floating-point arithmetic.
"""
import argparse
from fractions import Fraction
from math import exp, fsum, lcm, log, log1p, pi, sin


def normalization(terms=120):
    """Return C of equation (3) using the convergent shell mass sum."""
    level = 1
    masses = []
    for j in range(1, terms + 1):
        level = lcm(level, j)
        masses.append(log1p(1 / j) / level)
    return log(1.5) * log(2) / (4 * fsum(masses))


def phases(d, n):
    """Yield the exact distance to Z and the normalized response at each step."""
    if n < 1:
        raise ValueError("N must be positive")
    z = Fraction(d) / (1 << n)
    for j in range(-n, n + 1):
        delta = abs(z - round(z))
        yield j, delta, sin(pi * float(delta))**2
        z *= 2


def decode(d, n, delta=Fraction(1, 4)):
    """Use only the successive phase distances for the decision in (4)."""
    if not 0 <= delta < Fraction(1, 3):
        raise ValueError("Decoding requires 0 <= delta < 1/3")
    d = Fraction(d)
    if any(dist > delta for _, dist, _ in phases(d, n)):
        return None
    high = round(d / (1 << n)) * (1 << n)
    return high, d - high


def entropy(probs):
    return -fsum(p * log(p) for p in probs if p)


def log_sum_exp(xs):
    """Return log(sum(exp(x))) and the maximizing law of (10)."""
    largest = max(xs)
    weights = [exp(x - largest) for x in xs]
    total = fsum(weights)
    return largest + log(total), [w / total for w in weights]


def profile(ds, theta):
    """Equation (11), evaluated with log likelihoods to avoid underflow."""
    if not 0 <= theta <= 1:
        raise ValueError("weight must lie in [0,1]")
    if not ds or min(ds) < 1:
        raise ValueError("at least one positive block dimension is required")
    logs = [log(d) for d in ds]
    value, p = log_sum_exp([theta * x for x in logs])
    h = entropy(p)
    count = max(0.0, log(len(ds)) - h)
    size = max(0.0, log(sum(ds)) - h - fsum(v*x for v, x in zip(p, logs)))
    return value, p, count, size


def rate_bounds(a, b, steps=400):
    """Bound (9) from a uniform mesh, up to floating-point roundoff."""
    if steps < 1:
        raise ValueError("steps must be positive")
    best, where = max((profile(a, j/steps)[0] - profile(b, j/steps)[0], j/steps)
                      for j in range(steps + 1))
    spread = log(max(b)) - log(min(b))
    error = spread**2 / (32*steps**2)
    return max(0.0, best), max(0.0, best + error), where


def triangle(k, d):
    """Return the largest diagonal allowed by (12) and the cost for D_d."""
    if min(k, d) < 1:
        raise ValueError("dimensions must be positive")
    cube = 27*k*k
    left, right = 0, 3*k+1
    while right - left > 1:
        mid = (left+right)//2
        if mid**3 <= cube:
            left = mid
        else:
            right = mid
    gap = log1p(Fraction(d**3 - cube, cube))/3 if d > left else 0.0
    return left, gap


def extraction(blocks, steps=2000, tolerance=1e-10):
    """Return lower/upper estimates for s(T) in (12) and witnesses p, theta.

    At any step the common law p gives a lower bound and theta an upper
    bound. Move toward the site with smallest expected log rank and use
    one-dimensional convex minimization along this segment.
    """
    if not blocks or any(len(b) != 4 or min(b) < 1 for b in blocks):
        raise ValueError("expected positive g,a,b,c for each block")
    if steps < 1:
        raise ValueError("steps must be positive")
    ranks = [(log(g*a*c), log(g*a*b), log(g*b*c)) for g, a, b, c in blocks]

    def evaluate(t):
        scores = [fsum(w*x for w, x in zip(t, row)) for row in ranks]
        upper, p = log_sum_exp(scores)
        avg = [fsum(v*r[i] for v, r in zip(p, ranks)) for i in range(3)]
        return upper, p, avg

    theta = [1/3]*3
    best_low = -1
    best_p = None
    for it in range(steps):
        upper, p, avg = evaluate(theta)
        target = min(range(3), key=avg.__getitem__)
        lower = entropy(p) + avg[target]
        if lower > best_low:
            best_low, best_p = lower, p
        if upper - best_low <= tolerance or it == steps - 1:
            return best_low, upper, best_p, theta

        def mix(v):
            return [(1-v)*x + v*(i == target) for i, x in enumerate(theta)]

        lo, hi = 0., 1.
        for _ in range(37):
            u = (lo+hi)/2
            _, _, grad = evaluate(mix(u))
            if grad[target] < fsum(w*x for w, x in zip(theta, grad)):
                lo = u
            else:
                hi = u
        theta = mix(hi)


def crossing(r):
    """J_x(X), bound for J_x(Y) and exact sign check for the example."""
    if r < 2:
        raise ValueError("r must be at least 2")
    bound = log_sum_exp([log(20), log(4) + 1.5*log(r)])[0]
    strict = r*r > 20 and (r*r-20)**2 > 16*r**3
    return 2*log(r), bound, strict


def dimensions(s):
    try:
        ds = tuple(int(d) for d in s.split(","))
        if min(ds) < 1:
            raise ValueError
        return ds
    except ValueError:
        raise argparse.ArgumentTypeError("use positive integers separated by commas") from None


def numbers(values):
    return " ".join(f"{v:.9g}" for v in values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(required=True, dest="action")
    probe = cmd.add_parser("probe", help="test an exact discrepancy at scales -N to N")
    probe.add_argument("d", type=Fraction)
    probe.add_argument("N", type=int)
    wires = cmd.add_parser("profile", help="evaluate parallel wire demand and supply")
    wires.add_argument("demand", type=dimensions)
    wires.add_argument("supply", type=dimensions)
    wires.add_argument("--theta", type=float, default=.5)
    wires.add_argument("--steps", type=int, default=400)
    tri = cmd.add_parser("triangle", help="three equal wires, diagonal demand")
    tri.add_argument("k", type=int)
    tri.add_argument("d", type=int)
    network = cmd.add_parser("extract", help="blocks g,a,b,c for (12)")
    network.add_argument("blocks", type=dimensions, nargs="+")
    network.add_argument("--steps", type=int, default=2000)
    cross = cmd.add_parser("crossing", help="four-site crossing obstruction")
    cross.add_argument("r", type=int)
    args = parser.parse_args()
    try:
        if args.action == "probe":
            values = list(phases(args.d, args.N))
            print("scale     distance to Z      D/C")
            for j, dist, f in values:
                print(f"{j:+5d}   {str(dist):>15}     {f:.12g}")
            total = fsum(f for _, _, f in values)
            print(f"Sum D/C = {total:.12g},  product D = {normalization()*total:.12g} nats")
            parts = decode(args.d, args.N)
            if parts is None:
                print("Phase distance exceeds 1/4 at some scale.")
            else:
                print(f"At tolerance 1/4, high = {parts[0]}, low = {parts[1]}")
        elif args.action == "profile":
            for name, ds in [("Demand", args.demand), ("Supply", args.supply)]:
                val, p, u, q = profile(ds, args.theta)
                print(f"{name} L({args.theta:g}) = {val:.12g} nats")
                print("  optimizing law", numbers(p))
                print(f"  D(p||u) = {u:.12g},  D(p||q) = {q:.12g}")
            low, high, t = rate_bounds(args.demand, args.supply, args.steps)
            print(f"Mesh maximum at t = {t:g}. Rate interval ignoring roundoff "
                  f"[{low:.12g}, {high:.12g}] nats.")
        elif args.action == "triangle":
            largest, rate = triangle(args.k, args.d)
            print(f"Cut rank {2*args.k+1}, maximum diagonal {largest}, "
                  f"rate for D_{args.d} = {rate:.12g} nats.")
        elif args.action == "extract":
            low, high, p, theta = extraction(args.blocks, args.steps)
            print("Shared law p", numbers(p))
            print("Site weights", numbers(theta))
            print(f"s(T) interval ignoring roundoff [{low:.12g}, {high:.12g}] nats.")
        else:
            x, y, strict = crossing(args.r)
            print(f"X <= Y by ATG. Score of X = {x:.12g}, score of Y <= {y:.12g}.")
            print("Bound certifies the reversed strict score inequality:", strict)
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
