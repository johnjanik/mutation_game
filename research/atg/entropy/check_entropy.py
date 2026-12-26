"""Independent finite checks of the calculations in note 21."""
import cmath
import sys
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import cos, exp, isclose, log, pi, sin, sqrt
from pathlib import Path
from random import Random

import entropy as e

# Compare the prices and winding examples to the previous notes in the archive.
base = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(base / "comparison"))
sys.path.insert(0, str(base / "measured"))
import comparison
import measured


def close(x, y, err=2e-12):
    assert isclose(x, y, rel_tol=err, abs_tol=err), (x, y)


def block(u, angle, vals):
    """Conjugate a real diagonal by the perturbed unitary on page 9."""
    z = cmath.exp(2j*pi*u)
    a, b = cos(angle), sin(angle)
    v = ((a, b*z), (b*z.conjugate(), -a))
    return [[sum(v[i][k]*v[k][j]*vals[k] for k in range(2))
             for j in range(2)] for i in range(2)]


def check_clock():
    Z = measured.states()["Z"]
    h = log(1.5)/(2*Z)
    vals = (h, h/2)
    logs = tuple(map(log, vals))
    close(e.normalization(), h*log(2)/2)
    n = 0
    for i, j, angle in product(range(11), range(13), (.11, pi/4, 1.21)):
        u, v = i/11, j/13
        density = block(u, angle, vals)
        lu, lv = block(u, angle, logs), block(v, angle, logs)
        tr = sum(density[a][b]*(lu[b][a]-lv[b][a])
                 for a, b in product(range(2), repeat=2))
        close(tr.imag, 0)
        close(tr.real, e.normalization()*sin(2*angle)**2*sin(pi*(u-v))**2)
        n += 1
    for a, b in product(range(1, 40), repeat=2):
        q = Q(a, b)
        measured_price = measured.arrow(q)["height"]
        close(measured_price, log(max(q.numerator, q.denominator)))
        if 1 < q < 2:
            # Every such dilation loses a positive share on shell one.
            assert q.denominator > 1 and (1-1/q.denominator)*log(2/q) > 0
    print(n, "direct matrix relative entropies and earlier arithmetic prices agree")


def check_decoding():
    n = 0
    for N in range(1, 8):
        h = 1 << N
        for a, b in product(range(-40, 41), (1, 3, 5, 8, 4*h, 19*h)):
            d = Q(a, b) + h*(a % 3-1)
            residual = d - h*round(d/h)
            for tol in (Q(0), Q(1, 4), Q(5, 16)):
                result = e.decode(d, N, tol)
                assert (result is not None) == (abs(residual)*h <= tol)
                if result:
                    assert result == (d-residual, residual)
                n += 1
            for _, dist, value in e.phases(d, N):
                assert 4*dist**2 <= value + 1e-13
                assert value <= pi*pi*dist**2 + 1e-13
        assert all(dist == Q(1, 3) for _, dist, _ in e.phases(Q(h, 3), N))
        assert max(x for _, _, x in e.phases(1, N)) == 1
        d = h + Q(1, h*h)
        assert sum(x for _, _, x in e.phases(d, N)) <= 4*pi*pi/(3*h*h)
    assert e.decode((1 << 2000) + Q(1, 1 << 45), 40) == (1 << 2000, Q(1, 1 << 45))
    print(n, "exact decoding tests, the 1/3 boundary and both endpoint examples pass")


def check_profiles():
    rng = Random(123)
    for _ in range(100):
        a, b = ([rng.randrange(1, 50) for _ in range(rng.randrange(1, 9))]
                for _ in range(2))
        t = rng.random()
        value, p, count, size = e.profile(a, t)
        assert min(p) > 0
        close(sum(p), 1)
        close(exp(value), sum(x**t for x in a))
        close(count, sum(x*log(x*len(a)) for x in p))
        close(size, sum(x*log(x*sum(a)/d) for x, d in zip(p, a)))
        close(value, (1-t)*(log(len(a))-count) + t*(log(sum(a))-size))
        ab = [x*y for x in a for y in b]
        close(e.profile(ab, t)[0], value+e.profile(b, t)[0])
        lo, hi, _ = e.rate_bounds(a, b, 10)
        fine = e.rate_bounds(a, b, 250)[0]
        assert lo-1e-11 <= fine <= hi+1e-11
    x, y = (4,)*5, (1, 1, 1, 1, 16)
    lo, hi, t = e.rate_bounds(x, y)
    close(lo, log(5/4))
    close(t, .5)
    assert lo <= hi
    close(e.rate_bounds(y, x)[1], 0)
    print("Gibbs laws, entropy losses, powers, mesh bounds and log(5/4) gap pass")


