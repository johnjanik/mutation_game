"""Exact finite tests for note 22. Use Python 3.10 or newer."""
import argparse
from fractions import Fraction as Q
from itertools import product
from math import ceil, gcd, inf, pi, prod, sin


def parse(text):
    """Read a rectangular matrix written row by row, e.g. 1,2|0,1/8."""
    a = [[Q(t.strip()) for t in line.split(",")] for line in text.split("|")]
    shape(a)
    return a


def shape(a):
    if not a or not a[0] or any(len(row) != len(a[0]) for row in a):
        raise ValueError("need a nonempty rectangular matrix")
    return len(a), len(a[0])


def exponent(q):
    """Least nonnegative b with 2**b q integral."""
    den = q.denominator
    return inf if den & (den-1) else den.bit_length()-1


def cost(a):
    """Return denominator exponent, entry height, box loss and row norm."""
    shape(a)
    den = max(exponent(x) for row in a for x in row)
    amp = max(abs(x) for row in a for x in row)
    norm = max(sum(map(abs, row)) for row in a)

    def bits(x):
        return (max(1, ceil(x))-1).bit_length()

    return den, max(den, bits(amp)), max(den, bits(norm)), norm


def phase(q):
    return abs(q - round(q))


def response(q):
    return sin(pi * float(phase(q)))**2


def witness(a, loss, s=0):
    """For delta = 1/4, produce a witness to failure of (7) or return None.

    The output contains the kind of witness, input vector, zero-based output
    row, scale exponent and exact phase distance on that row.
    """
    if min(loss, s) < 0:
        raise ValueError("resolution and proposed loss must be nonnegative")
    _, width = shape(a)
    scale = 1 << loss
    for i, row in enumerate(a):
        for j, v in enumerate(row):
            dist = phase(scale*v)
            if dist:
                multiple = ceil(Q(1, 3)/dist)
                x = [Q(0)]*width
                x[j] = Q(multiple << (loss+s))
                return "high", x, i, -s, phase(multiple*scale*v)
    for i, row in enumerate(a):
        ratio = Q(sum(map(abs, row)), scale)
        if ratio > 1:
            # Scale the low error so that its output phase is in (1/4,1/2].
            k = (ceil(ratio)-1).bit_length()-1
            x = [Q((v > 0)-(v < 0), 1 << (s+loss+k+2)) for v in row]
            return "low", x, i, s, phase(sum(u*v for u, v in zip(x, row))*(1 << s))
    return None


def kron(a, b):
    """Kronecker product, last site varying fastest."""
    return [[x*y for x in row for y in line] for row in a for line in b]


def exchange(q, n):
    """Defect at the two extreme output words for a shared flip of weight q."""
    if not 0 <= q <= 1 or n < 1:
        raise ValueError("need a probability and a positive power")
    defect = -Q(1, 2)*(q*(1-q))**n
    if not defect or exponent(defect) == inf:
        return defect, None
    return defect, exponent(defect)-1


def labels(dims):
    return product(*(range(d) for d in dims))


def flat(index, dims):
    result = 0
    for i, d in zip(index, dims, strict=True):
        result = result*d+i
    return result


class NonlocalMap(ValueError):
    """A nonzero minor of one site flattening."""


