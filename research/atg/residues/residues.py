"""Finite experiments for ATG note 25. Arithmetic decisions are exact.

The only explicit p-adic lift used in a distance infimum is the local sign.
The first-field image suffices for strict drop tests and all field ranks.
"""

import argparse
from fractions import Fraction
from math import isqrt, log, log2


def prime_divisors(n):
    """Sorted distinct prime factors of n >= 1."""
    if n < 1:
        raise ValueError("a positive integer is required")
    d, factors = 2, []
    while d <= isqrt(n):
        if n % d == 0:
            factors.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors


def validate(p, a=1):
    if p < 2 or prime_divisors(p) != [p]:
        raise ValueError("p must be a prime")
    if a < 1 or (p - 1) % a:
        raise ValueError("the subgroup order must be a positive divisor of p - 1")


def subgroup(p, a):
    validate(p, a)
    return tuple(t for t in range(1, p) if pow(t, a, p) == 1)


def orbits(p, a):
    h = subgroup(p, a)
    seen = set()
    for x in range(p):
        if x not in seen:
            orbit = sorted({x * t % p for t in h})
            seen.update(orbit)
            yield tuple(orbit)


def finite_norms(p, a):
    """Finite operator norms greater than one of the normalized average."""
    validate(p, a)
    norms = {}
    for ell in prime_divisors(a):
        power = 1
        while a % (ell * power) == 0:
            power *= ell
        norms[ell] = power
    return norms


def field(p, a):
    validate(p, a)
    s = (p - 1) // a
    translated = s + int(a > 1)
    return dict(rank_x=s, rank_y=translated, sufficient=a == 1,
                dyadic=(a & (a - 1)) == 0, loss_bits=log2(a),
                translation_bits=log2(Fraction(translated, s)),
                all_bits=log2(Fraction(p, s + 1)),
                displacement_ratio=Fraction(a - 1, a),
                finite_norms_above_one=finite_norms(p, a))


def arrow(p, a, q):
    """Test for a positive-measure drop from w(p) on the graph of q."""
    validate(p, a)
    q = Fraction(q)
    if q <= 0:
        raise ValueError("the dilation must be a positive rational")
    q = max(q, 1 / q)
    num, den = q.numerator, q.denominator
    k = num - den
    r = None if num * den % p == 0 else num * pow(den, -1, p) % p
    candidate = r not in (None, 1) and pow(r, a, p) == 1
    gap_ok = 0 < p * k < 2 * den
    result = dict(q=q, residue=r, gap_ok=gap_ok, nontrivial_member=candidate,
                  drop=candidate and gap_ok)
    if result["drop"]:
        result["real_upper"] = min(1 / q, Fraction(den, p * k))
        if a == 2:
            # For the lift {+1,-1}, j = v_p(num + den).
            n, power, j = num + den, 1, 0
            while n % p == 0:
                n //= p
                power *= p
                j += 1
            result["sign_precision"] = j
            result["sign_scale"] = min(Fraction(2 * den, k), p * power)
    return result


def labels(p):
    """One rational label per prime divisor of p-1, in increasing order."""
    validate(p)
    for ell in prime_divisors(p - 1):
        r = next(t for t in range(2, p) if pow(t, ell, p) == 1)
        b = p + pow(r - 1, -1, p)
        yield ell, r, Fraction(b + 1, b)


def sign_witness(p, n):
    """Page 16 with u_p=-1, returning q and P. Use z=L_n/P."""
    validate(p, 2)
    if n < p:
        raise ValueError("the resolution N must be at least p")
    power = p
    while power * p <= n:
        power *= p
    b = n + (pow(-2, -1, power) - n) % power
    return Fraction(b + 1, b), power


def copies(p, a, n, blocks):
    validate(p, a)
    if not 1 <= blocks <= n:
        raise ValueError("the number of blocks must lie between 1 and n")
    overhead = a ** blocks
    return dict(rank=(p - 1) ** n // overhead, overhead=overhead,
                bits_per_copy=blocks * log2(a) / n)


def w(scale):
    return 1 / (1 + log(scale))


def report_arrow(p, a, q):
    data = arrow(p, a, q)
    print(f"reduced label, up to inversion = {data['q']}")
    print("unit ratio modulo p =", data["residue"])
    print("real gap test =", data["gap_ok"])
    print("nonidentity member =", data["nontrivial_member"])
    print("strict drop on a positive-measure set =", data["drop"])
    if data["drop"]:
        print(f"witness real interval = (1/2, {data['real_upper']})")
        if "sign_scale" in data:
            scale = data["sign_scale"]
            print("for the sign lift, j =", data["sign_precision"])
            print(f"sign infimum = w({scale}) = {w(scale):.10g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for key, title in (
        ("field", "compare two translated equality tensors"),
        ("labels", "find a minimum set of rational tests"),
        ("arrow", "test for shortening from the prime radius"),
        ("height", "construct a short arrow for a local sign"),
        ("copies", "compare independent and common multipliers"),
    ):
        cmd = commands.add_parser(key, help=title)
        cmd.add_argument("p", type=int, help="prime")
        if key in ("field", "arrow", "copies"):
            cmd.add_argument("a", type=int, help="subgroup order dividing p - 1")
        if key == "arrow":
            cmd.add_argument("q", help="positive dilation, e.g. 5/4")
        if key == "height":
            cmd.add_argument("N", type=int, help="desired resolution, at least p")
        if key == "copies":
            cmd.add_argument("n", type=int, help="positive word length")
            cmd.add_argument("--blocks", type=int, help="additional block count")
    args = parser.parse_args()
    p = args.p
    try:
        if args.command == "field":
            data = field(p, args.a)
            if p <= 200:
                print("orbits =", list(orbits(p, args.a)))
            for key, value in data.items():
                print(key, "=", value)
        elif args.command == "labels":
            if p == 2:
                print("No test is needed at two.")
            for ell, r, q in labels(p):
                print(f"order {ell}, residue {r}, label {q}")
        elif args.command == "arrow":
            report_arrow(p, args.a, args.q)
        elif args.command == "height":
            q, power = sign_witness(p, args.N)
            print(f"take z = L_{args.N}/{power}, 1/2 < lambda < {1/q}")
            print(f"height = log({q.numerator}), observed distance < w({args.N})")
            report_arrow(p, 2, q)
        else:
            counts = [1, args.n]
            if args.blocks is not None:
                counts.append(args.blocks)
            for count in sorted(set(counts)):
                data = copies(p, args.a, args.n, count)
                print(f"{count} block(s), rank {data['rank']}, "
                      f"exact copies {data['overhead']}, "
                      f"{data['bits_per_copy']:.8g} bits per letter")
    except (ValueError, ZeroDivisionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
