"""Prime-mode exchange, Gibbs statistics and Bost-Connes indices in ATG note 16.

Examples: python3 thermal.py 12
          python3 thermal.py 30 --beta 2 --cutoff 20000
          python3 thermal.py --cylinder 15 1
Only the standard library is needed. Log energies are in natural units.
"""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import fsum, isfinite, log, log2, prod, sqrt


def occupations(a):
    """Return nonzero prime occupation numbers of a small positive integer."""
    if a < 1:
        raise ValueError("A must be positive")
    result = {}
    p = 2
    while p * p <= a:
        while a % p == 0:
            result[p] = result.get(p, 0) + 1
            a //= p
        p = 3 if p == 2 else p + 2
    if a > 1:
        result[a] = 1
    return result


def weights(a):
    return {q: k * log(q) for q, k in occupations(a).items()}


def conductor(p):
    """Smallest power of p distinguishing the two signs."""
    return 4 if p == 2 else p


def mark_count(a):
    """Number of copies of the A-block in the marked triple."""
    return len(occupations(a)) - int(a % 4 == 2)


def coordinate(mark, a, bits, q):
    """Local component in the marked Bost-Connes representation."""
    if q not in bits:
        return a
    return -a if q == mark else a // q


def cylinder_trace(modulus, residue):
    """Signed heat coefficients by corrected numerator, on one residue class.

    All other blocks cancel in parity pairs. The local signed counts multiply
    because each bit changes just its own coordinate.
    """
    prime_powers = occupations(modulus)
    result = Counter()
    for ks in product(*(range(e + 1) for e in prime_powers.values())):
        a = prod(q**k for q, k in zip(prime_powers, ks))
        for mark in prime_powers:
            count = 1
            for q, e in prime_powers.items():
                local = int((a - residue) % q**e == 0)
                if q == mark or a % q == 0:
                    other = coordinate(mark, a, {q}, q)
                    local -= int((other - residue) % q**e == 0)
                count *= local
            if count:
                result[conductor(mark) * a] += count
    return {a: c for a, c in sorted(result.items()) if c}


def show_cylinder(modulus, residue, beta):
    indices = []
    for r in (residue, -residue):
        terms = cylinder_trace(modulus, r)
        print(f"Residue {r % modulus} mod {modulus}")
        print(f"  Signed heat coefficients (A: coefficient) {terms}")
        print(f"  Signed trace at beta = {beta:g}: "
              f"{fsum(c * a**(-beta) for a, c in terms.items()):.10g}")
        indices.append(sum(terms.values()))
        print(f"  Even index at continued beta = 0: {indices[-1]}")
    print(f"Adelic winding index = {2 * (indices[0] - indices[1])}")


def exchanges(a, occupied=()):
    """Generate (new boson label, new fermion set, signed Q amplitude)."""
    bits = frozenset(occupied)
    raw = weights(a)
    if not bits.issubset(raw):
        raise ValueError("Each occupied bit must divide A")
    for q, weight in raw.items():
        after = bits ^ {q}
        sign = (-1) ** sum(p < q for p in bits)
        yield a // prod(after), after, sign * sqrt(weight)


@dataclass(frozen=True)
class Stats:
    support: float
    entropy: float
    repeat: float
    even: float


def statistics(a):
    """One-flip support bits, outcome bits, repeat probability and even bits."""
    shares = [w / log(a) for w in weights(a).values()]
    r = len(shares)
    return Stats(log2(max(r, 1)), -fsum(x * log2(x) for x in shares) if r else 0.0,
                 fsum(x * x for x in shares), max(r - 1, 0))


def truncated(beta, cutoff, full=False, marked=False):
    """Finite Gibbs law conditioned on 2 <= A <= cutoff, excluding the vacuum."""
    first = 3 if marked else 2
    if not isfinite(beta) or beta <= 1 or cutoff < first:
        raise ValueError(f"Use finite beta > 1 and a cutoff of at least {first}")
    mass = 0.0
    sums = [0.0] * 4
    for a in range(first, cutoff + 1):
        # Divide out the weight of the first non-vacuum integer.
        weight = (a / first) ** (-beta)
        if full or marked:
            r = len(occupations(a))
            weight *= 2**r
            if marked:
                weight *= r - int(a % 4 == 2)
        mass += weight
        st = statistics(a)
        for j, x in enumerate((st.support, st.entropy, st.repeat, st.even)):
            sums[j] += weight * x
    return Stats(*(x / mass for x in sums))


