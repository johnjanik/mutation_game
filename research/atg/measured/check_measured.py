"""Independent finite checks for note 20. No numerical libraries required."""
import cmath
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import gcd, lcm, log, sqrt
from pathlib import Path
import sys
import unittest

import measured as m

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "modular"))
sys.path.insert(0, str(ROOT / "thom"))
import modular
import thom


def assignment_cost(b, r, c, s):
    """Exhaust bijections by subset DP. Use only digits constrained by either coset."""
    L = lcm(b, c)
    left = list(range(r % b, L, b))
    right = list(range(s % c, L, c))
    size = lcm(len(left), len(right))
    left *= size//len(left)
    right *= size//len(right)
    assert size <= 12
    # First divisor of L giving a discrepancy must be a prime power.
    def edge(x, y):
        for j in range(2, L+1):
            if not L % j and (x-y) % j:
                return 1/(1+log(j))
        return 0.0

    costs = [[edge(x, y) for y in right] for x in left]

    @lru_cache(None)
    def match(mask):
        i = mask.bit_count()
        if i == size:
            return 0.0
        return min(costs[i][j]+match(mask | (1 << j))
                   for j in range(size) if not mask & (1 << j))

    return match(0)/size


def mv(A, x):
    return tuple(sum(a*b for a, b in zip(row, x)) for row in A)


def sub(u, v):
    return tuple(a-b for a, b in zip(u, v))


def pauli(d, k):
    return ((0, d-1j*k), (d+1j*k, 0))


