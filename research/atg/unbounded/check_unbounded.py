"""Finite checks for ATG note 18. Run with Python 3.10+ in the research archive."""
import sys
import unittest
from fractions import Fraction as Fr
from itertools import product
from math import log, sqrt
from pathlib import Path

import unbounded as u

ROOT = Path(__file__).resolve().parents[1]
for name in ("diagonal", "calibration", "thermal", "thom"):
    sys.path.insert(0, str(ROOT / name))
import calibration
import diagonal
import thermal
import thom


def sets(values):
    values = tuple(values)
    for flags in product((0, 1), repeat=len(values)):
        yield frozenset(x for x, bit in zip(values, flags) if bit)


def multiply(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def adjoint(x):
    return [[z.conjugate() for z in col] for col in zip(*x)]


class ProductTests(unittest.TestCase):
    def test_rational_seed(self):
        count = 0
        for r, a, b, xi in product((2, 3, 5, 11), range(1, 55), range(1, 21),
                                   (-1, 16, Fr(161, 10), 65536, 65537)):
            n = Fr(a, b)
            N = u.corrected(r, n)
            j, k = u.band(xi), u.kappa(N)
            self.assertEqual((N, u.occupations(N), j+k), diagonal.seed(r, n, xi))
            self.assertEqual(u.energy(j+k), diagonal.energy(j+k))
            count += 1
        self.assertEqual(count, 21600)
        for p in (2, 3, 5, 7):
            self.assertEqual(u.corrected(p, Fr(1, diagonal.conductor(p))), 1)
        for wrong in (1, 4, 9, 15):
            with self.assertRaises(ValueError):
                u.corrected(wrong, 1)

    def test_corner_and_inactive_bits(self):
        for r, a, b, bits in product((2, 3, 5), range(1, 13), range(1, 7),
                                     sets([2, 3, 5, 7])):
            n = Fr(a, b)
            N = u.corrected(r, n)
            coords = {p: n if p not in bits else -n if p == r else n / p
                      for p in (2, 3, 5, 7)}
            integral = all(v.denominator % p for p, v in coords.items())
            self.assertEqual(integral, n.denominator == 1 and bits <= u.occupations(N).keys())
            if integral:
                for p, y in coords.items():
                    self.assertEqual(y, thermal.coordinate(r, n.numerator, bits, p))
            for p in u.occupations(N):
                value = n if p not in bits else -n if p == r else n / p
                after = n if p in bits else -n if p == r else n / p
                self.assertEqual(value.denominator % p == 0, after.denominator % p == 0)

    def test_shift_connection_estimates(self):
        for r, a, b, q in product((2, 3, 5), range(1, 22), range(1, 11),
                                   (Fr(1, 6), Fr(2, 5), Fr(7, 2), Fr(12), Fr(1))):
            n = Fr(a, b)
            m, z = u.corrected(r, n), u.corrected(r, q*n)
            self.assertTrue(m <= z*q.denominator and z <= m*q.numerator)
            left, right = u.coefficients(m), u.coefficients(z)
            dist2 = sum((left.get(p, 0)-right.get(p, 0))**2 for p in left.keys() | right.keys())
            self.assertLessEqual(dist2, log(q.numerator*q.denominator)+1e-12)
            left, right = u.coefficients(m, True), u.coefficients(z, True)
            dist = sqrt(sum((left.get(p, 0)-right.get(p, 0))**2
                            for p in left.keys() | right.keys()))
            limit = abs(sqrt(u.kappa(m))-sqrt(u.kappa(z)))
            if min(m, z) > 1:
                limit += 2*sqrt(u.kappa(m)*log(q.numerator*q.denominator)/log(m))
            self.assertLessEqual(dist, limit+1e-12)

    def test_marked_exchange_directions(self):
        for N in (2, 3, 4, 12, 15, 30, 60, 105, 210, 2310):
            raw, short = u.coefficients(N), u.coefficients(N, True)
            self.assertAlmostEqual(sum(w*w for w in short.values()), u.kappa(N))
            for bits in sets(raw):
                old = {s: v for _, s, v in thermal.exchanges(N, bits)}
                self.assertEqual(u.action(raw, bits), old)
                for s, value in u.action(short, bits).items():
                    self.assertAlmostEqual(value, old[s]*sqrt(u.kappa(N)/log(N)))

    def test_product_square_orientation_and_positivity(self):
        # Apply D twice, including a frozen bit and the reflected copy.
        for N, xi, c, compressed in product((1, 3, 4, 15, 35, 210),
                                            (Fr(-1, 2), 18, 70000), (0, 1), (False, True)):
            weights = u.coefficients(N, compressed)

            def apply(bits):
                return u.action(weights, bits) | {bits: u.real_term(xi, bits, c)}

            for S in sets(set(weights) | {2}):
                y = apply(S)
                squared = {}
                for T, a in y.items():
                    for V, b in apply(T).items():
                        squared[V] = squared.get(V, 0) + a*b
                self.assertAlmostEqual(squared.pop(S), u.band(xi) + (u.kappa(N) if compressed else log(N)))
                self.assertTrue(all(abs(x) < 1e-11 for x in squared.values()))
                slower = u.real_term(xi, S, c, True)
                for T, a in y.items():
                    anti = a * (slower + u.real_term(xi, T, c, True))
                    self.assertAlmostEqual(anti, 2*u.band(xi)**.75 if T == S else 0)
                    # Reversal of the entire block, then conjugation by grading.
                    self.assertAlmostEqual(a, (-1)**(c*(1+len(S)+len(T))) *
                                           (u.real_term(xi, S) if S == T else u.action(weights, S)[T]))

    def test_clifford_doubling_convention(self):
        # matrices on C^2 (Pauli coordinate) times C^2 (even and odd inputs)
        W = [[1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0], [0, 1, 0, 0]]
        s1 = [[0, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0]]
        s1g = [[0, 0, 1, 0], [0, 0, 0, -1], [1, 0, 0, 0], [0, -1, 0, 0]]
        s2 = [[0, 0, -1j, 0], [0, 0, 0, -1j], [1j, 0, 0, 0], [0, 1j, 0, 0]]
        s3g = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]]
        s3 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]
        for x, expected in ((s1, s1g), (s2, s2), (s3g, s3)):
            self.assertEqual(multiply(multiply(W, x), adjoint(W)), expected)

    def test_rotation(self):
        # Rotate the original seed and the inserted seed, fixing the complement.
        # The final 0,2 corner must give the *entire* new Haar representation.
        X = [[2, 0, 0], [0, 3, 5j], [0, -5j, 7]]
        W = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]
        actual = multiply(multiply(W, X), adjoint(W))
        self.assertEqual(actual, [[3, 0, 5j], [0, 2, 0], [-5j, 0, 7]])

    def test_connection_witness(self):
        previous = 0
        for k in range(1, 11):
            a, b, lo, hi, worst = u.band_pair(k)
            self.assertGreater(worst, previous)
            previous = worst
            self.assertAlmostEqual(worst, hi-(lo+hi)/2)
            for exponent in (a, b):
                N = 2**exponent
                self.assertEqual(N % 4, 0)
                self.assertEqual(u.kappa(N), k)
            # C_N eigenvector v=(1,1)/sqrt(2), with Gamma = diag(1,-1).
            w = [(1 + (sqrt(k)+s)/sqrt(1+k))/(2*sqrt(2)) for s in (-1, 1)]
            length2 = sum(v*v for v in w)
            self.assertAlmostEqual(length2, .5*(1+sqrt(k/(1+k))))
            self.assertGreaterEqual(length2, .5)
            self.assertAlmostEqual((-w[0]+sqrt(k)*w[1])/sqrt(1+k), w[0])
            self.assertAlmostEqual((w[1]+sqrt(k)*w[0])/sqrt(1+k), w[1])

    def test_metric_and_calibration(self):
        self.assertEqual(u.GROUND, calibration.GAP)
        self.assertEqual(u.SLOPE, calibration.DELTA)
        self.assertLess(calibration.safe_bound()+float(u.SLOPE)/10, .974)
        original = [u.energy(k) for k in range(1, 8)]
        new = original.copy()
        new[3] += float(u.SLOPE)/20
        self.assertTrue(all(a < b for a, b in zip(new, new[1:])))
        self.assertEqual([a != b for a, b in zip(new, original)].count(True), 1)
        negative = u.GROUND * u.real_term(Fr(1, 2), ())
        positive = u.GROUND * u.real_term(Fr(-1, 2), ())
        self.assertEqual(positive - negative, 1)

    def test_induced_pairings(self):
        for m in (3, 5, 15, 105):
            h, hminus = (sum(thermal.cylinder_trace(m, r).values()) for r in (1, -1))
            induced = thom.pairing(thom.transfer(thom.cylinder(m, 1)))
            self.assertEqual(induced, h - hminus)
            self.assertEqual(diagonal.pairing(m, [1])[-1], 2*induced)
        self.assertEqual(diagonal.pairing(15, [1])[-1]-diagonal.pairing(3, [1])[-1], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
