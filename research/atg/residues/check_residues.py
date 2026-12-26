"""Independent finite checks for the statements in ATG note 25."""

from fractions import Fraction as Q
from itertools import product
from math import gcd, lcm, log2, prod
import unittest

import residues as m


def rank(matrix):
    """Eliminate over Q."""
    rows = [list(row) for row in matrix]
    r = 0
    for col in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(r + 1, len(rows)):
            if rows[i][col]:
                factor = rows[i][col] / rows[r][col]
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[r])]
        r += 1
    return r


def orders(p):
    return [a for a in range(1, p) if (p - 1) % a == 0]


def residue_matrix(p, h):
    matrix = [[Q(0)] * p for _ in range(p)]
    for j in range(p):
        for u in h:
            matrix[u * j % p][j] += Q(1, len(h))
    return matrix


def observed(matrix, omitted):
    size = len(matrix)
    result = [[Q(0)] * size for _ in range(size)]
    for j in range(size):
        if j != omitted:
            col = [(i, row[j]) for i, row in enumerate(matrix) if row[j]]
            for i, x in col:
                for k, y in col:
                    result[i][k] += x * y
    return result


def count_orbits(modulus, group):
    return len({min(t * x % modulus for t in group) for x in range(modulus)})


def direct_drop(p, h, num, den):
    # The real source ranges over (1/2, den/num]. Choose z vanishing
    # at earlier prime powers. Enumerate its p-digit and the aligning unit.
    if Q(den, num) <= Q(1, 2) or Q(num - den, 2 * den) >= Q(1, p):
        return False
    for z in range(p):
        left, right = den * z % p, num * z % p
        if left != right and any(u * left % p == right for u in h):
            return True
    return False


