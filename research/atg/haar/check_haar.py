"""Independent finite checks for note 27. Run with python3 check_haar.py."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import gcd, log
from unittest import TestCase, main

import haar


def variation(x, y):
    return sum(abs(a-b) for a, b in zip(x, y))/2


def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for x in range(n+1):
            for tail in compositions(n-x, k-1):
                yield (x,)+tail


def blocks(n):
    """Unordered partitions of the first n points."""
    if not n:
        yield ()
        return
    for old in blocks(n-1):
        yield old+((n-1,),)
        for i in range(len(old)):
            yield old[:i]+(old[i]+(n-1,),)+old[i+1:]


def projection(parts):
    n = sum(map(len, parts))
    columns = [None]*n
    for block in parts:
        col = [Q(int(i in block), len(block)) for i in range(n)]
        for j in block:
            columns[j] = col
    return columns


class HaarChecks(TestCase):
    def test_generated_rings(self):
        for m in range(2, 37):
            for g in range(1, m):
                if gcd(m, g) != 1:
                    continue
                data = haar.ring(m, [g])
                h = {pow(g, j, m) for j in range(m)}
                self.assertEqual(h, set(data["group"]))
                columns = projection(data["orbits"])
                self.assertEqual(sum(row[j] for j, row in enumerate(columns)),
                                 data["rank"])
                den = max(v.denominator for col in columns for v in col)
                self.assertEqual(den, len(h))
                out = den
                while gcd(m, out) > 1:
                    out //= gcd(m, out)
                self.assertEqual(out, data["outside_denominator"])
                self.assertEqual(data["preserves"], m**m % den == 0)
                self.assertEqual(data["extra_primes"], sorted({
                    q for p in haar.factor(m) for q in haar.factor(len({x % p for x in h}))
                    if m % q
                }))
                self.assertLessEqual(sum(data["primitive_tensor_losses"].values()),
                                     log(den)+1e-10)
        self.assertEqual(haar.ring(15, [4, 11])["order"], 4)

    def test_nine_and_phases(self):
        J, K = haar.ring(9, [4]), haar.ring(9, [8])
        self.assertTrue(J["preserves"])
        self.assertFalse(K["preserves"])
        self.assertEqual((J["rank"], K["rank"]), (5, 5))
        for n in range(1, 33):
            self.assertEqual((3**(n*n)) % 2, 1)
            self.assertEqual((9**(n*n)) % 3, 0)
            self.assertEqual(Q(3**(n*n), 2) % 1, Q(1, 2))

    def test_optimal_balancing(self):
        for m, d, n, k in [(3, 2, 1, 2), (3, 2, 2, 1), (7, 3, 1, 1),
                            (7, 6, 1, 1), (9, 3, 1, 1), (5, 4, 1, 1),
                            (3, 2, 1, 0), (3, 1, 2, 1)]:
            M, D = m**k, d**n
            law = [Q(1, D)]*D
            best = min(variation([Q(x, M) for x in counts], law)
                       for counts in compositions(M, D))
            data = haar.sample(m, d, n, k)
            self.assertEqual(best, data["variation"])
            self.assertEqual(best == 0, bool(data["remainder"] == 0))

    def test_worst_inputs(self):
        for m, g, n, k in [(3, 2, 3, 2), (7, 2, 2, 2),
                            (9, 4, 1, 2), (9, 8, 2, 1)]:
            h = haar.subgroup(m, [g])
            group = list(product(h, repeat=n))
            D, M = len(group), m**k
            errors = []
            for x in product(range(m), repeat=n):
                ys = [tuple(i*j % m for i, j in zip(x, u)) for u in group]
                approx = [ys[j % D] for j in range(M)]
                vals = set(ys)
                errors.append(variation([Q(ys.count(y), D) for y in vals],
                                        [Q(approx.count(y), M) for y in vals]))
            self.assertEqual(max(errors), haar.sample(m, len(h), n, k)["variation"])

    def test_optimal_stopping_tree(self):
        for m in range(2, 12):
            for D in range(1, 24):
                expectation = haar.expected_digits(m, D)
                undecided, partial, decided = 1, Q(0), Q(0)
                for depth in range(50):
                    if depth:
                        undecided *= m
                    leaves = undecided//D
                    decided += Q(leaves*D, m**depth)
                    undecided -= leaves*D
                    tail = Q(undecided, m**depth)
                    self.assertEqual(tail, 1-decided)
                    self.assertEqual(undecided, m**depth % D)
                    partial += tail
                self.assertLessEqual(partial, expectation)
                self.assertLessEqual(expectation-partial, Q(D, (m-1)*m**49))
                self.assertLessEqual(float(expectation), log(D, m)+m/(m-1)+1e-12)
        self.assertEqual(haar.expected_digits(3, 2), Q(3, 2))
        self.assertEqual(haar.expected_digits(7, 81, cap=1), None)

    def test_depth_and_projection_gap(self):
        for m in range(2, 32):
            for d in range(1, haar.phi(m)+1):
                if haar.phi(m) % d == 0:
                    for n in range(1, 6):
                        first = next((k for k in range(40) if m**k % d**n == 0), None)
                        self.assertEqual(first, haar.sample(m, d, n, 0)["least_exact_depth"])
        projections = [projection(part) for part in blocks(4)]
        errors = [max(variation(x, y) for x, y in zip(u, v))
                  for u, v in combinations(projections, 2)]
        self.assertEqual(min(errors), Q(1, 2))

    def test_scaled_isometry(self):
        # Enumerate the data digit and all seed digits supplying the q-part,
        # with other unit choices held fixed.
        for p, d, q in [(3, 2, 2), (5, 4, 2), (7, 6, 2), (7, 6, 3),
                        (7, 3, 2), (13, 6, 3), (3, 1, 2)]:
            order = q**haar.factor(d).get(q, 0)
            group = [x for x in range(1, p) if pow(x, order, p) == 1]
            labels = list(product(range(p), range(order)))
            def move(t):
                x, z = t
                return (x*group[z] % p, z)
            self.assertEqual(set(map(move, labels)), set(labels))
            for n in (0, 1, 3, 8, 20):
                def distance(x, y):
                    return max((x[0] != y[0])/(1+log(p)),
                               (x[1] != y[1])/(1+(n+1)*log(q)))
                ratio = max(distance(move(x), move(y))/distance(x, y)
                            for x, y in combinations(labels, 2))
                self.assertAlmostEqual(haar.slope(p, d, q, n)["lipschitz"], ratio)
                if n == 0:
                    self.assertEqual(ratio, 1)

    def test_invalid_inputs(self):
        for fn, args in [(haar.sample, (1, 1, 1, 1)), (haar.sample, (5, 3, 2, 0)),
                         (haar.sample, (3, 2, 0, 3)), (haar.ring, (6, [2])),
                         (haar.slope, (5, 2, 4, 2)), (haar.slope, (7, 5, 3, 0))]:
            with self.assertRaises(ValueError):
                fn(*args)


if __name__ == "__main__":
    main(verbosity=2)
