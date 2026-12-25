"""Independent finite checks for ATG note 16. Run with python3 check_thermal.py."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, fsum, isclose, log, prod, sqrt
import unittest

from thermal import (conductor, coordinate, critical, cylinder_trace, exchanges,
                     mark_count, occupations, statistics, truncated, weights)


def powerset(seq):
    seq = tuple(seq)
    for j in range(len(seq) + 1):
        yield from map(frozenset, combinations(seq, j))


def boson_fermion_column(n, bits, primes):
    """Direct ladder action without using the closed formula for the block."""
    col = {}
    for q in primes:
        b, x = 0, n
        while x % q == 0:
            b += 1
            x //= q
        count = b + int(q in bits)
        if count:
            next_n = n * q if q in bits else n // q
            sign = (-1) ** len([p for p in bits if p < q])
            col[next_n, bits ^ {q}] = sign * sqrt(log(q)) * sqrt(count)
    return col


def gaussian_orbits(m):
    """Residues a+bi mod m up to the four Gaussian units."""
    def representative(a, b):
        return min((x % m, y % m) for x, y in [(a, b), (-b, a), (-a, -b), (b, -a)])
    return {representative(a, b) for a, b in product(range(m), repeat=2)}


class Thermal(unittest.TestCase):
    def near(self, a, b):
        self.assertTrue(isclose(a, b, rel_tol=1e-11, abs_tol=1e-11), (a, b))

    def test_shells(self):
        for a in [*range(1, 513), 2310, 2**5 * 3**4 * 5 * 7, 30030]:
            primes = occupations(a)
            self.assertEqual(prod(q**k for q, k in primes.items()), a)
            self.near(sum(weights(a).values()), log(a))
            for bits in powerset(primes):
                n = a // prod(bits)
                direct = boson_fermion_column(n, bits, [*primes, 101])
                column = {(j, s): x for j, s, x in exchanges(a, bits)}
                self.assertEqual(column.keys(), direct.keys())
                square = defaultdict(float)
                for (j, s), amp in column.items():
                    self.near(amp, direct[j, s])
                    self.assertEqual(j * prod(s), a)
                    back = boson_fermion_column(j, s, primes)
                    self.near(back[n, bits], amp)
                    for dest, y in back.items():
                        square[dest] += amp * y
                self.near(square.pop((n, bits), 0), log(a))
                for value in square.values():
                    self.near(value, 0)

    def test_mangoldt(self):
        # Divisor inversion, computed without a prime-power test.
        kernel = {}
        for a in range(1, 601):
            divisors = [d for d in range(1, a + 1) if a % d == 0]
            kernel[a] = log(a) - sum(kernel[d] for d in divisors[:-1])
            raw = weights(a)
            self.near(kernel[a], log(next(iter(raw))) if len(raw) == 1 else 0)
            for p, w in raw.items():
                self.near(fsum(kernel[d] for d in divisors if d % p == 0), w)

    def test_graded_tensor(self):
        # The exterior basis of A followed by B can interleave in prime order.
        def shuffle(s, t):
            return (-1) ** sum(p > q for p in s for q in t)

        for a, b in [(10, 21), (15, 28), (7, 4), (12, 25)]:
            for s, t in product(powerset(weights(a)), powerset(weights(b))):
                direct = {u: x * shuffle(s, t) for _, u, x in exchanges(a*b, s | t)}
                tensor = {u | t: x * shuffle(u, t) for _, u, x in exchanges(a, s)}
                tensor.update({s | v: (-1)**len(s) * y * shuffle(s, v)
                               for _, v, y in exchanges(b, t)})
                self.assertEqual(direct, tensor)

    def test_marked_representation(self):
        # Range of mu_m, local units, shift and commutator estimates.
        for mark, a in product((2, 3, 5, 7), range(1, 51)):
            big = conductor(mark) * a
            raw = weights(big)
            for bits in powerset(raw):
                n = a // prod(bits - {mark})
                for q in (2, 3, 5, 7, 11):
                    y = coordinate(mark, a, bits, q)
                    self.assertEqual(y % n, 0)
                    self.assertNotEqual((y // n) % q, 0)
                for m in (2, 3, 4, 6, 15, 25):
                    visible = 0.0
                    in_range = True
                    for q, e in occupations(m).items():
                        y = coordinate(mark, a, bits, q)
                        in_range &= (y % q**e == 0)
                        self.assertEqual(coordinate(mark, a*m, bits, q), m*y)
                        if q in raw and (coordinate(mark, a, bits ^ {q}, q) - y) % q**e:
                            visible += raw[q]
                    self.assertEqual(in_range, n % m == 0)
                    self.assertLessEqual(visible, log(m) + 1e-12)
                    delta = sum((sqrt(w) - sqrt(raw.get(q, 0)))**2
                                for q, w in weights(big*m).items())
                    self.assertLessEqual(delta, log(m) + 1e-12)

    def test_marked_trace_and_pairing(self):
        # Direct parity counts over all active subsets, including blocks
        # outside the divisor formula, using Chinese remaindering.
        for m in (1, 2, 3, 4, 8, 9, 12, 15, 25, 30, 45, 105):
            mods = {q: q**e for q, e in occupations(m).items()}
            crt = {q: m//d * pow(m//d, -1, d) for q, d in mods.items()}
            counts = defaultdict(Counter)
            for mark in set(mods) | {11}:
                for a in range(1, m + 5):
                    big = conductor(mark) * a
                    for bits in powerset(weights(big)):
                        r = sum(c * coordinate(mark, a, bits, q) for q, c in crt.items()) % m
                        counts[r][big] += (-1)**len(bits)
            for r in range(m):
                expected = {a: c for a, c in counts[r].items() if c}
                self.assertEqual(cylinder_trace(m, r), expected)
        self.assertEqual(cylinder_trace(3, 1), {3: 1})
        self.assertEqual(cylinder_trace(3, -1), {3: -1})
        self.assertEqual(cylinder_trace(15, 1), {3: 1, 5: 1, 15: 1})
        self.assertEqual(cylinder_trace(105, 1), {3: 1, 5: 1, 7: 1})
        for m, expected in [(2, 0), (3, 4), (4, 4), (15, 6), (105, 6)]:
            h, reflected = (sum(cylinder_trace(m, r).values()) for r in (1, -1))
            self.assertEqual(2 * (h - reflected), expected)

    def test_marked_partition(self):
        ps = [2, 3, 5, 7]
        beta = 1.8
        # Bound the exponents of a at four, retaining all allowed bits.
        tail = {p: sum(p**(-beta * j) for j in range(1, 5)) for p in ps}
        for mark in ps:
            direct = 0.0
            for ks in product(range(5), repeat=len(ps)):
                a = prod(p**m for p, m in zip(ps, ks))
                big = conductor(mark) * a
                direct += 2**len(weights(big)) * big**(-beta)
            predicted = 2 * conductor(mark)**(-beta) * (1 + tail[mark])
            predicted *= prod(1 + 2*tail[p] for p in ps if p != mark)
            self.near(direct, predicted)

    def test_grouped_multiplicities(self):
        bound = 200
        beta = 1.27
        pairs = Counter()
        for p in range(2, bound + 1):
            if occupations(p) == {p: 1}:
                for a in range(1, bound // conductor(p) + 1):
                    pairs[conductor(p) * a] += 1
        for a in range(1, bound + 1):
            self.assertEqual(mark_count(a), pairs[a])
        weights_by_a = {a: count * 2**len(occupations(a)) * a**(-beta)
                        for a, count in pairs.items()}
        mix = truncated(beta, bound, marked=True)
        self.near(mix.entropy,
                  fsum(statistics(a).entropy * x for a, x in weights_by_a.items())
                  / fsum(weights_by_a.values()))
        self.near(truncated(10000, 3, marked=True).repeat, 1)
        with self.assertRaises(ValueError):
            truncated(beta, 2, marked=True)

    def test_distinct_prime_moments(self):
        ps = [2, 3, 5]
        beta, s, t = 1.45, 0.6, 1.2
        for theta in (1, 2):
            local = {p: [1] + [theta * p**(-beta * k) for k in range(1, 5)] for p in ps}
            def moment(p, order):
                return fsum((k * log(p))**order * w for k, w in enumerate(local[p])) / fsum(local[p])
            direct = 0
            for ks in product(range(5), repeat=len(ps)):
                raw = weights(prod(p**k for p, k in zip(ps, ks)))
                value = sum(raw[p]**s * raw[q]**t for p in raw for q in raw if p != q)
                direct += value * prod(local[p][k] for p, k in zip(ps, ks))
            factorized = (sum(moment(p, s) for p in ps) * sum(moment(p, t) for p in ps)
                          - sum(moment(p, s) * moment(p, t) for p in ps))
            self.near(direct, factorized * prod(fsum(row) for row in local.values()))

    def test_trace_and_moments(self):
        # Exact finite Euler factors with bounded exponents.
        ps = [2, 3, 5, 7]
        beta = 1.38
        exponents = range(5)
        for z in (-1, 0, 0.5, 1):
            factors = [1 + (1 + z) * sum(p**(-beta * m) for m in range(1, 5)) for p in ps]
            mass = 0
            for ks in product(exponents, repeat=len(ps)):
                a = prod(p**m for p, m in zip(ps, ks))
                counts = Counter(map(len, powerset(weights(a))))
                r = len(weights(a))
                self.assertEqual(counts, {j: comb(r, j) for j in range(r + 1)})
                mass += sum(c * z**j for j, c in counts.items()) * a**(-beta)
            self.near(mass, prod(factors))
            if z == -1:
                self.near(mass, 1)
                continue
            for s in (0.6, 1, 2):
                left = sum((1+z)**len(weights(a)) * a**(-beta) *
                           sum(w**s for w in weights(a).values())
                           for a in (prod(p**m for p, m in zip(ps, ks))
                                     for ks in product(exponents, repeat=len(ps))))
                right = sum((1+z) * sum((m*log(p))**s * p**(-beta*m)
                                        for m in range(1, 5)) / factor
                            for p, factor in zip(ps, factors))
                self.near(left, right * mass)

    def test_critical_and_cutoff(self):
        self.near(statistics(12).entropy, 0.9903099888125544)
        self.near(statistics(8).repeat, 1)
        for full, theta in ((False, 1), (True, 2)):
            entropy, repeat, rate = critical(full)
            self.near(entropy * log(2), 1.5 if full else 1)
            self.near(repeat, 1 / (1 + theta))
            self.near(rate / 2**41, theta * log(2))
            # Only A=6 has two primes in the interval [2, 6].
            mix = truncated(2, 6, full)
            two = theta / 36 / (sum(a**-2 for a in range(2, 6)) + theta / 36)
            self.near(mix.support, two)
            self.near(mix.entropy, statistics(6).entropy * two)
            self.near(mix.repeat, 1 - two * (1 - statistics(6).repeat))
            self.near(mix.even, two)

    def test_gaussian_and_lift(self):
        self.assertEqual([len(gaussian_orbits(m)) for m in (1, 3, 9)], [1, 3, 21])
        self.assertEqual(sum(a % 3 == b % 3 == 0 for a, b in gaussian_orbits(9)), 3)
        # Rational A=30 extended to Q(i). 2 ramifies, 3 is inert, 5 splits.
        ef = {2: [(2, 1)], 3: [(1, 2)], 5: [(1, 1), (1, 1)]}
        for q, above in ef.items():
            self.near(sum(e * f / 2 for e, f in above), 1)
            for e, f in above:
                self.near(sqrt(e * f / 2) * sqrt(log(q) / log(30)),
                          sqrt(e * log(q**f) / log(30**2)))

    def test_covariance_obstruction(self):
        def k(a):
            if a == 1:
                return 0
            level = 1
            while a > 2**(4**level):
                level += 1
            return level

        for a in range(1, 500):
            self.assertEqual(k(a), 0 if a == 1 else (1 if a <= 16 else 2))
        self.assertEqual(k(4)-k(2), 0)
        self.assertEqual(k(32)-k(16), 1)
        for j in range(1, 21):
            x, y = 2**j % 3, 2**(j-1) % 3
            self.assertEqual({x, y}, {1, 2})
            self.near((sqrt(j+1) - sqrt(j)) * (sqrt(j+1) + sqrt(j)), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