class Residues(unittest.TestCase):
    def test_rank_entropy_and_descent(self):
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31):
            for a in orders(p):
                h, data = m.subgroup(p, a), m.field(p, a)
                matrix = residue_matrix(p, h)
                self.assertEqual(len(h), a)
                self.assertEqual(rank(observed(matrix, 0)), data["rank_x"])
                self.assertEqual(rank(observed(matrix, 1)), data["rank_y"])
                self.assertEqual(rank(matrix), len(list(m.orbits(p, a))))
                descends = all(matrix[i] != matrix[j] or
                               matrix[(i+1) % p] == matrix[(j+1) % p]
                               for i in range(p) for j in range(p))
                self.assertEqual(descends, data["sufficient"])
                self.assertEqual(data["rank_y"] <= data["rank_x"], descends)
                entropy = sum(-t * log2(t) for t in matrix[1] if t)
                self.assertAlmostEqual(entropy, data["loss_bits"])
                self.assertEqual(data["displacement_ratio"], 1 - matrix[1][1])
                self.assertAlmostEqual(log2((p-1) / data["rank_x"]), entropy)
                self.assertAlmostEqual(log2(p / rank(matrix)), data["all_bits"])

    def test_local_norms_and_scalar_normalization(self):
        # Compute the product of finite norms from all distinct nonzero
        # entries. The real norm of a scaled orthogonal projection is |c|.
        for p in (2, 3, 7, 13, 19, 31):
            for a in orders(p):
                norms = m.finite_norms(p, a)
                self.assertNotIn(p, norms)
                self.assertEqual(prod(norms.values()), a)
                matrix = residue_matrix(p, m.subgroup(p, a))
                entries = {v for row in matrix for v in row if v}
                for n in (1, 2, 4):
                    values = {prod(word) for word in product(entries, repeat=n)}
                    for c in (Q(1), Q(a**n), Q(-3, 10), Q(7, 3)):
                        nums = [abs(c*x) for x in values]
                        finite_product = Q(lcm(*(x.denominator for x in nums)),
                                           gcd(*(x.numerator for x in nums)))
                        self.assertEqual(finite_product * abs(c), a**n)

    def test_rank_growth_and_joint_labels(self):
        for p in (3, 5, 7, 11):
            L = lcm(*range(1, p))
            # Two actions on the parent and each possible projection at p.
            e = L * pow(L, -1, p)
            for a in orders(p):
                h = m.subgroup(p, a)
                for signs in ((1,), (1, -1)):
                    group = [(x + e * (t - x)) % (p*L)
                             for t in h for x in signs]
                    before = count_orbits(L, group)
                    after = count_orbits(p*L, group)
                    self.assertEqual(after == p * before, a == 1)
                if a == 2:
                    shared = count_orbits(p*L, (1, -1))
                    self.assertEqual(shared, (p*L + 2) // 2)
                    self.assertLess(shared, p * before)
        for modulus in (15, 21, 35, 105):
            units = [u for u in range(modulus) if gcd(u, modulus) == 1]
            local = [u for u in units if u*u % modulus == 1]
            common = {min(x, modulus-x) for x in units}
            split = {min(u*x % modulus for u in local) for x in units}
            self.assertEqual(Q(len(common), len(split)), Q(len(local), 2))

    def test_direct_arrow_enumeration(self):
        for p in (2, 3, 5, 7, 11, 13, 17, 19):
            for a in orders(p):
                h = m.subgroup(p, a)
                for num in range(2, 3 * p + 1):
                    for den in range(1, num):
                        if gcd(num, den) != 1:
                            continue
                        truth = direct_drop(p, h, num, den)
                        for q in (Q(num, den), Q(den, num)):
                            self.assertEqual(truth, m.arrow(p, a, q)["drop"])
        self.assertFalse(m.arrow(3, 2, 1)["drop"])
        self.assertFalse(m.arrow(7, 3, "11/10")["drop"])
        self.assertTrue(m.arrow(7, 3, "9/8")["drop"])
        self.assertEqual(m.arrow(3, 2, "5/4")["sign_scale"], 8)
        self.assertEqual(m.arrow(3, 2, "14/13")["sign_precision"], 3)
        self.assertEqual(m.arrow(3, 2, "11/10")["sign_scale"], 9)

    def test_detection_and_optimal_sign(self):
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 43, 61, 211):
            labels = list(m.labels(p))
            for a in orders(p):
                hits = [ell for ell, r, q in labels if m.arrow(p, a, q)["drop"]]
                self.assertEqual(hits, m.prime_divisors(a))
                if p > 2 and m.field(p, a)["dyadic"]:
                    self.assertEqual(m.arrow(p, a, labels[0][2])["drop"], a > 1)
            if p > 2:
                first = (3*p+1)//2
                self.assertEqual(labels[0], (2, p-1, Q(first, first-1)))
                for num in range(2, first):
                    for den in range(1, num):
                        if gcd(num, den) == 1:
                            self.assertFalse(direct_drop(p, (1, p-1), num, den))

    def test_positive_measure_witness(self):
        for p in (3, 5, 7, 11, 13):
            for n in range(p, 120):
                q, power = m.sign_witness(p, n)
                a, b = q.numerator, q.denominator
                L = lcm(*range(1, n+1))
                z = L // power
                self.assertTrue(n <= b < n+power and a <= 2*n)
                self.assertNotEqual(z % p, 0)
                self.assertEqual((a-b)*z % lcm(*range(1, p)), 0)
                self.assertEqual((a+b)*z % power, 0)
                self.assertEqual((a-b)*z % (L // power), 0)
                self.assertGreater(m.arrow(p, 2, q)["sign_scale"], n)

    def test_word_ranks(self):
        for p in (3, 5, 7):
            for a in orders(p):
                for n in range(1, 5):
                    for b in range(1, n + 1):
                        blocks = [list(product(range(1, p), repeat=length))
                                  for length in [n+1-b]+[1]*(b-1)]
                        # Canonicalize each block independently.
                        h = m.subgroup(p, a)
                        reps = {tuple(min(tuple(t*x % p for x in block)
                                          for t in h) for block in word)
                                for word in product(*blocks)}
                        data = m.copies(p, a, n, b)
                        self.assertEqual(data["rank"], len(reps))
                        self.assertEqual(len(reps)*data["overhead"], (p-1)**n)

    def test_invalid_arguments(self):
        for args in ((1, 1), (9, 1), (3, 0), (5, 3), (7, -1)):
            with self.assertRaises(ValueError):
                m.field(*args)
        with self.assertRaises(ValueError):
            m.arrow(3, 2, 0)
        with self.assertRaises(ValueError):
            m.sign_witness(3, 2)
        with self.assertRaises(ValueError):
            m.copies(3, 2, 2, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
