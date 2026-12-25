# Can ATG select the arithmetic coupling?

[Read the 14-page note](atg-comparison.pdf) or inspect its [LaTeX source](atg-comparison.tex). This follows [Correlations between primes](../correlations/atg-correlations.pdf).

## What comparison detects

At modulus 15 the winding tables giving 6 and 8 at the positive unit are exact dyadic restrictions of each other. Another table with positive height is a column permutation of the minimum. Pages 4–6 show how this ambiguity persists under unit multiplication and reduction between resolutions.

The diagonal signs provide a distinguished even distribution at each prime. Page 7 adds these distributions as a row and column to the original table. With the one-prime sums fixed, the completed rank equals two plus the rank of the difference from the minimum-height table. The minimum is the only completion attainable from the two single-site terms at their original asymptotic rate. Requiring this preparation is the remaining assumption. A uniform reference gives a different answer.

Pages 9–11 extend the comparison test to the linear coefficient of a specified Euler product. Pages 12–13 distinguish integral restrictions, the norm of a tensor of chosen rational lifts and the stable height of a product residue.

## Reproduce the examples

Run these commands here with Python 3.10 or later. The [calculator](comparison.py) uses the standard library.

```sh
python3 comparison.py
python3 comparison.py pair 2
python3 comparison.py pair -4
python3 comparison.py transfer 15 2
python3 comparison.py transfer 105 0
python3 comparison.py transfer 105 1
python3 comparison.py height 5 2 8
python3 check_comparison.py
```

At 15 the parameter is the integer coefficient of the correction W. The previous construction realizes every even coefficient. At 105 the parameter counts signed copies of the triple correction. Both transfer tests build the full matrix and compute its rank over the rationals. The height command takes a modulus, a unit residue and a positive power. Costs in the calculator are multiples of natural logarithms. Two-site rates are in bits.

The [checks](check_comparison.py) verify the local maps, ranks, permutation, height calculations and projected corrections. With the [previous calculator](../correlations/correlations.py) present, they also check all moduli through 240 with two distinct prime factors, the coherent family of changes at 5 and its reconstruction. The finite checks supplement the proofs and do not test the analytic lift of an infinite operator.

## Build the PDF

The figure is included. To redraw it, run `python3 powers.py` with ReportLab installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-comparison.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-comparison.tex
```
