"""Independent reproducible checks for the G2 example. Run with Python 3.10+."""
from fractions import Fraction
from collections import Counter
from math import sqrt, log, exp, cosh, isclose, prod, fsum

C = ((2, -3), (-1, 2))
B = ((2, -3), (-3, 6))
W = 3*sqrt(2)
PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)

def pair(p, q):
    return sum(p[i]*q[j]*B[i][j] for i in range(2) for j in range(2))

def label(p, i):
    return sum(c*x for c,x in zip(C[i],p))

def move(p,i):
    return tuple(c - (j==i)*label(p,i) for j,c in enumerate(p))

def orbit(p):
    pts, queue = {p}, [p]
    while queue:
        old = queue.pop()
        for i in (0,1):
            new = move(old,i)
            assert pair(old,old)==pair(new,new)
            assert move(new,i)==old
            if new not in pts:
                pts.add(new)
                queue.append(new)
    return pts

def val(q, p):
    if not q:
        return float('inf')
    n, d = abs(q.numerator),q.denominator
    m = 0
    while n%p==0:
        n//=p
        m+=1
    while d%p==0:
        d//=p
        m-=1
    return m

def Z(t):
    return 2+3*t+2*t*t

def loss(q,p,lam):
    """The fixed seven-label reference includes q=0."""
    if not q:
        return W*log(7/2)
    if p:
        return W*log(7/Z(exp(-lam/W*abs(val(q,p))*log(p))))
    r = min(float(abs(q)),float(1/abs(q)))
    s = W+lam/2
    return W*log(7)+lam/2*log(Z(r*r))-s*log(Z(r**(lam/s)))

def cocycle(q,a,lam):
    """a is a dictionary of exceptional components, default 1, with infinity indexed by 0."""
    assert q and 0 < abs(q.numerator) and q.denominator>0
    assert prod(Fraction(p)**val(q,p) for p in PRIMES)==abs(q)
    places = [0]+[p for p in PRIMES if val(q,p)]
    return fsum(loss(q*a.get(p,Fraction(1)),p,lam)-loss(a.get(p,Fraction(1)),p,lam) for p in places)

def close(a,b,tol=2e-10):
    assert isclose(a,b,abs_tol=tol,rel_tol=tol), (a,b)

def run():
    short = orbit((1,0))
    long = orbit((0,1))
    assert len(short)==len(long)==6 and not short & long
    pts = short|{(0,0)}
    assert (2,1) in short and (1,2) not in short|long
    assert Counter(1+label(p,1) for p in pts)=={0:2,1:3,2:2}
    assert Counter(2+label(p,0) for p in pts)=={0:1,1:2,2:1,3:2,4:1}
    print('Orbit sizes',len(short),len(long),'width', W)
    for p in pts:
        for q in pts:
            assert sum(pair(p,r)*pair(q,r) for r in pts)==6*pair(p,q)
    # Numerical check of the second variation with log singular values mu(X).
    X=(0.31,1.19)
    logs=[pair(X,p) for p in pts]
    for arch in (0,1):
        eps=0.002
        s = W+arch*eps/2
        delta = s*log(fsum(exp(eps*x/s) for x in logs)/7)
        close(2*W*delta/(eps*eps),6/7*pair(X,X),tol=4e-4)
    for q in [Fraction(2),Fraction(1),Fraction(-2,3),Fraction(49,8),Fraction(-39,25)]:
        for lam in (0.1,0.7,W,2*W):
            h=log(Z(float(q*q)))/2+sum(2*max(0,-val(q,p))*log(p) for p in PRIMES)
            budget=lam*(h-log(7)/2)
            surplus=0
            for p in (0,*PRIMES):
                t=-val(q,p)*log(p) if p else log(abs(float(q)))
                s=W if p else W+lam/2
                surplus+=s*log((3+4*cosh(lam*t/s))/7)
                assert -1e-10<=loss(q,p,lam)<=W*log(7/2)+1e-10
            close(cocycle(q,{},lam),budget-surplus)
            if q==2 and lam==W:
                print('x = 2, lambda = w')
                print('finite / real / total / upper bound:',*[round(y,8) for y in
                     (loss(q,2,lam),loss(q,0,lam),cocycle(q,{},lam),budget)])
            for a in [{0:Fraction(0)}, {2:Fraction(0),3:Fraction(1,9),0:Fraction(-3,7)}]:
                r=Fraction(-5,6)
                close(cocycle(q*r,a,lam),cocycle(q,{p:r*a.get(p,Fraction(1)) for p in (0,*PRIMES)},lam)+cocycle(r,a,lam))
        eps=1e-6
        close(cocycle(q,{0:Fraction(0)},eps)/eps, log(abs(q.numerator)*q.denominator),tol=2e-6)
    totals=[cocycle(Fraction(prod(PRIMES[:j])),{0:Fraction(0)},W) for j in range(1,len(PRIMES)+1)]
    assert all(x<y for x,y in zip(totals,totals[1:]))
    print('All checks passed.')

if __name__=='__main__':
    run()