def factors(a, inputs, outputs):
    """Find height-controlled dyadic factors or exhibit a nonzero minor.

    Each column/row label is a tuple in product order. Regroup one input
    and one output label at each site to form the coefficient tensor.
    """
    if not inputs or len(inputs) != len(outputs) or min(*inputs, *outputs) < 1:
        raise ValueError("give matching nonempty lists of positive site dimensions")
    if shape(a) != (prod(outputs), prod(inputs)):
        raise ValueError("matrix shape does not agree with site dimensions")
    den, height, _, _ = cost(a)
    if den == inf:
        raise ValueError("dyadic factorization requires dyadic entries")
    dims = [d*e for d, e in zip(inputs, outputs)]
    t = {}
    for y in labels(outputs):
        for x in labels(inputs):
            v = a[flat(y, outputs)][flat(x, inputs)]*(1 << den)
            t[tuple(r*d+c for r, d, c in zip(y, inputs, x))] = int(v)
    ref = next((z for z in t if t[z]), None)
    if ref is None:
        return [[[Q(0)]*d for _ in range(e)] for d, e in zip(inputs, outputs)]

    def replace(idx, i, x):
        return idx[:i]+(x,)+idx[i+1:]

    local = []
    for i, size in enumerate(dims):
        col = [t[replace(ref, i, x)] for x in range(size)]
        for z, v in t.items():
            minor = v*t[ref] - col[z[i]]*t[replace(z, i, ref[i])]
            if minor:
                det = Q(minor, 1 << (2*den))
                raise NonlocalMap(f"site {i+1}, paired indices {ref} and {z}, minor {det}")
        divisor = gcd(*col)
        local.append([u//divisor for u in col])

    # Primitive factors have a primitive product, so this scalar is integral.
    scalar = Q(t[ref], prod(row[i] for row, i in zip(local, ref)))
    assert scalar.denominator == 1
    local[0] = [v*scalar.numerator for v in local[0]]
    large = max(range(len(dims)), key=lambda i: max(map(abs, local[i])))
    local[large] = [Q(v, 1 << den) for v in local[large]]
    result = [[row[j:j+d] for j in range(0, len(row), d)] for row, d in zip(local, inputs)]
    assert all(cost(b)[1] <= height for b in result)
    return result


def rounding(n, c):
    if n < 1 or c < 1:
        raise ValueError("power and accuracy must be positive")
    places = (c+3)*n
    a = Q(round(Q(1 << places, 3**n)), 1 << places)
    return places, a, 1-3**n*a


def dimension_list(s):
    return tuple(int(d) for d in s.split(","))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="cmd", required=True)
    finite = cmd.add_parser("matrix", help="entry height, box loss and a failed-containment witness")
    finite.add_argument("entries", help='comma-separated entries with | between rows')
    finite.add_argument("--loss", type=int, default=0)
    finite.add_argument("--resolution", type=int, default=0)
    split = cmd.add_parser("factor", help="recover local dyadic factors for a given partition")
    split.add_argument("entries")
    split.add_argument("--in-dims", type=dimension_list, required=True)
    split.add_argument("--out-dims", type=dimension_list, required=True)
    swap = cmd.add_parser("exchange", help="shared flip at the given probability")
    swap.add_argument("probability", type=Q)
    swap.add_argument("--power", type=int, default=1)
    approx = cmd.add_parser("round", help="approximate the demand 1 from the supply 3")
    approx.add_argument("power", type=int)
    approx.add_argument("accuracy", type=int)
    args = parser.parse_args()
    try:
        if args.cmd == "matrix":
            a = parse(args.entries)
            den, height, loss, norm = cost(a)
            print(f"Denominator exponent {den}, ATG height {height}, row norm {norm}, box loss {loss}.")
            failed = witness(a, args.loss, args.resolution)
            if not failed:
                print("Containment holds at every output resolution for this loss.")
            else:
                kind, x, i, j, d = failed
                print(f"Failed on a {kind} input ["+", ".join(map(str, x))+"].")
                print(f"Row {i+1}, exponent {j}, phase distance {d}, response {response(d):.12g}.")
        elif args.cmd == "factor":
            a = parse(args.entries)
            result = factors(a, args.in_dims, args.out_dims)
            for i, b in enumerate(result, start=1):
                print(f"Factor {i}, height {cost(b)[1]}")
                for row in b:
                    print("  "+" ".join(map(str, row)))
        elif args.cmd == "exchange":
            gap, j = exchange(args.probability, args.power)
            print(f"Defect at the extreme output pair {gap}.")
            if j is not None:
                print(f"Exponent {j} gives response {response(gap*(1 << j)):.12g}.")
            elif gap:
                print("This nonzero defect has an odd denominator factor.")
            else:
                print("The chosen transformation is a product.")
        else:
            n, c = args.power, args.accuracy
            places, a, error = rounding(n, c)
            print(f"Using {places} places gives {a}, with residual {error}.")
            print(f"Within 2^(-{n*c}) tolerance: {abs(error)*(1 << (n*c)) <= 1}.")
    except NonlocalMap as exc:
        print(f"No product factorization. Witness at {exc}.")
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
