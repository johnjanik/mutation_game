"""Experiments for ATG note 28. Distances use natural logarithms."""
import argparse
from fractions import Fraction
from math import ceil, isqrt, log


def valuation(a, p):
    if a < 1 or p < 2:
        raise ValueError("use a positive dilation and a prime")
    t = 0
    while a % p == 0:
        t += 1
        a //= p
    return t


def distance_denominator(a, p, h):
    return 1 + (h + valuation(a, p))*log(p)


def sign(n):
    if n < 0:
        raise ValueError("the exponent must be nonnegative")
    height = n*log(2)
    slope = 1/(1+log(3))
    raw = (1+(n+1)*log(2))*slope
    return dict(height=height, input_distance=1/(1+(n+1)*log(2)),
                output_at_three=slope, minimum_constant=max(1., raw),
                ratio_to_height=max(1., raw)/height if n else None,
                limiting_ratio=slope, observed_contraction_bound=1)


def error(r, k):
    """Return the exact two cases of (7), including the equality threshold."""
    if r < 1 or k < 0:
        raise ValueError("use positive tensor power and nonnegative seed count")
    D = 2**r
    result = {}
    for label, m in (("below_threshold", 3), ("at_or_above_threshold", 6)):
        M = m**k
        rem = M % D
        result[label] = dict(seeds=M, words=D, remainder=rem,
                             minimum_error=Fraction(rem*(D-rem), M*D))
    return result


def rank(r, A, c):
    if r < 1 or A < 0 or c < 1:
        raise ValueError("use r >= 1, A >= 0, c >= 1")
    f = Fraction(2*r*c-r-1, 2*(r*(A+c)+1))
    return dict(identity_size=2**r, fraction=f,
                minimum_copies_bound=ceil(f*2**r),
                exact_identity_copies=2**r)


def is_odd_prime(p):
    return p >= 3 and p % 2 == 1 and all(
        p % j != 0 for j in range(3, isqrt(p)+1, 2))


def parameters(k, primes):
    ps = tuple(primes)
    if k < 1 or not ps or len(set(ps)) != len(ps) or not all(map(is_odd_prime, ps)):
        raise ValueError("use at least one seed and distinct odd sign primes")
    return ps


def cost(a, p, j):
    return distance_denominator(a, 2, j)/distance_denominator(a, p, 1)


def assignment_constant(a, assignment):
    """assignment maps each prime to its (seed number, binary digit), from 1."""
    return max([1.] + [cost(a, p, j) for p, (_, j) in assignment.items()])


def schedule(k, primes, caps):
    """Find independent binary sign digits meeting simultaneous caps.

    Use a list of (dilation, bound) pairs. The original isometry is automatic
    in this test. For independent signs, condition (9) says that at most k*b
    signs must be decided by digit b. Schedule them in order of deadline.
    """
    ps = parameters(k, primes)
    caps = [(1, 1.)] + list(caps)
    if any(a < 1 or K < 1 for a, K in caps):
        raise ValueError("dilations and Lipschitz bounds must be at least one")
    jobs = []
    for p in ps:
        # At most len(ps) binary digits can be needed by a feasible schedule.
        # Use integer comparisons for the original isometry.
        deadline = min(len(ps), p.bit_length()-1)
        while deadline and any(cost(a, p, deadline) > K for a, K in caps):
            deadline -= 1
        jobs.append((deadline, p))
    assignment = {}
    for i, (limit, p) in enumerate(sorted(jobs)):
        j = i//k+1
        if j > limit:
            return None
        assignment[p] = (1+i % k, j)
    return assignment


def signs(k, a, primes):
    """Compute the best constant for independent signs at one dilation."""
    ps = parameters(k, primes)
    if a < 1:
        raise ValueError("dilation must be positive")
    if schedule(k, ps, []) is None:
        return dict(feasible=False, reason="the original metric needs more seeds")
    vals = sorted({1.} | {cost(a, p, j) for p in ps
                           for j in range(1, min(p.bit_length(), len(ps)+1))
                           if cost(a, p, j) > 1.})
    lo, hi = 0, len(vals)-1
    while lo < hi:
        mid = (lo+hi)//2
        if schedule(k, ps, [(a, vals[mid])]) is None:
            lo = mid+1
        else:
            hi = mid
    assignment = schedule(k, ps, [(a, vals[lo])])
    return dict(feasible=True, minimum_constant=vals[lo],
                prime_to_seed_and_digit=assignment)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name, args, desc in [
        ("sign", ["n"], "exponent of two"),
        ("error", ["r", "k"], "independent outputs and total seeds"),
        ("rank", ["r", "A", "c"], "power, entry bound exponent and accuracy rate"),
        ("signs", ["k", "a", "primes"], "seeds, dilation and independent odd sign primes")]:
        cmd = sub.add_parser(name, help=desc, description=desc)
        for key in args:
            if key == "primes":
                cmd.add_argument(key, type=int, nargs="+")
            else:
                cmd.add_argument(key, type=int)
    args = vars(parser.parse_args())
    action = args.pop("action")
    try:
        data = dict(sign=sign, error=error, rank=rank, signs=signs)[action](**args)
        for key, value in data.items():
            print(key, "=", value)
    except ValueError as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
