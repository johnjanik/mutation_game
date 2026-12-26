# The trace, the state and ATG distance

[Read note 20](atg-measured.pdf) · [Interactive examples](measured.html) · [LaTeX](atg-measured.tex) · [Calculator](measured.py) · [Finite tests](check_measured.py) · [Research series](../README.md)

This note develops the arithmetic corner of [note 19](../modular/atg-modular.pdf) as a geometry with the normalized trace $\tau$ and the modular state $\psi$. It retains the self-dual triple of [note 6](../diagonal/atg-diagonal.pdf) on the continuous adelic observables. The coefficient algebra used for commutators is the norm closure of the finite modular frequency sums, weakly dense in the finite factor $R$.

## What the two functionals determine

- **Pages 2–5** recover ATG depth from the logarithm of the relative density, normalized at its spectral minimum. The domains of the modular eigenoperators recover every prime valuation. Among the specified measurable cuts the state determines the window up to a finite unit. Specific signed residue classes still need a marking.
- **Pages 6–7** recover the logarithmic height of a positive rational from the local increments and again from ratios of measured winding indices.
- **Pages 8–11** identify the original spectral distance on probability measures on the integral strip with optimal transport for the ATG metric. Formula (9) computes the distance between two residue cylinders in the first shell. The method gives bounds for the two states on the whole window.

## The new operator

Pages 12–18 construct a locally compact semifinite spectral triple. The original copy contributes the winding class. A family of two by two blocks measures sums of local increments. On a coefficient of nonzero modular frequency $-\log(a/b)$ in lowest terms the commutator norm is $\log\max(a,b)$ times the operator norm. The base commutator seminorm, gap $1/2$ and measured index 2 are unchanged. The spectrum gains new branches. The auxiliary masses are choices.

Pages 19–21 add comparisons along the rational graphs. Their largest uniform scale in this construction is $(\log 2)/2$. The extended coefficient metric is finite on all states of the coefficient algebra. It need not induce the weak-star topology. For the trace and arithmetic state the coefficient distance is approximately 0.396049. This uses multiplier tests. On the base algebra the induced states have transport distance between approximately 0.066751 and 0.137260. Page 22 proves an obstruction to identifying the two metrics on residue cylinders under a uniform height bound.

## Run the examples

Open `measured.html` locally in a modern browser. It uses no network resources. The first view compares the modular phase and rational height. The second matches two residue classes through successive prime powers. The third shows the density of each measure by depth.

Run these commands in this directory with Python 3.10 or later.

```sh
python3 measured.py arrow 101/100
python3 measured.py distance 2 0 3 0
python3 measured.py tensor 1 1/2 -3/5
python3 measured.py states
python3 check_measured.py
```

The distance inputs are the first modulus and residue followed by the second modulus and residue. The tensor inputs are the entries in fixed bases. The calculator works independently using the standard library. The tests import the sibling modules `modular` and `thom`. They include 1,634 finite assignment comparisons, independent numerical integration, Pauli matrices, height and tensor identities, the sharp comparison scale and the metric obstruction. The analytic results rely on the proofs and have not been independently peer reviewed.

## Build the note

The included vector figure is sufficient to build the PDF. To regenerate it, use `python3 overlap.py` with ReportLab installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-measured.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-measured.tex
```