def critical(full=False, slope=2**-20):
    """Limiting mean bits, repeat probability and typical even bits per E^2."""
    theta = 2 if full else 1
    return (fsum(1 / k for k in range(1, theta + 1)) / log(2),
            1 / (theta + 1), theta * log(4) / slope**2)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("A", nargs="?", default=12, type=int, help="corrected numerator")
    parser.add_argument("--bits", default=[], type=int, nargs="*", help="occupied primes")
    parser.add_argument("--cutoff", type=int, help="also average over 2 <= A <= cutoff")
    parser.add_argument("--beta", type=float, default=2.0, help="finite inverse temperature > 1")
    parser.add_argument("--cylinder", nargs=2, type=int, metavar=("M", "R"),
                        help="compute the marked signed trace and winding on R modulo M")
    args = parser.parse_args()
    if not isfinite(args.beta) or args.beta <= 1:
        parser.error("use finite beta > 1")
    if args.cylinder is not None:
        m, r = args.cylinder
        if not 1 <= m <= 10**8:
            parser.error("use a modulus between 1 and 10^8")
        show_cylinder(m, r, args.beta)
        return
    a, bits = args.A, frozenset(args.bits)
    if not 1 <= a <= 10**12:
        parser.error("use an integer A between 1 and 10^12 for this small-block demo")
    if not bits.issubset(occupations(a)) or len(args.bits) != len(bits):
        parser.error("supply distinct primes dividing A as bits")
    if args.cutoff is not None and not 2 <= args.cutoff <= 10**6:
        parser.error("choose a cutoff from 2 to 1000000")
    rank = 2 ** len(weights(a))
    print(f"A = {a}, log A = {log(a):.9f}, exchange block dimension = {rank}")
    copies = mark_count(a)
    if copies:
        print(f"Marked triple: {copies} block(s), eigenvalues +/-{sqrt(log(a)):.9f}, "
              f"multiplicity {copies * rank // 2} per sign")
    else:
        print("This integer does not occur in the marked triple.")
    print(f"Input boson label {a // prod(bits)}, occupied primes {sorted(bits)}")
    if a > 1:
        print(" output n       output bits       Q amplitude      probability")
        for n, out, amp in exchanges(a, bits):
            print(f" {n:8d} {str(sorted(out)):>18}  {amp:15.8f}  {amp**2/log(a):15.8f}")
        st = statistics(a)
        print(f"One-flip capacity {st.support:.7f} bits, entropy {st.entropy:.7f} bits")
        print(f"Two independent draws at this A agree with probability {st.repeat:.7f}")
    else:
        print("Vacuum. No flip is available.")
    for label, full, marked in [("Bost-Connes bosons", False, False),
                                ("Unmarked graded blocks", True, False),
                                ("Marked graded blocks", True, True)]:
        print("\n" + label)
        if marked and args.cutoff == 2:
            print("No marked block below 3.")
            continue
        if args.cutoff is not None:
            st = truncated(args.beta, args.cutoff, full, marked)
            print(f"Conditioned on 2 <= A <= {args.cutoff}, beta = {args.beta:.5g}")
            print(f"Mean support cost {st.support:.7f}, outcome entropy {st.entropy:.7f}, "
                  f"even cost {st.even:.7f} bits")
            print(f"Mean repeat probability {st.repeat:.7f}")
        if marked:
            print("The critical limits agree with the unmarked graded blocks.")
            continue
        bits_mean, repeat, rate = critical(full)
        print("Infinite ensemble, theoretical limits as beta decreases to 1")
        print(f"Mean outcome entropy {bits_mean:.7f} bits, repeat probability {repeat:.7f}")
        print(f"Typical even-label rate at slope 2^-20 = {rate:.8g} bits per ATG unit squared")


if __name__ == "__main__":
    main()
