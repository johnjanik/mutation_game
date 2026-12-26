# An index away from zero

[Read the research note](atg-reflection.pdf) or open the [LaTeX source](atg-reflection.tex). This continues [Fourier duality and an odd index](../fourier-index/atg-fourier.pdf) and uses the comparison metric of [Transverse distance on adèle classes](../transverse/atg-transverse.pdf).

The question is whether a Dirac operator can change sign under reflection at the real place, commute with additive Fourier duality and detect a class supported away from the fixed adèle. The proposed construction uses a winding on the real line above a finite cylinder of units congruent to 1 modulo 3. Its index is 4, from four contributions of the same sign. The operator uses a choice of Fredholm representative and is not canonical.

## Three versions

Each version reverses orientation under reflection of the real coordinate. Each gives the ATG distance between point states of the crossed product.

| Operator | Additive Fourier symmetry | Lipschitz equality on base functions | Resolvent | Winding index |
| --- | --- | --- | --- | --- |
| Combined | Yes, with extra copies | Every translate of a chosen compact window | Locally compact | 4 |
| Full Lipschitz | No | All compactly supported Lipschitz functions | Locally compact | 4 |
| Geometric | Yes, with extra copies | All compactly supported Lipschitz functions | Compact | 0 |

The combined operator gives exact transport distances for measures carried together by any translate of a prescribed compact region. One can prescribe a finite number of such regions in advance. The full Lipschitz version gives the formula for all probabilities.

## Reading guide

| Pages | Question |
| --- | --- |
| 1–4 | Which winding survives adjoining rational dilations? |
| 5–8 | How can an abstract Fredholm phase give a locally compact Dirac operator? |
| 9–11 | How does dispersion across frequencies make a self-dual operator possible? |
| 12–14 | Which tests suffice for the metric, and how do the three versions differ? |
| 15–17 | Why are global compact resolvent and the unrestricted Lipschitz bound each problematic? |
| 18–20 | Which indices and filters pass to the Fourier side, and where does transport duality stop? |

## Reproduction

Run these commands from this directory with Python 3.10 or later, NumPy and pdfLaTeX. The vector diagram is included. To regenerate it, run the optional dispersion.py script with ReportLab.

```sh
python3 check_reflection.py
pdflatex -interaction=nonstopmode -halt-on-error atg-reflection.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-reflection.tex
```

The finite checks cover the integral ball and shell basis, winding signs, window estimates, Fourier and reflection actions, and the two-variable shear. They illustrate the formulas. The nonzero index and obstructions depend on the proofs and the cited operator-algebra theorems. This proposal has not undergone independent peer review.
