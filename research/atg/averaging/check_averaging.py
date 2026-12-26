"""Small exact checks for ATG note 26, independent of the closed formulas."""
from fractions import Fraction as Q
from itertools import product
from math import gcd, lcm, log2, prod
from unittest import TestCase, main

import averaging as m


def height2(column):
    denominator = lcm(*(x.denominator for x in column))
    integers = [int(x*denominator) for x in column]
    content = gcd(*integers)
    return sum((x//content)**2 for x in integers)


def orbit(p, d):
    return [x for x in range(p) if pow(x, d, p) == 1]


def apply(p, h, x):
    return [sum((Q(x[i*u % p], len(h)) for u in h), Q(0)) for i in range(p)]


def possible_scales(target, coeff, M):
    """Closed intervals of real beta mod M with target=beta*coeff mod M
    to within 1/M. Checking real scales also covers dyadic ones.
    """
    eps = Q(1, M)
    if coeff == 0:
        return [(0, M)] if abs(target) <= eps else []
    pieces = []
    for j in range(-abs(coeff)-1, abs(coeff)+2):
        center = Q(target-M*j, coeff)
        lo, hi = max(0, center-eps/abs(coeff)), min(M, center+eps/abs(coeff))
        if lo <= hi:
            pieces.append((lo, hi))
    return pieces


class Checks(TestCase):
    def test_prices_from_primitive_vectors(self):
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 31):
            for d in range(1, p):
                if (p-1) % d:
                    continue
                h = orbit(p, d)
                self.assertEqual(len(h), d)
                for b in (0, 1, 3, 31):
                    x = [b, 1] + [0]*(p-2)
                    y = apply(p, h, x)
                    data = m.prices(p, d, b)
                    self.assertEqual(apply(p, h, y), y)
                    self.assertEqual(Q(sum(t*t for t in y), 1+b*b),
                                     data["real_squared_ratio"])
                    self.assertAlmostEqual(log2(Q(height2(y), height2(x)))/2,
                                           data["probe_bits"])
                    self.assertAlmostEqual(sum(data["finite_bits"].values()), log2(d))
                    self.assertNotIn(p, data["finite_bits"])
                x = [p**3-1+p*int(i == 1) for i in range(p)]
                self.assertAlmostEqual(log2(Q(height2(apply(p, h, x)), height2(x)))/2,
                                       data["faithful_bits"])

    def test_all_blocks_and_both_constructions(self):
        for sizes in ((1,), (1, 2), (1, 3), (1, 2, 3, 6), (1, 2, 4)):
            d = max(sizes)
            for n in range(1, 6):
                blocks = set(map(prod, product(sizes, repeat=n)))
                for k in (1, 2, 4, 7, 10, 20):
                    M = 1 << k
                    data = m.errors(d, n, k)
                    entries = {s: m.block_entries(d, n, k, s) for s in blocks}
                    for s, (t, a, b) in entries.items():
                        self.assertEqual(t*s, 1)
                        self.assertLessEqual(max(abs(t-a), abs(t-b)), Q(1, M))
                        for val in (a, b):
                            self.assertEqual(val.denominator & (val.denominator-1), 0)
                    for i in (1, 2):
                        # Clear all denominators, take the primitive matrix,
                        # use the largest row sum of these constant blocks.
                        den = lcm(*(v[i].denominator for v in entries.values()))
                        nums = {s: int(den*v[i]) for s, v in entries.items()}
                        content = gcd(*nums.values())
                        norm = max(s*u//content for s, u in nums.items())
                        self.assertGreaterEqual(log2(norm)+1e-12, data["lower_bits"])
                        if i == 2:
                            self.assertEqual(norm, d**n)
                        else:
                            self.assertLessEqual(norm, M)
                    self.assertLessEqual(data["lower_bits"], data["upper_bits"]+1e-12)

    def test_short_relation_rigidity(self):
        for d in (2, 3, 4, 5):
            M = 128
            limit = (M-1)//(2*(d+1))
            for i in range(1, limit+1):
                left = possible_scales(1, i, M)
                for j in range(-limit, limit+1):
                    right = possible_scales(Q(1, d), j, M)
                    if any(max(a, c) <= min(b, e)
                           for a, b in left for c, e in right):
                        self.assertEqual(i, j*d)

    def test_mixture_entropy(self):
        for d in (1, 2, 3, 6):
            for n in range(1, 5):
                for b in range(n+1):
                    data = m.mixture(d, n, b)
                    outputs = set()
                    for branch in product(range(d), repeat=b):
                        words = {branch+tail for tail in product(range(d), repeat=n-b)}
                        self.assertFalse(outputs.intersection(words))
                        outputs.update(words)
                        self.assertAlmostEqual(log2(len(words)), data["branch_height_bits"])
                    self.assertAlmostEqual(log2(len(outputs)), data["total_bits"])
                    self.assertAlmostEqual(data["seed_bits"]+data["branch_height_bits"],
                                           data["total_bits"])

    def test_minimal_uniform_permutation(self):
        for p, d in ((3, 2), (5, 4), (7, 3), (13, 6)):
            h = orbit(p, d)
            for size in range(1, 3*d+1):
                if size % d:
                    self.assertNotEqual((Q(1, d)*size).denominator, 1)
                    continue
                outputs = [(u*h[z % d] % p, z) for u in range(p) for z in range(size)]
                self.assertEqual(len(set(outputs)), p*size)
                for u in range(p):
                    column = [v for v, z in outputs[u*size:(u+1)*size]]
                    self.assertEqual([Q(column.count(x), size) for x in range(p)],
                                     apply(p, h, [int(x == u) for x in range(p)]))

    def test_metric_against_single_modulus(self):
        # The sign at 3 acts by multiplication by 5 modulo 6.
        def phi(y, z):
            return ((5 if z % 2 else 1)*y % 6, z)

        pairs = list(product(range(6), repeat=2))
        for x in pairs:
            self.assertEqual(phi(*phi(*x)), x)
            for y in pairs:
                for mod in (2, 6):
                    def same(a, b):
                        return all((i-j) % mod == 0 for i, j in zip(a, b))
                    self.assertEqual(same(x, y), same(phi(*x), phi(*y)))
        self.assertNotEqual(phi(1, 0)[0] % 3, phi(1, 3)[0] % 3)

    def test_seed_divisibility(self):
        L, peak = 1, 0
        for row in m.seed_rows(140):
            j = row["level"]
            L = lcm(j, L)
            count = sum(all(t % i for i in range(2, t)) for t in range(3, j+1))
            level = next(k for k in range(count+1) if L**k % 2**count == 0)
            peak = max(peak, level)
            self.assertEqual(row["independent_bits"], count)
            self.assertEqual(row["independent_seeds_at_level"], level)
            self.assertEqual(row["independent_seeds_through_level"], peak)
        self.assertEqual(m.seeds(8)["independent_seeds_at_level"], 1)
        self.assertEqual(m.seeds(8)["independent_seeds_through_level"], 2)

    def test_invalid(self):
        for func, args in ((m.prices, (9, 1)), (m.prices, (5, 3)),
                           (m.prices, (3, 2, -1)), (m.mixture, (3, 2, 4)),
                           (m.errors, (2, 0, 4)), (m.seeds, (1,))):
            with self.assertRaises(ValueError):
                func(*args)


if __name__ == "__main__":
    main(verbosity=2)
