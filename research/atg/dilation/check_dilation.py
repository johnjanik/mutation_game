"""Finite tests for note 28. Run with python3 check_dilation.py."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import log
from unittest import TestCase, main

import dilation as d


def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for x in range(n+1):
            for tail in compositions(n-x, k-1):
                yield (x,)+tail


def distance(a, x, y):
    # x,y represent full (least binary, first ternary, second binary) tuples.
    return max([0.] + [1/(1+log(t*(a & -a) if t != 3 else t*3**v3(a)))
                       for t, u, v in zip([2, 3, 4], x, y) if u != v])


def v3(a):
    return 1+v3(a//3) if a % 3 == 0 else 0


def actions12():
    # All automorphisms of the successive partitions at 2, 3 and 4.
    for bit in [0, 1]:
        for ternary in product(permutations(range(3)), repeat=2):
            for flips in product(range(2), repeat=6):
                yield {(u, v, w): (u ^ bit, ternary[u][v], w ^ flips[3*u+v])
                       for u, v, w in product(range(2), range(3), range(2))}


def table_has_minor(func, row, other, output_count):
    table = [[int(func(u, v) == t) for v in range(other) for t in range(output_count)]
             for u in range(row)]
    for line, other_line in combinations(table, 2):
        pairs = set(zip(line, other_line))
        if {(1, 0), (0, 1)} <= pairs:
            return True
    return False


def brute_signs(k, primes, caps):
    # Compare every order of assigning the earliest available digits.
    best = None
    for ps in permutations(primes):
        if any(2**(1+i//k) >= p for i, p in enumerate(ps)):
            continue
        factors = []
        for a, bound in caps:
            v = a & -a
            values = [1.]
            for i, p in enumerate(ps):
                w, x = p, a
                while x % p == 0:
                    w *= p
                    x //= p
                values.append((1+log(v*2**(1+i//k)))/(1+log(w)))
            factors.append(max(values)/bound)
        score = max(factors)
        best = score if best is None else min(best, score)
    return best


class DilationChecks(TestCase):
    def test_all_isometries_at_twelve(self):
        # The only possible cross-prime effects are 2 -> 3 and 3 -> 4.
        words = list(product(range(2), range(3), range(2)))
        pairs = list(combinations(words, 2))
        scales = (1, 2, 3, 4, 6, 9, 10, 12, 18, 27)
        distances = {a: {(x, y): distance(a, x, y)
                         for x in words for y in words} for a in scales}
        seen = separate = 0
        for P in actions12():
            seen += 1
            self.assertEqual(set(P.values()), set(words))
            two = table_has_minor(lambda u, v: P[u, v, 0][1], 2, 3, 3)
            three = table_has_minor(lambda u, v: P[v//2, u, v % 2][2], 3, 4, 2)
            separate += int(not two and not three)
            for a in scales:
                dist = distances[a]
                actual = max(dist[P[x], P[y]] / dist[x, y] for x, y in pairs)
                predicted = max(1., d.cost(a, 3, 1) if two else 0.,
                                d.distance_denominator(a, 3, 1) /
                                d.distance_denominator(a, 2, 2) if three else 0.)
                self.assertAlmostEqual(actual, predicted)
        self.assertEqual(seen, 4608)
        self.assertEqual(separate, 48)

    def test_all_binary_controllers_at_six(self):
        # Include all non-linear choices of sign, with 3 labels per parity.
        for n in (0, 1, 5, 12, 37):
            minimum = float("inf")
            for c in combinations(range(6), 3):
                def action(x):
                    z, y = x
                    return z, (-y if z in c else y) % 3

                def metric(x, y):
                    return max((x[0] % 2 != y[0] % 2)/(1+log(2**(n+1))),
                               (x[0] % 3 != y[0] % 3 or x[1] != y[1])/(1+log(3)))
                words = list(product(range(6), range(3)))
                lip = max(metric(action(x), action(y))/metric(x, y)
                          for x, y in combinations(words, 2))
                minimum = min(minimum, lip)
            self.assertAlmostEqual(minimum, d.sign(n)["minimum_constant"])

    def test_error_by_exact_enumeration(self):
        for r, k in [(1, 0), (2, 0), (1, 1), (2, 1), (3, 1), (2, 2)]:
            result = d.error(r, k)
            for m, name in [(3, "below_threshold"), (6, "at_or_above_threshold")]:
                M, D = m**k, 2**r
                optimal = min(sum(abs(x*D-M) for x in counts)
                              for counts in compositions(M, D))
                self.assertEqual(Q(optimal, 2*M*D), result[name]["minimum_error"])
        self.assertEqual(d.error(1, 1)["below_threshold"]["minimum_error"], Q(1, 6))

    def test_assignment_search(self):
        for size in range(1, 6):
            for primes in combinations([3, 5, 7, 11, 13], size):
                for k in (1, 2, 3):
                    for a in (1, 2, 4, 6, 10, 12, 40, 42, 80):
                        data = d.signs(k, a, primes)
                        best = brute_signs(k, primes, [(a, 1.)])
                        self.assertEqual(data["feasible"], best is not None)
                        if best is None:
                            continue
                        self.assertAlmostEqual(best, data["minimum_constant"])
                        digits = data["prime_to_seed_and_digit"]
                        self.assertEqual(len(set(digits.values())), len(primes))
                        self.assertAlmostEqual(d.assignment_constant(a, digits), best)
                        self.assertEqual(d.assignment_constant(1, digits), 1.)
                    for caps in [[(2, 1.05), (10, 1.)], [(6, 1.25), (12, 1.35)]]:
                        best = brute_signs(k, primes, caps)
                        self.assertEqual(d.schedule(k, primes, caps) is not None,
                                         best is not None and best <= 1.)

    def test_group_orders_and_prime_powers(self):
        for ps in [(3,), (5, 7), (3, 5, 11), (3, 5, 7, 11), (5, 7, 11, 13)]:
            for k in (1, 2, 3):
                for b in range(5):
                    visible = [p for p in ps if p < 2**(b+1)]
                    image = {tuple(x[ps.index(p)] % p for p in visible)
                             for x in product((1, -1), repeat=len(ps))}
                    self.assertEqual(len(image), 2**len(visible))
                if not d.signs(k, 1, ps)["feasible"]:
                    self.assertTrue(any(sum(p < 2**(b+1) for p in ps) > k*b
                                        for b in range(5)))
                    continue
                for n in range(9):
                    terms = [(1+log(2**(n+b+1)))/(1+log(ps[k*b]))
                             for b in range(len(ps)) if k*b < len(ps)]
                    self.assertAlmostEqual(d.signs(k, 2**n, ps)["minimum_constant"],
                                           max([1.] + terms))

    def test_two_seed_conflict(self):
        ps = [5, 7]
        caps = [(a, d.signs(1, a, ps)["minimum_constant"]) for a in (2, 10)]
        self.assertIsNone(d.schedule(1, ps, caps))
        sol = d.schedule(2, ps, caps)
        self.assertEqual(set(sol.values()), {(1, 1), (2, 1)})
        for a, K in caps:
            self.assertLessEqual(d.assignment_constant(a, sol), K)

    def test_finite_rank_estimate(self):
        self.assertEqual(d.rank(10, 2, 1)["minimum_copies_bound"], 149)
        for r, A, c in product(range(1, 20), range(6), range(1, 8)):
            t = d.rank(r, A, c)["minimum_copies_bound"]
            def budget(x):
                return Q(x, 2**r)*(r*(A+c)+1) + Q(1+r, 2)-c*r
            self.assertGreaterEqual(budget(t), 0)
            self.assertLess(budget(t-1), 0)
            self.assertLessEqual(t, 2**r)

    def test_invalid(self):
        for fn, args in [(d.sign, (-1,)), (d.rank, (2, 3, 0)), (d.error, (0, 4)),
                         (d.signs, (2, 3, [3, 3])), (d.signs, (1, 7, [2])),
                         (d.signs, (1, 1, [9])), (d.schedule, (1, [3], [(2, .5)]))]:
            with self.assertRaises(ValueError):
                fn(*args)


if __name__ == "__main__":
    main(verbosity=2)
