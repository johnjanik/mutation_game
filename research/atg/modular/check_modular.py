"""Independent finite tests for the arithmetic modular window and marked extension."""
from cmath import exp
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm, log, prod
from pathlib import Path
import sys
import unittest

import modular as m

root = Path(__file__).resolve().parents[1]
for folder in ("unbounded", "diagonal", "thom"):
    sys.path.insert(0, str(root / folder))
import diagonal
import thom
import unbounded


def next_power(y, p):
    """Compute p^(1+v_p(y)), treating y=0 separately."""
    if not y:
        return float("inf")
    z = abs(y)
    result = p
    while z % p == 0:
        z //= p
        result *= p
    return result


class ModularTests(unittest.TestCase):
    def test_cutoff_by_congruences(self):
        primes = [2, 3, 5, 7, 11, 13]
        for n in range(1, 14):
            L = lcm(*range(1, n+1))
            for y in range(-500, 501):
                admitted = all(next_power(y, p) > n for p in primes)
                self.assertEqual(admitted, y % L == 0)
            self.assertEqual(sum(all(next_power(y, p) > n for p in primes)
                                 for y in range(L)), 1)

    def test_window_tails(self):
        rows = list(m.shell_data(210))
        for end in (1, 2, 4, 8, 16, 32, 60, 120):
            a, b = m.tail_bounds(end)
            self.assertLess(sum(v for _, v, _ in rows[end:]), a)
            self.assertLess(sum(z for _, _, z in rows[end:]), float(b))
        state = m.clock(1)
        self.assertAlmostEqual(float(state["V"]), .6024088881309216, places=14)
        self.assertAlmostEqual(state["Z"], .9685743909744318, places=14)

    def test_state_ratios_and_prime_powers(self):
        for n in range(1, 101):
            a = m.clock(n)
            self.assertLess(abs(a["recovered_L"]/a["L"]-1), 1e-13)
            self.assertAlmostEqual(a["source"]/a["target"], n)
            self.assertEqual(a["L"], prod(p**sum(p**k <= n for k in range(1, 8))
                                          for p in range(2, n+1)
                                          if unbounded.occupations(p) == {p: 1}))
            if n > 1:
                primes = unbounded.occupations(n)
                self.assertAlmostEqual(a["ratio"], next(iter(primes)) if len(primes) == 1 else 1)
        b = m.clock(2)
        self.assertAlmostEqual(float(b["trace"]), .1699989660654958)
        self.assertAlmostEqual(b["source"], .28436350680033323)

    def test_integer_semigroup_and_haar_dimension(self):
        # Discretize the real coordinate. Increasing the finite precision
        # under integer dilation removes any obstruction at the intermediate step.
        def admitted(x, y):
            if not 0 < x <= 1:
                return False
            return all(next_power(y, p)*x >= 1 for p in [2, 3, 5, 7, 11, 13, 17, 19])

        for k, y, a, b in product(range(1, 21), range(40), range(1, 5), range(1, 5)):
            x = F(k, 20)
            if admitted(x, y):
                direct = admitted(a*b*x, a*b*y)
                self.assertEqual(direct, a*b*x <= 1)
                self.assertEqual(direct, admitted(b*x, b*y) and direct)
        # A source strip [l,u] times M Zhat maps to [ml,mu] times mM Zhat.
        for m0, M in product(range(1, 21), (2, 6, 60, 2520)):
            lo, hi = F(1, 101), F(1, 37)
            self.assertEqual((hi-lo)/M, (m0*hi-m0*lo)/(m0*M))
            self.assertAlmostEqual(log(float(hi/lo))/M,
                                   m0*log(float((m0*hi)/(m0*lo)))/(m0*M))

    def test_tomita_time_and_fourier(self):
        for g, q, t in product([F(-5, 3), F(1, 7), F(2)], [F(-1), F(3, 2), F(5)], [.3, -1, 4]):
            def phase(x):
                return exp(-1j*t*log(abs(x)))
            self.assertAlmostEqual(phase(q*g)/phase(g), phase(q))
            self.assertAlmostEqual(phase(1/g), phase(g).conjugate())
            self.assertAlmostEqual(phase(-g), phase(g))
            self.assertAlmostEqual(exp(-1j*(-1j)*log(abs(q))).real, float(1/abs(q)))
        for m0 in (2, 3, 7):
            self.assertAlmostEqual(m.clock(m0, 1)["phase"], exp(-1j*log(m0)))

    def test_band_inversion(self):
        for r, a in product([2, 3, 5, 7, 17], [1, 4, 10, 100, 4000, 65536, 1000000]):
            j = diagonal.level(diagonal.conductor(r)*a)
            self.assertEqual(m.band(r, a), j)
            depths = m.depths(r, a)
            nu = m.invert(lambda d: m.probe(depths, d), max(depths) + 1)
            self.assertEqual(nu, {d: F(1, j) for d in depths})
            self.assertEqual(sum(w*w for w in nu.values()), F(1, j))
        self.assertEqual(m.depths(3, 10), (33, 129))

    def test_dilation_separates_the_marks(self):
        for (r, s), a in product(combinations([2, 3, 5, 7, 11, 13, 17], 2),
                                 [1, 2, 5, 16, 137, 65536, 10**10]):
            q = m.separate(r, s, a)
            self.assertNotEqual(m.band(r, a*q), m.band(s, a*q))
        self.assertEqual(m.separate(3, 5, 1), 4)
        with self.assertRaises(ValueError):
            m.separate(3, 3, 1)

    def test_phase_mixing_and_tensor_cost(self):
        for N in (3, 6, 30, 210):
            flips = unbounded.coefficients(N)
            masks = [frozenset(T) for k in range(len(flips)+1) for T in combinations(flips, k)]
            neighbors = {S: set() for S in masks}
            for T in masks:
                support = set(unbounded.action(flips, T))
                for S in support:
                    neighbors[S].update(support)
            for S in masks:
                reached = {S}
                for _ in range(len(flips)):
                    reached |= set().union(*(neighbors[T] for T in reached))
                self.assertEqual(reached, {T for T in masks if (len(T)-len(S))%2 == 0})
        for sizes in product(range(1, 8), repeat=3):
            excess = sum(sizes)**2 - sum(x*x for x in sizes)
            self.assertEqual(excess, 2*sum(x*y for x, y in combinations(sizes, 2)))

    def test_dyadic_comparison_and_clock_obstruction(self):
        for power in range(1, 16):
            for changed in range(power+1):
                scale = F(1, 4**changed)
                self.assertEqual(scale*4**changed, 1)
                self.assertLessEqual(scale.denominator, 4**power)
        for k in range(1, 9):
            N = 2**(4**k)
            self.assertEqual(m.band(2, N//4), k)
            self.assertAlmostEqual(log(N), 4**k*log(2))
            self.assertLess(unbounded.SLOPE**2 * k, log(N))

    def test_coefficient_index(self):
        w = thom.combine((1, thom.cylinder(15, 1)), (-1, thom.cylinder(3, 1)))
        idx = 2*thom.pairing(thom.transfer(w))
        self.assertEqual(idx, 2)
        for rank in range(1, 12):
            self.assertEqual(idx*F(rank, 12), F(rank, 6))

    def test_winding_shells_recover_prime_powers(self):
        previous = None
        indices = []
        for n in range(1, 101):
            data = m.clock(n)
            index = data["shell_index"]
            indices.append(index)
            self.assertEqual(index, 2*(data["trace"]-m.clock(n+1)["trace"]))
            current = n*(n+1)*index
            if previous is not None:
                self.assertEqual(previous/current, round(data["ratio"]))
            previous = current
        self.assertEqual(sum(indices), 2*(1-m.clock(101)["trace"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