class GeometryTests(unittest.TestCase):
    def test_height_and_time(self):
        for a, b in product(range(1, 46), repeat=2):
            q = Q(a, b)
            reading = m.arrow(q, .75)
            local = tuple(reading["changes"].values())
            self.assertAlmostEqual(sum(local), 0)
            self.assertAlmostEqual(reading["phase"], cmath.exp(-.75j*log(q)))
            predicted = log(max(a, b)//gcd(a, b))
            for key in ("height", "max_height", "index_height"):
                self.assertAlmostEqual(reading[key], predicted)
            actual = max(abs(sum(subset)) for i in range(len(local)+1)
                         for subset in combinations(local, i))
            self.assertAlmostEqual(actual, predicted)
            self.assertAlmostEqual(m.arrow(1/q, .75)["phase"], reading["phase"].conjugate())

    def test_frequency_is_small_near_one(self):
        for k in (10, 100, 10**5, 10**8):
            a = m.arrow(Q(k+1, k))
            self.assertLess(abs(a["frequency"]), 1/k)
            self.assertAlmostEqual(a["height"], log(k+1))
            self.assertEqual(a["relative_indices"], (Q(1, k+1), Q(1, k)))

    def test_matching_bijections(self):
        # Enumerate every residue pair in a family including coprime,
        # nested and incompatible cylinders. No use of the overlap formula here.
        for b, c in product(range(1, 13), repeat=2):
            if lcm(b, c) > 12:
                continue
            for r, s in product(range(b), range(c)):
                d = m.distance(b, r, c, s)
                self.assertAlmostEqual(d["distance"], assignment_cost(b, r, c, s))
                self.assertEqual(d, m.distance(c, s-c, b, r+2*b))
                self.assertEqual(sum(d["first"].values())+d["equal"], 1)

    def test_exact_jumps(self):
        a = m.distance(2, 0, 3, 0)
        self.assertEqual(a["first"], {2: Q(1, 2), 3: Q(1, 6)})
        self.assertEqual(a["equal"], Q(1, 3))
        self.assertAlmostEqual(a["distance"], .374725614248238)
        for p in [2, 3, 5, 7, 11, 13, 29]:
            i = m.distance(p, 1, p, 0)["distance"]
            self.assertAlmostEqual(i, 1/(1+log(p)))
            self.assertAlmostEqual(m.distance(1, 0, p, 0)["distance"], i*(1-1/p))
        self.assertEqual(m.distance(105, 1, 105, 1)["equal"], 1)
        self.assertEqual(m.distance(105, 1, 105, 16)["first"], {7: 1})

    def test_triangle_inequality(self):
        points = [(1, 0), (2, 0), (3, 2), (4, 3), (6, 1), (15, 1),
                  (35, 18), (60, 0), (105, 23), (240, -17)]
        d = {(x, y): m.distance(*x, *y)["distance"] for x, y in product(points, repeat=2)}
        for x, y, z in product(points, repeat=3):
            self.assertLessEqual(d[x, z], d[x, y]+d[y, z]+1e-13)

    def test_tensor_height_and_scaling(self):
        tensors = ((1, Q(1, 2), Q(-3, 5)), (0, 0, 2), (2, 0, 3, 7),
                   (Q(17, 15), Q(-2, 3)), (Q(5, 2), Q(-5, 6), 0))
        for A in tensors:
            a = m.tensor(A)
            self.assertAlmostEqual(a["height"], a["primitive_height"])
            for q in (Q(5, 17), -3, Q(-101, 100)):
                self.assertAlmostEqual(m.tensor(t*q for t in A)["height"], a["height"])
            for B in tensors:
                ab = m.tensor(x*y for x, y in product(A, B))
                self.assertAlmostEqual(ab["height"], a["height"]+m.tensor(B)["height"])
        self.assertEqual(m.tensor(tensors[0])["norm2"], 161)

    def test_local_readings_give_tensor_loss(self):
        for p, j in product((2, 3, 5, 11), range(1, 9)):
            q = p**j
            eta = m.arrow(q)["changes"][p]
            self.assertAlmostEqual(log(2)-log(1+cmath.exp(-eta).real), log(2*q/(1+q)))
            self.assertAlmostEqual(m.tensor([1, q])["height"], log(1+q*q)/2)

    def test_density_and_state_bounds(self):
        a, ref = m.states(), modular.clock(1)
        self.assertAlmostEqual(a["V"], float(ref["V"]))
        self.assertAlmostEqual(a["Z"], ref["Z"])
        self.assertAlmostEqual(a["distance_lower"], .06675148974182787)
        self.assertAlmostEqual(a["distance_upper"], .13726011512278957)
        self.assertAlmostEqual(a["trace_vs_state"]+a["state_vs_trace"],
                               a["state_depth"]-a["trace_depth"])
        self.assertLess(a["distance_upper"], sqrt(a["state_vs_trace"]/2))
        for key in a:
            self.assertAlmostEqual(m.states(90)[key], a[key], places=13)

    def test_state_integrals_by_midpoints(self):
        # Independent quadrature in the original real coordinate.
        a = m.states()
        total = [0.0]*5
        for n in range(1, 24):
            steps, L = 1100, lcm(*range(1, n+1))
            for k in range(steps):
                x = (n+(k+.5)/steps)/(n*(n+1))
                t = 1/(L*steps*n*(n+1)*a["V"])
                p = t*a["c"]/x
                delta = (t, p, max(0, t-p), p*log(p/t), t*log(t/p))
                total = [v+z for v, z in zip(total, delta)]
        for v, z in zip(total, [1, 1, a["distance_upper"], a["state_vs_trace"], a["trace_vs_state"]]):
            self.assertLess(abs(v-z), 2e-7)

    def test_pauli_spectrum_and_commutators(self):
        v = (3+4j, -2j)
        for d, k, eta in product((.5, -.5, 9), (1, 3.2, 11), (log(2), -log(7))):
            A, B = pauli(d, k), pauli(d, k+eta)
            lhs = mv(A, mv(A, v))
            for u, w in zip(lhs, v):
                self.assertAlmostEqual(u, (d*d+k*k)*w)
            for u, w in zip(sub(mv(B, v), mv(A, v)), mv(pauli(0, eta), v)):
                self.assertAlmostEqual(u, w)
            self.assertEqual(mv(pauli(-d, k), v[::-1])[::-1], tuple(-x for x in mv(A, v)))

    def test_pairs_and_reversal(self):
        for q, r in product([Q(1), Q(2, 5), Q(21, 20)], repeat=2):
            x, y = m.arrow(q), m.arrow(r)
            self.assertAlmostEqual(x["phase"]*y["phase"].conjugate(),
                                   (y["phase"]*x["phase"].conjugate()).conjugate())
            def options(changes):
                return [sum(t) for j in range(len(changes)+1)
                        for t in combinations(changes.values(), j)]
            combined = max(abs(a+b) for a, b in product(options(x["changes"]), options(y["changes"])))
            self.assertAlmostEqual(combined, x["max_height"]+y["max_height"])

    def test_winding_indices(self):
        w = thom.combine((1, thom.cylinder(15, 1)), (-1, thom.cylinder(3, 1)))
        index = 2*thom.pairing(thom.transfer(w))
        self.assertEqual(index, 2)
        V = m.states()["V"]
        for a, b in [(101, 100), (2, 3), (1, 1), (7, 45)]:
            x, y = [index/(2*V*j) for j in (a, b)]
            self.assertAlmostEqual(log(x/y), m.arrow(Q(a, b))["frequency"])
            self.assertAlmostEqual(log(1/(V*min(x, y))), m.arrow(Q(a, b))["height"])

    def test_invalid_inputs(self):
        for f, args in [(m.tensor, ([],)), (m.tensor, ([0, 0],)), (m.arrow, (-1,)),
                        (m.arrow, (0,)), (m.distance, (0, 1, 3, 0)), (m.states, (0,))]:
            with self.assertRaises(ValueError):
                f(*args)

    def test_sharp_scale_on_doubling(self):
        # A segment of the log-depth orbit where w_2 squared is defined.
        eps = m.states()["coefficient_scale"]
        shift = log(2)
        for offset in (0.1, 0.25, 0.63):
            depths = [offset+k*shift for k in range(3)]
            f = [cmath.exp(1j*cmath.pi*s/shift) for s in depths]
            self.assertAlmostEqual(f[0], -f[1])
            self.assertAlmostEqual(abs(f[1]-f[0])*eps, shift)
            for t in (-1, .3, 4):
                self.assertAlmostEqual(cmath.exp(1j*t*shift)*m.arrow(2,t)["phase"], 1)

    def test_coefficient_distance_by_finite_optimum(self):
        eps = log(2)/2
        a = m.states()
        self.assertAlmostEqual(a["coefficient_distance"], .3960489747989935)
        # TV duality on a partition that includes the density crossing.
        breaks = [1, a["c"]] + [1/n for n in range(2, 9)]
        differences = []
        for hi, lo in zip(breaks, breaks[1:]):
            L = lcm(*range(1, int(2/(hi+lo))+1))
            differences.append(((hi-lo)/a["V"]-log(hi/lo)/a["Z"])/L)
        differences.append(-sum(differences))
        best = max(sum(y*z for y,z in zip(bits, differences))
                   for bits in product([0, 1], repeat=len(differences)))
        self.assertAlmostEqual(best/eps, a["coefficient_distance"])

    def test_coefficient_metric_obstruction(self):
        for j in range(16):
            b = 12*2**j
            d = m.distance(2*b, 0, 2*b, b)
            self.assertEqual(d["first"], {2**(j+3): 1})
            self.assertLess(d["distance"], 1/log(2))
            self.assertAlmostEqual(d["distance"], 1/(1+(j+3)*log(2)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
