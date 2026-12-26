"""Finite examples for ATG note 27. Prices are reported in nats.

ring uses unit generators. sample uses only the image order. slope is for
a group at one prime with the independent first-digit implementation on p. 18.
"""
import argparse
from fractions import Fraction
from math import gcd, log


def factor(n):
    if n < 1:
        raise ValueError("factorization needs a positive integer")
    divisors = {}
    t = 2
    while t*t <= n:
        while n % t == 0:
            divisors[t] = divisors.get(t, 0) + 1
            n //= t
        t += 1
    if n > 1:
        divisors[n] = 1
    return divisors


def phi(m):
    value = m
    for p in factor(m):
        value -= value // p
    return value


def subgroup(m, generators):
    if m < 2:
        raise ValueError("use a modulus of at least two")
    gens = sorted({x % m for x in generators})
    if any(gcd(g, m) != 1 for g in gens):
        raise ValueError("every generator must be a unit")
    group, queue = {1}, [1]
    while queue:
        x = queue.pop()
        for g in gens:
            y = (g*x) % m
            if y not in group:
                group.add(y)
                queue.append(y)
    return sorted(group)


def orbits(m, group):
    seen, blocks = set(), []
    for x in range(m):
        if x not in seen:
            block = sorted({x*g % m for g in group})
            seen.update(block)
            blocks.append(block)
    return blocks


def ring(m, generators):
    group = subgroup(m, generators)
    blocks = orbits(m, group)
    d, t = len(group), len(blocks)
    outside, gains, losses = 1, {}, {}
    for q, v in factor(d).items():
        if m % q:
            outside *= q**v
        gains[q] = v*log(q)
        # Local direct sum formula at unit scale and unit site separation.
        weight = sum(Fraction(1, q**factor(d//len(o)).get(q, 0)) for o in blocks)
        losses[q] = log(t/weight)
    return dict(group=group, order=d, orbits=blocks, rank=t,
                original_primes=list(factor(m)), extra_primes=list(factor(outside)),
                outside_denominator=outside, preserves=(outside == 1),
                operator_gains=gains, primitive_tensor_losses=losses)


def sample(m, d, n, k):
    if m < 2 or d < 1 or phi(m) % d:
        raise ValueError("d must be a positive divisor of phi(m), m >= 2")
    if n < 1 or k < 0:
        raise ValueError("use n >= 1, k >= 0")
    M, D = m**k, d**n
    base, rem = divmod(M, D)
    den, source = factor(d), factor(m)
    depth = None
    if den.keys() <= source.keys():
        depth = max(((n*v+source[q]-1)//source[q] for q, v in den.items()), default=0)
    return dict(seed_count=M, output_count=D, count_floor=base, remainder=rem,
                variation=Fraction(rem*(D-rem), M*D), undecided=Fraction(rem, M),
                success=Fraction(M-rem, M), least_exact_depth=depth)


def expected_digits(m, D, cap=10000):
    """Exact series (9) from the eventually periodic remainders, if short.

    Return None once cap distinct remainders are reached. No approximation
    to the finite errors or stopping tails is used.
    """
    if m < 2 or D < 1 or cap < 1:
        raise ValueError("invalid sample alphabet, output count or cap")
    seen, residues, r = {}, [], 1 % D
    while r not in seen:
        if len(residues) >= cap:
            return None
        seen[r] = len(residues)
        residues.append(r)
        r = r*m % D
    start, end = seen[r], len(residues)
    def series(values):
        numerator = 0
        for x in values:
            numerator = m*numerator+x
        return Fraction(m*numerator, m**len(values))
    period = m**(end-start)
    return (series(residues[:start]) +
            series(residues[start:])*Fraction(period, (period-1)*m**start))


def slope(p, d, q, n):
    if p < 2 or q < 2 or factor(p) != {p: 1} or factor(q) != {q: 1}:
        raise ValueError("p and q must be primes")
    if d < 1 or (p-1) % d or n < 0:
        raise ValueError("use a group order dividing p-1 and n >= 0")
    required = d % q == 0
    price = n*log(q)
    radius = 1/(1+log(p))
    ratio = (1+(n+1)*log(q))*radius
    return dict(dependence=required, height=price,
                lipschitz=max(1.0, ratio) if required else 1.0,
                slope=radius if required else 0.0,
                digit_seeds=max(factor(d).values(), default=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action, keys, description in [
        ("ring", ["m", "generators"], "modulus and unit generators"),
        ("sample", ["m", "d", "n", "k"], "modulus, order, copies and digits"),
        ("slope", ["p", "d", "q", "n"], "data prime, order, dilation prime and exponent"),
    ]:
        cmd = sub.add_parser(action, description=description, help=description)
        for key in keys:
            if key == "generators":
                cmd.add_argument(key, type=int, nargs="+")
            else:
                cmd.add_argument(key, type=int)
    args = vars(parser.parse_args())
    action = args.pop("action")
    try:
        result = dict(ring=ring, sample=sample, slope=slope)[action](**args)
        if action == "sample":
            expectation = expected_digits(args["m"], result["output_count"], cap=512)
            result["mean_digits"] = expectation if expectation is not None else "period exceeds display limit"
        for key, value in result.items():
            print(key, "=", value)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
