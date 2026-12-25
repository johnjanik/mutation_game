"""Prime directions, energy growth and ATG rank comparisons for note 14.

Python 3.10+. Primorial cutoffs and shared-label ranks are exact. Decimal
entropies and the finite energy comparisons are floating-point illustrations.
"""

from argparse import ArgumentParser
from fractions import Fraction
from math import ceil, cos, fsum, isfinite, isqrt, log, log1p, log2, prod, sqrt

GAP = 0.5
STEP = 2.0**-20
LAWS = ("affine", "half", "fourth", "slow", "oscillating", "graded", "entropy")
MAX_LEVEL = 10


def primes_to(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            start = p * p
            sieve[start::p] = b"\x00" * ((limit - start) // p + 1)
    return [x for x in range(2, limit + 1) if sieve[x]]


def capacity(k):
    """Return the list of prime factors of the largest admissible primorial."""
    if not 1 <= k <= MAX_LEVEL:
        raise ValueError(
            f"use an arithmetic level from 1 to {MAX_LEVEL} for enumeration"
        )
    bits = 4**k
    limit = max(32, bits)
    while True:
        primes = primes_to(limit)
        # Divide the actual budget by products of blocks. No rounded logs
        # are needed to decide which side of a boundary contains a prime.
        budget = 1 << bits
        for i in range(0, len(primes), 512):
            block = primes[i : i + 512]
            cost = prod(block)
            if cost > budget:
                for j, p in enumerate(block):
                    if p > budget:
                        return primes[: i + j]
                    budget //= p
            budget //= cost
        limit *= 2


def shannon(weights):
    total = fsum(weights)
    if total <= 0 or min(weights) <= 0:
        raise ValueError("expected positive weights")
    return fsum((w / total) * log2(total / w) for w in weights)


def flip_data(a):
    if not 2 <= a <= 10**12:
        raise ValueError("supply a corrected numerator between 2 and 10^12")
    v, p, w = a, 2, {}
    while p * p <= v:
        power = 0
        while v % p == 0:
            v //= p
            power += 1
        if power:
            w[p] = power * log(p)
        p = 3 if p == 2 else p + 2
    if v > 1:
        w[v] = log(v)
    return w


def level(a):
    if a < 1:
        raise ValueError("positive integer required")
    if a == 1:
        return 0
    k, bits = 1, 4
    while (a - 1).bit_length() > bits:
        k, bits = k + 1, bits * 4
    return k


def shape(m, law):
    if m < 1:
        raise ValueError("level must be positive")
    x = sqrt(m)
    if law == "affine":
        return x
    if law == "half":
        return 1 + (x - 1) / 2
    if law == "fourth":
        return sqrt(x)
    if law == "slow":
        return x / (1 + log(m) / 4)
    if law == "oscillating":
        return x * (3 + cos(log1p(log(m)))) / 4
    raise ValueError(f"unknown shape {law}")


def excitation(k, law, directions=None, t=STEP):
    """(E_(k+1)^2-g^2)/t^2, computed without subtracting near-equal numbers."""
    if k < 0 or not (isfinite(t) and 0 < t <= STEP):
        raise ValueError("expected k >= 0 and 0 < t <= 2^-20")
    if k == 0:
        return 0.0
    if law == "graded":
        return k
    if law == "entropy":
        r = len(capacity(k)) if directions is None else directions
        return log2(r) / 2
    delta = shape(k + 1, law) - 1
    return delta * (2 * GAP / t + delta)


def copy_cost(target, source):
    """Exact number of direct source copies to obtain the target identity."""
    if min(source, target) < 1:
        raise ValueError("both ranks must be positive")
    return (target + source - 1) // source


def rate_limits(law):
    """Analytic liminf and limsup of E_m / (STEP sqrt(m))."""
    if law in ("affine", "graded", "entropy"):
        return (1, 1)
    if law == "half":
        return (0.5, 0.5)
    if law in ("fourth", "slow"):
        return (0, 0)
    if law == "oscillating":
        return (0.5, 1)
    raise ValueError(f"unknown law {law}")


def rates(law, price=1.0):
    """Rates at gamma = price * 2 / STEP^2. All rates in bits per k."""
    if not (isfinite(price) and price > 0):
        raise ValueError("relative price must be finite and positive")
    a, b = rate_limits(law)
    return max(0, 2 - 2 * price * a * a), max(0, 2 * price * b * b - 2)


def price_report(price):
    print(f"g = 1/2    t = 2^-20    gamma = {price:g} times 2^41")
    print("law          lower/t  upper/t   deficit   excess   critical gamma / 2^41")
    for law in LAWS:
        a, b = rate_limits(law)
        d, e = rates(law, price)
        c = "infinite" if a == 0 else f"{1 / a**2:g}"
        print(f"{law:12} {a:7g} {b:8g}  {d:8g} {e:8g}   {c}")


def main():
    parser = ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--numerator",
        type=int,
        help="local losses and conditional flip probabilities at A",
    )
    group.add_argument(
        "--capacity",
        type=int,
        metavar="K",
        help="enumerate primorial cutoffs from k=1 to K (max 10)",
    )
    group.add_argument(
        "--compare",
        type=int,
        nargs=2,
        metavar=("K", "BITS"),
        help="compare the optimal rank with a given bit budget",
    )
    group.add_argument(
        "--level",
        type=int,
        metavar="K",
        help="finite squared excitations at arithmetic level K",
    )
    group.add_argument(
        "--price",
        type=Fraction,
        default=Fraction(1),
        help="asymptotic price in multiples of 2^41",
    )
    args = parser.parse_args()
    try:
        if args.numerator is not None:
            a = args.numerator
            w = flip_data(a)
            print(f"A = {a}    k = {level(a)}    directions = {len(w)}")
            print("prime    twice loss derivative (nats)      probability")
            for p, x in w.items():
                print(f"{p:5}    {x:26.10f}      {x / log(a):11.8f}")
            print(f"Shannon entropy = {shannon(list(w.values())):.8f} bits")
        elif args.capacity is not None:
            if not 1 <= args.capacity <= MAX_LEVEL:
                parser.error(f"choose K in 1..{MAX_LEVEL}")
            print(
                " k   prime count   last prime    wire bits    Shannon bits   leading estimate"
            )
            for k in range(1, args.capacity + 1):
                primes = capacity(k)
                s = log2(len(primes))
                h = shannon(list(map(log, primes)))
                print(
                    f"{k:2} {len(primes):13,} {primes[-1]:12,}  {s:11.6f}  {h:14.6f}   {2 * k - log2(2 * k):14.6f}"
                )
        elif args.compare:
            k, bits = args.compare
            r = len(capacity(k))
            if not 0 <= bits <= 256:
                parser.error("use BITS in 0..256 for explicit integer display")
            b = 1 << bits
            print(f"prime directions = {r}    budget rank = {b}")
            print(f"budget copies for the directions = {copy_cost(r, b)}")
            print(f"direction copies for the budget = {copy_cost(b, r)}")
        elif args.level is not None:
            k = args.level
            r = len(capacity(k))
            print(f"k = {k}    m = {k + 1}    wire bits = {log2(r):.8f}")
            print("law          squared excitation / t^2       bits at 2^41 (ceiling)")
            for law in LAWS:
                q = excitation(k, law, r)
                bits = (r - 1).bit_length() if law == "entropy" else ceil(2 * q)
                print(f"{law:12} {q:25.8f}          {bits:16,}")
        else:
            price_report(float(args.price))
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
