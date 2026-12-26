"""Compare finite ATG ground profiles, with no external dependencies (Python 3.10+)."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import product
from math import log, log2, prod

MODELS = ("diagonal", "opposite", "trimmed", "narrow", "split")


@cache
def factors(B):
    if B < 1:
        raise ValueError("denominator must be positive")
    result = []
    p = 2
    while p * p <= B:
        if B % p == 0:
            P = 1
            while B % p == 0:
                B //= p
                P *= p
            result.append((p, P))
        p += 1 if p == 2 else 2
    if B > 1:
        result.append((B, B))
    return tuple(result)


@dataclass(frozen=True)
class Line:
    mark: int
    pair: tuple[int, int]
    orientation: int
    bits: tuple[int, ...]
    base_denominator: int
    residue: int
    sign: int


def lines(B, model="diagonal"):
    """List the full-width ground labels before the four position copies."""
    if model not in MODELS:
        raise ValueError(model)
    blocks = factors(B)
    for p, P in blocks:
        if P == 2:
            continue
        choices = [(1, -1, 1)]
        if p == 5 and model == "opposite":
            choices.extend(((1, -1, 1), (1, -1, -1)))
        elif p == 5 and model == "split":
            choices = [(1, 2, 1), (1, -2, 1)]
        for u, v, ori in choices:
            for mask in product((0, 1), repeat=len(blocks)):
                bits = tuple(
                    q for (q, _), flag in zip(blocks, mask, strict=True) if flag
                )
                e = prod(q for q in bits if q != p)
                r = 0
                for q, Q in blocks:
                    digit = (
                        e * (v if p in bits else u)
                        if p == q
                        else (e // q if q in bits else e)
                    )
                    r += digit * (B // Q) * pow(B // Q, -1, Q)
                yield Line(p, (u, v), ori, bits, B // e, r % B, ori * (-1) ** len(bits))


def split_lines(B):
    """Pair opposite orientations within a residue orbit. Return survivors and pairs."""
    groups = defaultdict(lambda: {1: [], -1: []})
    for line in lines(B):
        r = line.residue
        root = min(r, -r % B)
        sign = line.sign if r == root else -line.sign
        groups[root][sign].append(line)
    retained = []
    pairs = []
    for group in groups.values():
        a, b = group[1], group[-1]
        j = min(len(a), len(b))
        pairs.extend(zip(a[:j], b[:j], strict=True))
        retained.extend(a[j:] + b[j:])
    return retained, pairs


def populations(B, labels):
    plus, minus = Counter(), Counter()
    for line in labels:
        a, b = (plus, minus) if line.sign == 1 else (minus, plus)
        a[line.residue] += 2
        b[-line.residue % B] += 2
    return plus, minus


def table(B, model):
    """Threshold populations and the true winding. A narrow band is below threshold."""
    if model == "trimmed":
        plus, minus = populations(B, split_lines(B)[0])
    else:
        plus, minus = populations(B, lines(B, model))
    result = {}
    for r in sorted(plus.keys() | minus.keys()):
        a, b = plus[r], minus[r]
        result[r] = (0, 0, a - b) if model == "narrow" else (a, b, a - b)
    return result


def reference(B):
    """Local reference made from the one-prime windings."""
    blocks = factors(B)
    if not blocks:
        return 0
    return 2 ** (len(blocks) - 1) * sum(
        abs(w) for _, P in blocks for a, b, w in table(P, "diagonal").values()
    )


def count(B, model):
    return sum(a + b for a, b, _ in table(B, model).values())


def conductor(B, model):
    """Formal inversion. Negative or fractional answers exclude the calibrated family."""
    result = Fraction()
    for mask in product((0, 1), repeat=len(factors(B))):
        d = B // prod(q for (q, _), f in zip(factors(B), mask, strict=True) if f)
        result += (-1) ** sum(mask) * Fraction(
            count(d, model), 4 * 2 ** len(factors(d))
        )
    return result


def rho(d):
    """Density of multiples of d under weight 2^omega."""
    return prod((Fraction(2 * p, p + 1) for p, _ in factors(d)), start=Fraction(1, d))


def copies(target, source, n):
    """Least exact number of direct copies on the nth tensor power. None means impossible."""
    if n < 1 or min(target, source) < 0:
        raise ValueError("positive power and nonnegative ranks required")
    if target == 0:
        return 0
    if source == 0:
        return None
    return (target**n + source**n - 1) // (source**n)


def lower_fraction(epsilon, b, q):
    if not (0 <= epsilon < 1 and b >= 0 and q > 0):
        raise ValueError("expected 0<=error<1, b>=0, q>0")
    return (1 - epsilon**2) * max(
        0, (q - 0.5 * log2((1 + epsilon) / (1 - epsilon))) / (b + q)
    )


def aggregates(cutoffs, extra=None):
    """Sieve for raw direct sums, using m_d = m_d(diagonal) + extra[d]."""
    if extra is None:
        extra = {5: 2}
    if not cutoffs or min(cutoffs) < 1 or any(d < 1 or v < 0 for d, v in extra.items()):
        raise ValueError(
            "expected positive cutoffs, conductors and nonnegative excesses"
        )
    end = max(cutoffs)
    selected = set(cutoffs)
    omega = bytearray(end + 1)
    for p in range(2, end + 1):
        if not omega[p]:
            for k in range(p, end + 1, p):
                omega[k] += 1
    base = surplus = 0
    for k in range(1, end + 1):
        scale = 4 << omega[k]
        base += scale * (omega[k] - (k % 4 == 2))
        surplus += scale * sum(a for d, a in extra.items() if k % d == 0)
        if k in selected:
            yield k, base, base + surplus


def report(B, power, details):
    ref = reference(B)
    print(f"B={B}   local reference={ref}   n={power}")
    print(
        "model         N(B)    formal m    winding(1)   window(1)   copies from reference"
    )
    for model in MODELS:
        values = table(B, model)
        a, b, w = values.get(1 % B, (0, 0, 0))
        N = count(B, model)
        print(
            f"{model:10} {N:7} {conductor(B, model)!s:>11} {w:13} {a - b:11} {copies(N, ref, power)!s:>16}"
        )
    if details:
        for model in MODELS:
            print(f"\n{model}      residue     n+     n-   absolute   winding")
            for r, (a, b, w) in table(B, model).items():
                print(f"{r:21} {a:6} {b:6} {a + b:10} {w:9}")
        print(
            "\nOpposite ground labels lifted to the second level in the trimmed model"
        )
        for a, b in split_lines(B)[1]:
            print(a, b, sep="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("denominator", nargs="?", type=int, default=15)
    ap.add_argument("--power", type=int, default=3)
    ap.add_argument("--details", action="store_true")
    ap.add_argument(
        "--cutoffs",
        type=int,
        nargs="+",
        help="aggregate the opposite-pair model instead",
    )
    args = ap.parse_args()
    if args.cutoffs:
        if min(args.cutoffs) < 3:
            ap.error("cutoffs must be at least 3")
        print(" X      diagonal      opposite   log ratio    scaled log ratio")
        for x, a, b in aggregates(args.cutoffs):
            print(
                f"{x:7} {a:12} {b:12} {log(b / a):11.7f} {log(log(x)) * log(b / a):18.7f}"
            )
        print("Limit of scaled log ratio:", rho(5))
    else:
        if args.denominator < 1 or args.power < 1:
            ap.error("denominator and power must be positive")
        report(args.denominator, args.power, args.details)


if __name__ == "__main__":
    main()
