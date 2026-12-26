# Haar probabilities and ATG comparison

[Research note 27](atg-haar.pdf) · [Interactive experiments](haar.html) · [Python calculator](haar.py)

At resolution m, the original uniform Haar probabilities generate the ring ℤ[1/m]. Does ATG force an arithmetic conditional expectation to preserve this ring? The answer is no. The fair sign at three has an exact dyadic restriction with both errors zero, yet averaging gives a conditional value of 1/2. The local prices detect the new denominator and the simultaneous comparison allows the loss.

The setting is the measured corner and closed unit groups of [note 24](../sufficiency/) and the original residue labels of [note 26](../averaging/). Allowing all resolutions together, or arbitrary conditioning on replicas of just one resolution, already supplies every rational probability.

## Main results

- Pages 2–7 compare two projections of rank five modulo nine. Only one preserves the original probability ring. Finite-place prices reconstruct the ring relative to the original Haar mass and detect its failure. Testing the actual map with the phase scales of that mass would enforce preservation.
- Pages 8–10 compute the least worst-case total variation error for fixed numbers of uniform input labels. A single linear sample bound valid at every accuracy rate forces preservation. Allowing the bound to depend on accuracy admits every group. Distinct genuine expectations on a finite uniform set stay at distance at least 1/2.
- Pages 11–13 compute optimal stopping tails, the expected cost of drawing a fair sign from ternary digits and the sharp error allowed by a Lipschitz bound at one prime.
- Pages 14–19 rescale the transverse metric by powers of one prime. The limiting ratio of a fixed implementation's Lipschitz constant to the dilation height measures its dependence across primes. A single reversible isometry with finitely many Haar seeds and zero slopes at every prime exists exactly when all original rings are preserved. The observed channel alone contracts transport distances at every scale for every group.
- Page 20 lists experiments and primary sources.

The uniform sample bound and the condition on one fixed reversible implementation are additional requirements. The general proofs have not been independently peer reviewed.

## Reproduce the examples

Open `haar.html` locally. The examples run offline. The calculator and tests use Python 3.10 or later and the standard library.

```sh
python3 haar.py ring 9 4
python3 haar.py ring 9 8
python3 haar.py ring 15 14
python3 haar.py sample 3 2 1 4
python3 haar.py sample 7 3 4 5
python3 haar.py slope 3 2 2 8
python3 haar.py slope 7 6 3 12
python3 check_haar.py
```

- `ring m g ...` generates the subgroup of units modulo m from the given generators. It lists orbits, denominator primes, local operator gains and losses of the primitive tensor at unit scale and unit separation.
- `sample m d n k` uses a group of order d, n independent outputs and k uniform m-valued input labels. The errors and stopping probabilities are exact fractions. For the expected digit count the command searches for a cycle among at most 512 distinct remainders.
- `slope p d q n` uses a group of order d dividing p−1 acting on the data at p, with dilation by q to the power n. It reports the finite Lipschitz constant and limiting ratio for the construction on page 18. Prices and heights use natural logarithms.

The tests include direct enumeration of small count allocations, conditional expectations, stopping trees and scaled distances. They check finite examples of the results.

## Build the PDF

The vector figure is included. To regenerate it, run `python3 orbits.py` with ReportLab installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-haar.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-haar.tex
```
