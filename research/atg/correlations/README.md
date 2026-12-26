# Correlations between primes

[Read the 16-page research note](atg-correlations.pdf) or download [the interactive table](prime-correlations.html) and open it in a browser. The table is a standalone file. It computes the signed product in JavaScript and needs no server or external assets.

## Try two experiments

- Choose **3 × 5** and compare zero with one extra copy. The selected index at 1 changes from 6 to 8. **Show change only** isolates a signed table with zero row and column sums. The extra copy costs 8 log 2 under the proposed two-prime normalization.
- Choose **3 × 5 × 7** with one extra copy. Compare residues 1 and 6 at 7, then select **Sum all six**. The change at 1 modulo 105 is +4. When any coordinate is forgotten, the change vanishes. Even all the pair values leave some three-prime data undetermined.

## Results

The [previous construction](../diagonal/) fixes the one-prime winding indices. Positive rational dilation forces a distribution relation on the unit tables. The same integer label appears at each prime, so multiplication by one prime moves residues at the others. Keeping those unit parts in a graded tensor product gives the index formula on page 5.

The new directions at each modulus form the reflection-odd part of a tensor product of kernels. Pages 9–12 give an integer reconstruction and an operator construction realizing any coherent odd correction with a sufficient factor of four. The construction uses the earlier Haar lift, sign multiplicity and calibrated spectrum. Pages 6 and 14 give **additional** least-height rules. Their uniqueness conclusions depend on these rules. Ordinary local losses alone do not determine the joint index.

Page 15 discusses the quadratic growth of distinct positive index levels. Their infinite multiplicities prevent reading an ordinary two-dimensional Weyl law from this count.

## Command line

Use Python 3.10 or later. The calculator and arithmetic checks use the standard library.

```sh
python3 correlations.py
python3 correlations.py 15 --table
python3 correlations.py 15 1 --neutral --table
python3 correlations.py 15 1 --contrast 3 1 2 --contrast 5 1 3
python3 correlations.py 105 1 --contrast 3 1 -1 --contrast 5 1 -1 --contrast 7 1 -1
python3 check_correlations.py
```

The positional arguments are the modulus and an optional residue, defaulting to 1. Nonunits reduce by their common factor with the modulus. Each contrast specifies a prime and two distinct integer representatives that are units there. Multiple contrasts form **one** extra tensor. The neutral flag instead adds the unmarked seed. The table option lists only nonzero unit entries. The Python functions `analyze` and `synthesize` implement the integer expansion across divisors.

The arithmetic checks include comparisons against the sibling diagonal calculator when present, direct enumeration of the signed bits, projection identities, exact rational ranks, height minimization and the three-prime example. For the optional browser checks, run `python3 check_explorer.py` with Python Playwright and Chromium installed. The test loads the standalone HTML into a headless page and compares the tables with the Python formulas.

## Rebuild

The vector figure is included. Run `python3 tables.py` with ReportLab to regenerate it. Build the [source](atg-correlations.tex) with pdfLaTeX twice.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-correlations.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-correlations.tex
```
