"""Finite checks for the comparison metric. Run with Python 3.10 or newer.

The first part uses only the standard library. NumPy enables the finite
commutator tests on a residue ring and an independent Fourier transform.
These checks illustrate the proofs in the note and cannot replace them.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import exp, inf, isclose, lcm, log, log1p, pi, sin, sqrt
from random import Random


def valuation(x, p):
    if not x:
        return inf
    a, b = abs(x.numerator), x.denominator
    k = 0
    while a % p == 0:
        a //= p
        k += 1
    while b % p == 0:
        b //= p
        k -= 1
    return k


def height(x):
    return log(max(abs(x.numerator), x.denominator))


def real_precision(x):
    return max(0., -log(abs(x))) if x else inf


def finite_precision(x, p):
    return max(0, 1 + valuation(x, p))*log(p)


def grid_precision(a, b):
    # b is the common finite rational in a split rational difference.
    # An integral nonzero b has first exit at the smallest n not dividing b.
    if b.denominator != 1:
        return 0.
    if not b:
        return real_precision(a)
    n = 2
    while b.numerator % n == 0:
        n += 1
    return min(real_precision(a), log(n))


def gap(x, y):
    return grid_precision(x[0]-y[0], x[1]-y[1])


def dist(x, y):
    return 1/(1+gap(x, y))


def scale(q, x):
    return (q*x[0], q*x[1])


def check_points():
    d5 = 1/(1+finite_precision(F(26)-F(1), 5))
    assert valuation(F(1), 5) == valuation(F(26), 5) == 0
    assert isclose(d5, 1/(1+3*log(5)))
    print(f"One-coordinate unit test at 5: {d5:.10f}")
    # The two rationals parameterize a real coordinate and a finite adele.
    S = list(product(map(F, [0, 1, -1, '1/7', '1/11', '7/5']),
                     map(F, [0, 1, 2, 6, 12, 60, '5/2'])))
    qs = list(map(F, [-1, 2, '1/5', '-3/7', '13/60', 30]))
    for x, y in combinations(S, 2):
        dxy = dist(x, y)
        assert 0 < dxy <= 1 and dist(y, x) == dxy and dist(x, x) == 0
        a, b = x[0]-y[0], x[1]-y[1]
        explicit = min([real_precision(a)]+[finite_precision(b,p) for p in (2,3,5,7,11)])
        assert isclose(explicit, gap(x, y))
        for q in qs:
            sx, sy = scale(q,x), scale(q,y)
            db = gap(sx,sy)-gap(x,y)
            dh = sum(height(q*t)-height(t) for t in x+y)
            assert abs(db) <= height(q)+1e-10
            assert sqrt(db*db+dh*dh) <= sqrt(17)*height(q)+1e-10
    distances = [[dist(x, y) for x in S] for y in S]
    for row in distances:
        for i, other in enumerate(distances):
            assert all(abs(a-b)<=row[i]+1e-10 for a,b in zip(row,other))
    print(f"{len(S)} points, all triangle inequalities and {len(qs)} rational dilations passed.")


def check_frequencies():
    # Real sinc integral after the exact finite-place cutoff.
    # Midpoint quadrature on [a,a+30] with the integral on [0,a] in closed form.
    bound = 1/(2*pi) + pi*pi/3
    errors = []
    samples = {}
    for a, w in product([0., log(2), log(11), 5.], [0., .04, .8, 2., 17., 90.]):
        dt = 0.001
        psi = log1p(a)
        for k in range(30000):
            y = a+(k+.5)*dt
            v = 2*pi*w*exp(-y)
            if v:
                psi += (1-sin(v)/v)*dt/(1+y)
        estimate = log1p(max(a, log(w) if w else 0.))
        errors.append(abs(psi-estimate))
        samples[a,w]=psi
    assert max(errors) < bound
    for ((a,w),u),((b,z),v) in combinations(samples.items(),2):
        if w and z:
            assert abs(u-v) <= abs(a-b)+2*abs(log(w/z))+1e-6
    for p in (2,3,5,7,11):
        for depth in range(6):
            for t in (.09, .71, 1.2, 4.4, 9.3, 14.7):
                assert (depth <= int(t/log(p))) == (t>depth*log(p))
    print(f"Fourier checks: maximum sampled error {max(errors):.6f}, bound {bound:.6f}.")


def correction(x, p, lam):
    # Keep the seven labels at a zero component.
    w = 3*sqrt(2)
    if x == 0:
        return w*log(7/2)
    s = w if p else w+lam/2
    z = -valuation(x,p)*log(p) if p else log(abs(x))
    def Z(t):
        return 2+3*t+2*t*t
    lognorm = max(0.,2*z) if p else log(Z(exp(2*z)))/2
    return w*log(7)+lam*lognorm-s*log(Z(exp(z*lam/s)))


def check_cocycle():
    # Include all primes in the test dilations, and the real place (key 0).
    rng = Random(2026)
    places = [0,2,3,5,7,11]
    qs = list(map(F, [1, -1, 2, '7/3', '-3/10', '11/25', 35]))
    count = 0
    for lam in (0.125, 1., 3*sqrt(2), 8.):
        def c(q, a):
            return sum(correction(q*x,p,lam)-correction(x,p,lam) for p,x in zip(places,a))
        for q, r in product(qs, repeat=2):
            a = [rng.choice(qs+[F(0)]*2) for _ in places]
            # A_r(x) for x=r*a, and the translated A_{qr}(q*x).
            first = height(r)+c(r,a)/(4*lam)
            second = height(q*r)+c(q*r,a)/(4*lam)
            jump = height(q*r)-height(r)+c(q,[r*x for x in a])/(4*lam)
            assert -1e-10 <= first <= 2*height(r)+1e-10
            assert abs(second-first-jump)<1e-10
            assert abs(jump) <= 2*height(q)+1e-10
            count += 1
    print(f"{count} signed G2 correction tests passed.")


def check_residues():
    for n in range(2,241):
        m = lcm(*range(1,n+1))
        assert m*(n+1)>=2**n
    try:
        import numpy as np
    except ImportError:
        print("NumPy unavailable. Skipping only the finite matrix tests.")
        return
    # Finite toy model of the Haar block at one place.
    # Ball averages are projections to functions constant on cosets of p^k.
    p, depth = 2, 3
    m = p**depth
    points = np.arange(m)
    kappa = np.array([[finite_precision(F(int(i-j)),p) for j in points] for i in points])
    d = 1/(1+kappa)
    b = np.divide(1.,d,out=np.zeros_like(d),where=d>0)
    T = np.zeros((m,m))
    for k in range(depth):
        ball = (points[:,None]-points[None,:]) % (p**k) == 0
        average = ball.astype(float)*(p**k/m)
        factor = log((1+(k+1)*log(p))/(1+k*log(p)))
        T += factor*(np.eye(m)-average)
    # The Fourier multiplier at residue frequency j has cutoff at (depth-v_p(j)) log p.
    fft = np.fft.fft(np.eye(m))/sqrt(m)
    expected = np.diag([log1p(max(0,depth-valuation(F(int(j)),p))*log(p)) for j in points])
    assert np.allclose(fft@T@fft.conj().T,expected)
    K = np.kron(T,np.eye(m))+np.kron(np.eye(m),T)
    B = np.kron(np.ones((2,2)),np.diag(b.flatten()))
    for f in (d[:,0],np.cos(2*pi*points/m)):
        v = np.concatenate([np.repeat(f,m),np.tile(f,m)])
        lip = np.max(abs(f[:,None]-f[None,:])*b)
        ratios=[]
        for n in (1,2,8,64):
            D = np.kron(np.eye(2),K)/n+(1-1/n)*B
            comm = D*(v[None,:]-v[:,None])
            ratio = np.max(abs(np.linalg.eigvalsh(1j*comm)))/lip
            assert (1-1/n)-1e-10 <= ratio <= 1+1e-10
            ratios.append(round(float(ratio),6))
        print("Finite Haar commutator / Lipschitz norm for n=1,2,8,64:",ratios)


if __name__ == "__main__":
    check_points()
    check_frequencies()
    check_cocycle()
    check_residues()
    print("Checks complete.")
