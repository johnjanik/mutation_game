"""Adelic selection experiments from note 23. Python 3.10+, standard library."""
import argparse
from fractions import Fraction as Q
from math import floor, inf, isqrt, lcm, log, log1p


def shell_index(j):
    """Positive generator of the finite fiber at an interior point of shell j."""
    if not 1 <= j <= 2000:
        raise ValueError("this calculator supports source and target shells 1 to 2000")
    return lcm(*range(1, j + 1))


def normalized_ratio(j, target, q):
    return Q(q) * Q(shell_index(j), shell_index(target))


def finite_precision(y):
    # For a diagonal integer the least non-divisor is a prime power.
    if not y:
        return inf
    n = 2
    while y % n == 0:
        n += 1
    return log(n)


def arrow(j, q):
    """Sample x=(1/u,y) in the interior. Make both shell choices exact."""
    q = Q(q)
    L = shell_index(j)
    if q <= 0 or q >= j + 1:
        raise ValueError("a positive dilation smaller than shell + 1 is required")
    if max(q.numerator, q.denominator) > 10**12:
        raise ValueError("use a rational dilation of height at most 10^12")
    lower = max(Q(j), q)
    u = (lower + j + 1) / 2
    if (u / q).denominator == 1:
        # Move toward the upper end by less than one target shell.
        u += min(q, j + 1 - u) / 2
    target = floor(u / q)
    a = normalized_ratio(j, target, q)
    # Keep the difference integral in the source ideal as on page 5.
    y = L * lcm(q.denominator, a.denominator)
    image = q * y
    assert image.denominator == 1
    s = log(u)
    # k(qx-x) = min(s-log|q-1|, k_f((q-1)y)), clipped at zero.
    # Subtract s analytically for accuracy when q is close to 2.
    diff = abs(q - 1)
    if diff:
        real_change = log1p(float(diff - 1)) if diff > Q(1, 2) else log(diff)
        delta = min(max(-s, -real_change), finite_precision(int(image) - y) - s)
        displacement = 1 / (1 + s + delta)
    else:
        delta, displacement = inf, 0.0
    return dict(shell=j, q=q, source=1/u, target=target, y=y, ratio=a,
                domain=Q(1, a.denominator), image=Q(1, a.numerator),
                radial=1/(1+s), displacement=displacement, gap=abs(delta),
                selected=(q == 2))


def replicas(specs):
    """Return exact ratios and membership in the maximal fixed algebra."""
    ratios = [arrow(j, q)["ratio"] for j, q in specs]
    if len(ratios) < 2:
        raise ValueError("specify at least two copies")
    return ratios, len(set(ratios)) == 1


def polynomial(roots, modulus):
    """Coefficients of the monic polynomial, leading term first."""
    coeff = [1 % modulus]
    for x in roots:
        coeff = [(a - x*b) % modulus
                 for a, b in zip(coeff + [0], [0] + coeff)]
    return tuple(coeff)


def precision(p, a):
    """Exhibit the collision one digit below the sharp threshold."""
    if not 2 <= p <= 10**6 or any(p % k == 0 for k in range(2, isqrt(p)+1)):
        raise ValueError("use a prime up to 10^6")
    if not 1 <= a <= 100:
        raise ValueError("use a root precision from 1 to 100")
    v, need = p**(a-1), 2*a - 1
    pairs = [(0, 0), (v, -v)]
    return dict(pairs=pairs, residues=[tuple(x % p**a for x in t) for t in pairs],
                digits=need, short=[polynomial(t, p**(need-1)) for t in pairs],
                enough=[polynomial(t, p**need) for t in pairs])


def signs(q):
    """Output at 1 modulo 15. Row and column orders are (+1,-1)."""
    q = Q(q)
    if not 0 <= q <= 1:
        raise ValueError("the sign probability must lie in [0,1]")
    s = 1-q
    defect = q*s/2
    den = defect.denominator
    exponent = den.bit_length()-2 if defect and den & (den-1) == 0 else None
    entropy = -sum(float(x)*log(float(x)) for x in (q, s) if float(x))
    return dict(shared=((s, 0), (0, q)), independent=((s*s, s*q), (s*q, q*q)),
                rank=2 if defect else 1, nats=entropy or 0.0,
                defect=defect, exponent=exponent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="op", required=True)
    ar = sub.add_parser("arrow", help="measure a rational dilation")
    ar.add_argument("shell", type=int)
    ar.add_argument("q")
    sub.add_parser("replicas", help="compare normalized ratios").add_argument(
        "copies", metavar="SHELL:Q", nargs="+")
    pr = sub.add_parser("precision", help="compare records at two precisions")
    pr.add_argument("prime", type=int)
    pr.add_argument("digits", type=int)
    sub.add_parser("signs", help="compare shared and independent signs").add_argument("q")
    opt = parser.parse_args()
    try:
        if opt.op == "arrow":
            t = arrow(opt.shell, opt.q)
            print(f"Source x = ({t['source']}, {t['y']})   shells {t['shell']} → {t['target']}")
            print(f"q = {t['q']}   normalized ratio = {t['ratio']}")
            print(f"Conditional domain mass = {t['domain']}   image mass = {t['image']}")
            print(f"d(x,0) = {t['radial']:.12g}   d(x,qx) = {t['displacement']:.12g}")
            print(f"Precision gap = {t['gap']:.12g}   doubling selected = {t['selected']}")
        elif opt.op == "replicas":
            pairs = [s.split(":") for s in opt.copies]
            ratios, ok = replicas([(int(j), Q(q)) for j, q in pairs])
            print("Normalized ratios =", ", ".join(map(str, ratios)))
            print("Arrow piece in the relative fixed algebra =", ok)
        elif opt.op == "precision":
            p, a = opt.prime, opt.digits
            t = precision(p, a)
            print(f"Pairs {t['pairs']} reduce to {t['residues']} modulo {p**a}")
            print(f"Coefficient triples modulo {p**(2*a-2)} are {t['short']}")
            print(f"Coefficient triples modulo {p**(2*a-1)} are {t['enough']}")
            print(f"Sharp threshold = {t['digits']} digits")
        else:
            t = signs(opt.q)
            print("At input 1 mod 15, rows are 1,2 mod 3 and columns are 1,4 mod 5.")
            for law, rank in (("shared", t["rank"]), ("independent", 1)):
                print(f"{law.capitalize()} signs, rank {rank}")
                for row in t[law]:
                    print("   ", "   ".join(map(str, row)))
            print(f"Relative entropy = {t['nats']:.10g} nats")
            print(f"Shared two-copy defect = {t['defect']}")
            if t["exponent"] is not None:
                print("Odd half-turn at exponent", t["exponent"])
    except (ValueError, ZeroDivisionError, OverflowError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
