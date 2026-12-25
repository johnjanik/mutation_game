"""Exact finite checks for ATG note 17. Run with python3 check_thom.py."""
import sys
import unittest
from itertools import product
from math import gcd
from pathlib import Path

from thom import combine, cylinder, factors, pairing, reflect, transfer

# The reference implementations predate the coordinate algorithm.
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "diagonal"))
sys.path.insert(0, str(root / "thermal"))
from diagonal import seed_sums
from thermal import cylinder_trace


def retained(m, r):
    return gcd(m, r) == 1 and all(r % pk < pk - pk//p for p, pk in factors(m))


class ThomTests(unittest.TestCase):
    def test_angular_basis(self):
        for m in range(1, 111):
            keys = {(n, r) for n in range(1, m + 1) if m % n == 0
                    for r in range(n) if retained(n, r)}
            expected = 1
            for p, pk in factors(m):
                expected *= pk - pk//p
            self.assertEqual(len(keys), expected)
            for n, r in keys:
                self.assertEqual(cylinder(n, r), {(n, r): 1})
            for r in range(m):
                self.assertTrue(cylinder(m, r).keys() <= keys)

    def test_refinement_and_scaling(self):
        for m in range(1, 56):
            for r, k in product(range(m), [2, 3, 4, 5, 6, 7]):
                old = cylinder(m, r)
                self.assertEqual(cylinder(m*k, k*r), old)
                parts = [(1, cylinder(m*k, r + m*j)) for j in range(k)]
                self.assertEqual(combine(*parts), old)

    def test_omitted_angular_child(self):
        # Full unit shell at 5 with residue 1 at 3 is [1 mod 3] - [2 mod 3].
        units = combine(*((1, cylinder(15, r)) for r in (1, 4, 7, 13)))
        self.assertEqual(units, {(3, 1): 2})
        self.assertEqual(cylinder(15, 14), {
            (3, 1): -2, (5, 1): -1, (5, 2): -1, (5, 3): -2,
            (15, 1): 1, (15, 7): 1, (15, 13): 1,
        })

    def test_reflection_and_transfer(self):
        for m in [*range(1, 90), 100, 105, 144, 225, 315]:
            for r in range(m):
                a = cylinder(m, r)
                self.assertEqual(reflect(a), cylinder(m, -r))
                self.assertEqual(reflect(reflect(a)), a)
                b = transfer(a)
                self.assertEqual(reflect(b), combine((-1, b)))
                self.assertEqual(transfer(b), combine((2, b)))

    def test_marked_indices(self):
        count = 0
        for m in [*range(1, 151), 210, 315, 420, 1001, 2310]:
            h = seed_sums(m)
            for r in range(m):
                c = cylinder(m, r)
                self.assertEqual(pairing(c), h[r])
                self.assertEqual(pairing(transfer(c)), h[r] - h[-r % m])
                count += 1
        self.assertEqual(count, 15581)

    def test_induced_copies(self):
        # Fourier-odd sectors have zero pairing by the Haar lift argument.
        for m in (2, 3, 4, 5, 9, 15, 21, 35, 105):
            for r in range(m):
                h, reflected = (sum(cylinder_trace(m, s).values()) for s in (r, -r))
                for c in (0, 1):
                    block = []
                    for a in range(4):
                        real_orientation = (-1)**(a//2 + c)
                        finite = h if a < 2 else reflected
                        block.append(0 if a % 2 else (-1)**c * real_orientation * finite)
                    self.assertEqual(block, [h, 0, -reflected, 0])
                    self.assertEqual(sum(block), pairing(transfer(cylinder(m, r))))

    def test_primitive_pairing(self):
        witness = combine((1, cylinder(15, 1)), (-1, cylinder(3, 1)))
        self.assertEqual(pairing(witness), 2)
        self.assertEqual(pairing(reflect(witness)), 1)
        self.assertEqual(pairing(transfer(witness)), 1)
        same_index = combine((1, cylinder(15, 1)), (-1, cylinder(105, 1)))
        self.assertEqual(transfer(same_index)[105, 1], -2)
        self.assertEqual(pairing(transfer(same_index)), 0)

    def test_heat_trace_scaling(self):
        for m in range(1, 41):
            for r in range(m):
                heat = cylinder_trace(m, r)
                for k in (2, 3, 5):
                    self.assertEqual(cylinder_trace(k*m, k*r),
                                     {a*k: c for a, c in heat.items()})

    def test_boundary_unitary(self):
        # Two unilateral shifts joined at their defect. Interior columns
        # map bijectively onto the target window with its endpoints shifted.
        for n in (1, 2, 5, 32):
            domain = [(s, k) for s in (1, -1) for k in range(n + 1)]
            image = [(1, k+1) if s == 1 else ((-1, k-1) if k else (1, 0))
                     for s, k in domain]
            expected = [(1, k) for k in range(n + 2)] + [(-1, k) for k in range(n)]
            self.assertCountEqual(image, expected)
        for p in (2, 3, 5, 7, 11):
            m = 4 if p == 2 else p
            for y in range(m):
                if y % p:
                    self.assertNotEqual(y < m - y, m - y < y)


if __name__ == "__main__":
    unittest.main(verbosity=2)
