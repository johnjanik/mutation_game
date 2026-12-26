"""Finite checks for ATG note 24. Run with python3 check_sufficiency.py."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import gcd, isclose, log, prod

from sufficiency import analyze, generated, hull, image, powers, shells, sign_group


def close(a, b):
    assert isclose(a, b, abs_tol=1e-12, rel_tol=1e-12), (a, b)


def subgroups(m, units):
    """Exhaust all subgroups by extending with cyclic orbits, one at a time."""
    trivial = frozenset([1])
    frontier = [trivial]
    seen = {trivial}
    while frontier:
        h = frontier.pop()
        yield h
        remaining = set(units - h)
        while remaining:
            x = remaining.pop()
            extension = frozenset(a * b % m for a in h for b in generated(m, [x]))
            remaining.difference_update(x * a % m for a in h)
            if extension not in seen:
                frontier.append(extension)
                seen.add(extension)


def uniform_entropy_loss(h, larger):
    """KL and half the l1 difference of nested uniform probabilities."""
    p, q = Q(1, len(h)), Q(1, len(larger))
    return sum(float(p) * log(p / q) for _ in h), sum(
        abs((p if x in h else 0) - q) for x in larger) / 2


def partitions(items):
    if not items:
        yield ()
        return
    x = items[0]
    for tail in partitions(items[1:]):
        yield (x, *tail)
        for i, n in enumerate(tail):
            yield (*tail[:i], n * x, *tail[i+1:])


def block_tests(m, units, h, local):
    """One shell of (20)-(22) for every set of places and every partition."""
    blocks = [prod(c) for k in range(len(local) + 1) for c in combinations(local, k)]
    groups = {n: hull(m, h, [n]) if n > 1 else units for n in blocks}
    cost = {n: log(len(units) / len(g)) for n, g in groups.items()}
    for n, k in combinations(blocks, 2):
        a, b = groups[n], groups[k]
        # Product order plus containment verifies the two successive averages.
        target = groups[gcd(n, k)]
        assert a <= target and b <= target
        assert len(a) * len(b) == len(a & b) * len(target)
        joined_price = log(len(units) / len(a & b))
        assert cost[n * k // gcd(n, k)] + 1e-12 >= joined_price
        assert joined_price + cost[gcd(n, k)] + 1e-12 >= cost[n] + cost[k]
    for partition in partitions(local):
        joint_group = units.intersection(*(groups[n] for n in partition))
        assert len(joint_group) == prod(len(image(h, n)) for n in partition)
        gap = cost[m] - sum(cost[n] for n in partition)
        close(gap, log(len(joint_group) / len(h)))
        assert (abs(gap) < 1e-12) == (joint_group == h)


def verify(m):
    units = frozenset(x for x in range(m) if gcd(x, m) == 1)
    groups = set(subgroups(m, units))
    pp = powers(m)
    locals_ = [n for _, n in pp]
    pairwise = locals_ + [x * y for x, y in combinations(locals_, 2)]
    divisors = [n for n in range(2, m + 1) if m % n == 0]
    profiles = {h: tuple(image(h, n) for n in locals_) for h in groups}
    counts = Counter(profiles.values())
    comparisons = 0
    for h in groups:
        block_tests(m, units, h, locals_)
        r = analyze(m, h)
        assert h == generated(m, sorted(h))
        assert r["unique"] == (counts[profiles[h]] == 1)
        p = hull(m, h, locals_)
        assert p in groups and len(p) == r["product_order"]
        assert (p == h) == (r["index"] == 1)
        assert r["dyadic"] == (len(h) == 2 ** (len(h).bit_length() - 1))
        close(r["joint_price"] - r["local_price"], r["nats"])
        close(analyze(m, p)["joint_price"], r["local_price"])
        close(uniform_entropy_loss(h, units)[0], r["joint_price"])
        kl, half = uniform_entropy_loss(h, p)
        close(kl, r["nats"])
        assert half == r["half_norm"]
        # All coset states become the same uniform law after averaging.
        cosets = {frozenset(x * y % m for y in h) for x in p}
        d = len(cosets)
        assert d == r["index"] and sum(map(len, cosets)) == len(p)
        for c in cosets:
            assert {x * y % m for y in p for x in c} == p
            assert Q(len(c), len(p)) == 1 - half
        # A nonuniform guess must give at least one class mass <= 1/d.
        mass = sum(p)
        assert min(Q(sum(c), mass) for c in cosets) <= Q(1, d)
        # Pythagorean identity for a nonuniform input on the coset space.
        weights = {c: Q(sum(c), mass) for c in cosets}
        price = sum(float(w) * log(w * len(units) / len(c)) for c, w in weights.items())
        lost = sum(float(w) * log(w * d) for w in weights.values())
        close(price, lost + log(len(units) / len(p)))
        assert lost <= r["nats"] + 1e-12
        for prime, n in pp:
            field = image(h, prime)
            loss = log(prime) - log(prime / len(field))
            assert (loss < log(2) - 1e-12) == (field == {1})
            if r["field_sufficient"]:
                assert (n // prime) % len(image(h, n)) == 0 and p == h
                if r["dyadic"] and prime > 2:
                    assert image(h, n) == {1}
        for n in divisors:
            rn = analyze(n, image(h, n))
            assert d % rn["index"] == 0
        # Test the universal property using direct translation stabilizers.
        for tests in ([], [q for q, _ in pp], locals_, pairwise, [m]):
            j = hull(m, h, tests)
            assert j in groups and hull(m, j, tests) == j and h <= j, (m, h, tests, j)
            assert all(image(h, n) == image(j, n) for n in tests)
            for k in groups:
                sufficient = all(
                    image(h, n) == frozenset(a * b % n for a in image(h, n)
                                              for b in image(k, n))
                    for n in tests)
                assert sufficient == (k <= j)
                comparisons += 1
    return len(groups), comparisons


def calibrated_fields():
    for a in range(3, 10):
        m = 2 ** a
        units = range(1, m, 2)
        left, right = (frozenset(x for x in units if x % 8 in (1, y))
                       for y in (3, 7))
        assert left != right and analyze(m, left) == analyze(m, right)
        for h in (left, right):
            price = log(len(units) / len(h))
            for r in units:
                mixed = Counter(h)
                mixed.update(x * r % m for x in h)
                probabilities = [size / (2 * len(h)) for size in mixed.values()]
                kl = sum(x * log(x * len(units)) for x in probabilities)
                close(price - kl, 0 if r in h else log(2))


def examples():
    calibrated_fields()
    m, h, _ = sign_group("shared", (3, 5))
    assert m == 15 and h == {1, 14} and hull(m, h, [3, 5]) == {1, 4, 11, 14}
    for q in [3, 5, 7, 11, 13, 17]:
        m, h, _ = sign_group("shared", (4, q))
        assert image(h, 2) == {1} and image(h, q) == {1, q - 1}
        assert analyze(m, h)["bits"] == 1 and analyze(m // 2, image(h, m // 2))["bits"] == 0
    for n in range(3, 7):
        places = (3, 5, 7, 11, 13, 17)[:n]
        m, h, _ = sign_group("parity", places)
        _, p, _ = sign_group("independent", places)
        _, common, _ = sign_group("shared", places)
        assert analyze(m, h)["bits"] == 1 and analyze(m, common)["bits"] == n - 1
        for k in range(1, n):
            for subset in combinations(places, k):
                assert image(h, prod(subset)) == image(p, prod(subset))
        if n <= 4:
            pairs = [x * y for x, y in combinations(places, 2)]
            assert hull(m, common, pairs) == common and hull(m, h, pairs) == p
    assert analyze(91, generated(91, [16]))["index"] == 3
    # Two outcomes have the same fields as the subgroup they generate.
    coin = [1, 31]
    square = Counter(x * y % 225 for x in coin for y in coin)
    assert len(square) == 3 and all(image(coin, n) == {1} for n in (3, 5))
    assert len(image(coin, 9)) * len(image(coin, 25)) == 2 * len(coin)
    r = analyze(225, generated(225, coin))
    assert r["field_sufficient"] and r["order"] == 15 and r["unique"] and not r["dyadic"]
    close(shells(15, 80)["partial"], 1.281666238589582e-7)
    for first in (12, 15, 21, 33, 39, 51, 105):
        target = shells(first, 350)["partial"]
        for cap in [2, first - 1, first, first + 4]:
            r = shells(first, cap)
            assert r["lower"] <= target * (1 + 1e-14)
            assert r["upper"] >= target * (1 - 1e-14)
    for f, args in [(generated, (12, [6])), (sign_group, ("shared", [3, 9])),
                    (sign_group, ("parity", [2, 3])), (shells, (1, 30))]:
        try:
            f(*args)
        except ValueError:
            continue
        raise AssertionError((f.__name__, args))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that assertions are enabled")
    examples()
    moduli = list(range(2, 41)) + [45, 60, 63, 72, 84, 91, 105, 120, 225]
    groups, tests = zip(*(verify(m) for m in moduli))
    print(f"Passed {sum(groups)} subgroups at {len(moduli)} moduli, "
          f"{sum(tests)} sufficiency comparisons and all worked examples.")
