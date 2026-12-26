"""ATG note 26. Exact finite decisions and logarithmic prices in bits.

prices uses the rational probability (bias*e_0 + e_1)/(bias + 1).
errors gives rigorous finite bounds and the limiting rate for slope k/n.
seeds compares signs acting at all odd primes through the specified cutoff.
"""
import argparse
from fractions import Fraction as Q
from math import isqrt, log2, log1p, log


def factor(n):
    if n < 1:
        raise ValueError("factorization requires a positive integer")
    d, factors = 2, {}
    while d <= isqrt(n):
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        factors[n] = 1
    return factors


def prices(p, d, bias=0):
    if p < 2 or factor(p) != {p: 1} or d < 1 or (p-1) % d:
        raise ValueError("use a prime p and a positive divisor d of p - 1")
    if bias < 0:
        raise ValueError("bias must be a nonnegative integer")
    b2 = bias**2
    finite = {q: exp * log2(q) for q, exp in factor(d).items()}
    squared = Q(d*b2 + 1, d*(b2 + 1))
    # log1p avoids cancellation in the real contribution for large b.
    real = (-log2(d)/2 if not bias else
            log1p(-(d-1)/(d*(b2+1))) / (2 * log(2)))
    a = p**3-1
    base = p*a*a + 2*a*p
    faithful = Q(base*d + p*p, d*(base + p*p))
    return dict(operator_bits=log2(d), finite_bits=finite,
                real_squared_ratio=squared, real_bits=real,
                probe_bits=log2(d) + real,
                faithful_bits=log2(d) + log2(faithful)/2)


def dyadic_scalar(d, n, k):
    """Round 1/d**n upwards to k + ceil(log2(d**n)) binary places."""
    if min(d, n, k) < 1:
        raise ValueError("d, n and k must be positive")
    size = d**n
    scale = 1 << (k + (size-1).bit_length())
    return Q((scale+size-1)//size, scale)


def block_entries(d, n, k, size):
    """Target, truncation and scalar construction on a block of given size."""
    if min(d, n, k, size) < 1 or d**n % size:
        raise ValueError("the block size must be a positive divisor of d**n")
    M = 1 << k
    return Q(1, size), Q(M//size, M), dyadic_scalar(d, n, k) * (d**n//size)


def errors(d, n, k):
    if min(d, n, k) < 1:
        raise ValueError("d, n and k must be positive")
    size = d**n
    M = 1 << k
    low = max(0.0, min(log2(size), k - log2(2*(d+1))))
    high = min(log2(size), k)
    return dict(lower_bits=low, upper_bits=high, slope=k/n,
                limiting_bits_per_copy=min(log2(d), k/n),
                rigidity_for_minimizers=M > 2*(d+1)*size,
                exact_minimum_certified=(d == 1 or M >= 2*(d+1)*size),
                construction="scalar" if size <= M else "truncation")


def mixture(d, n, b):
    if min(d, n) < 1 or b < 0 or b > n:
        raise ValueError("use d,n >= 1 and 0 <= b <= n")
    return dict(branches=d**b, seed_bits=b*log2(d),
                branch_height_bits=(n-b)*log2(d), total_bits=n*log2(d))


def seed_rows(max_level):
    """Counts at j and through j. A seed is one full profinite integer."""
    if not 2 <= max_level <= 1_000_000:
        raise ValueError("use a cutoff between 2 and 1000000")
    prime = bytearray([1])*(max_level+1)
    for d in range(2, isqrt(max_level)+1):
        if prime[d]:
            prime[d*d::d] = bytes((max_level-d*d)//d+1)
    odd_count = peak = 0
    for j in range(2, max_level+1):
        odd_count += int(j > 2 and prime[j])
        depth = j.bit_length()-1
        level = (odd_count+depth-1)//depth
        peak = max(peak, level)
        yield dict(level=j, depth_at_two=depth, common_bits=int(j > 2),
                   independent_bits=odd_count, common_seeds=int(j > 2),
                   independent_seeds_at_level=level,
                   independent_seeds_through_level=peak)


def seeds(j):
    last = None
    for last in seed_rows(j):
        pass
    return last


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    for name, args, info in (
        ("prices", ("p", "d"), "one prime and its averaging group order"),
        ("errors", ("d", "n", "k"), "group order, copies and binary precision"),
        ("mixture", ("d", "n", "b"), "group order, copies and randomized positions"),
        ("seeds", ("j",), "metric cutoff for common and independent signs"),
    ):
        cmd = cmds.add_parser(name, help=info, description=info)
        for arg in args:
            cmd.add_argument(arg, type=int)
        if name == "prices":
            cmd.add_argument("--bias", type=int, default=0, help="weight at zero")
    args = vars(parser.parse_args())
    fn = dict(prices=prices, errors=errors, mixture=mixture, seeds=seeds)
    try:
        result = fn[args.pop("command")](**args)
        for key, value in result.items():
            print(key, "=", value)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