def gram(entries, leg):
    out = Counter()
    for (u, x), (v, y) in product(entries.items(), repeat=2):
        if u[:leg]+u[leg+1:] == v[:leg]+v[leg+1:]:
            out[u[leg], v[leg]] += x*y
    return out


def check_hidden_labels():
    u = [[(-1)**((i & j).bit_count()) for j in range(5)] for i in range(8)]
    assert comparison.matmul(list(zip(*u)), u) == [
        [8*int(i == j) for j in range(5)] for i in range(5)]
    labels = [[i//4 for i in range(20)], [4]*16 + list(range(4))]
    for walsh in (False, True):
        def tensor(ls):
            return {(i, i, b): (1 + int(i >= 16))*(u[b][j] if walsh else 1)
                    for i, j in enumerate(ls) for b in (range(8) if walsh else [j])}
        x, y = map(tensor, labels)
        assert x != y
        assert all(gram(x, i) == gram(y, i) for i in range(3))
        if walsh:
            assert {k: abs(v) for k, v in x.items()} == {k: abs(v) for k, v in y.items()}
    print("Matched marginals and all 160 nonzero Walsh entry magnitudes agree")


def check_order():
    for n in range(2, 21):
        # Coefficients in descending order. Check cross inequalities by
        # maximizing each quadratic even on the whole real line.
        polys = [(-4*(n+1)**2, 8*(n+1)*j, 1-4*j*j)
                 for j in range(n+2, 2*n+2)]
        B = [max(map(abs, row))+1 for row in zip(*polys)]
        for a, b, c in polys:
            assert all(v+sign*w > 0 for v, w in zip(B, (a, b, c)) for sign in (1, -1))
            assert Q(4*a*c-b*b, 4*a) == 1
        for u, v in combinations(polys, 2):
            a, b, c = [x+y for x, y in zip(u, v)]
            assert a < 0 and 4*a*c >= b*b
    print("Polynomial cross inequalities for order obstructions of sizes 2 through 20 pass")


def check_triangles():
    N = 48
    S = {1, 2, 4, 5, 10, 11}
    assert max(S) <= N//4
    assert all(x+y != 2*z for x, y, z in product(S, repeat=3) if x != y)
    triples = [(x, y, z) for x, y, z in product(range(1, N+1), repeat=3)
               if y-x in S and z-y in S and (z-x) in {2*d for d in S}]
    assert len(triples) == sum(N-2*d for d in S)
    for i, j in combinations(range(3), 2):
        assert len({(row[i], row[j]) for row in triples}) == len(triples)
    for k in range(1, 100):
        lo, hi, _, _ = e.extraction([(1, k, 1, 1), (1, 1, k, 1), (1, 1, 1, k)])
        close(lo, hi)
        close(lo, log(3) + 2*log(k)/3)
        largest, rate = e.triangle(k, 2*k+1)
        assert largest**3 <= 27*k*k < (largest+1)**3
        close(rate, log(2*k+1)-lo)
    assert e.triangle(8, 12) == (12, 0)
    close(e.triangle(8, 13)[1], log(13/12))
    lo, hi, p, theta = e.extraction([(2, 3, 4, 6), (3, 2, 9, 2)])
    close(lo, log(48))
    close(hi, lo)
    close(p[0], .75)
    close(theta[0], 1)
    print(len(triples), "distinct triangle labels, exact cube thresholds and nonuniform blocks pass")


def check_crossing_and_winding():
    cuts = [{0, 1}, {0, 3}]
    edges = [{i, (i+1) % 4} for i in range(4)]
    flags = {frozenset(f) for edge in edges for k in range(3) for f in combinations(edge, k)}
    assert len(flags) == 9
    assert sum(len(f) <= 1 for f in flags) == 5
    assert all(sum(len(c & edge) == 1 for c in cuts) == 1 for edge in edges)
    x, y, strict = e.crossing(25)
    close(exp(x), 625)
    close(exp(y), 520)
    assert strict and not e.crossing(2)[2]
    for r in range(2, 200):
        assert e.crossing(r)[2] == (r*r > 20+4*r*sqrt(r))
    for a in range(-20, 21):
        _, rank, border, *_ = comparison.pair(a)
        assert rank == 2 and border == 2 + (a != 0)
    print("Crossing patterns, strict bound 625 > 520 and 41 winding table ranks pass")


if __name__ == "__main__":
    check_clock()
    check_decoding()
    check_profiles()
    check_hidden_labels()
    check_order()
    check_triangles()
    check_crossing_and_winding()
