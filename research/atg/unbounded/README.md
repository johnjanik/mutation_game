# An unbounded product for ATG

[Read note 18](atg-unbounded.pdf) · [LaTeX source](atg-unbounded.tex) · [Calculator](unbounded.py) · [Tests](check_unbounded.py) · [Research series](../README.md)

[Note 17](../thom/) identified the full odd class. This note checks Kucerovsky’s unbounded product conditions on explicit tensor spaces. It uses the all-prime [adelic operator](../diagonal/) and the [marked Bost–Connes triple](../thermal/).

## What the marked triple gives

Balancing the real correspondence against the marked representation gives the rational seed labels, including all denominators. On a block of corrected numerator N, the natural product has squared energy j(ξ) + log N. Grouping the finite cost into its band κ(N) gives the exact seed operator with squared energy j(ξ) + κ(N). The two even operators are joined by an unbounded homotopy over the original algebra.

The change of magnitude is essential for this identification. Two marked energies can be arbitrarily far apart inside one adelic level. Page 17 gives the general necessary estimate. Changing the final scalar energy sequence alone cannot restore the original Bost–Connes time evolution.

## The completed product

The middle algebra is enlarged by the compact operators preserving the marked grading. Its quotient by these compacts is the original algebra and the inclusion splits the quotient. The first factor carries the Haar insertion, the real orientation, the rational signs, the stabilized additive Fourier action and the geometric blocks needed for the transverse metric.

Pages 10–14 give the module construction, a rotation proving the first class and the domain, connection and positivity checks. Page 15 adds the geometric cycle of class zero. The result is unitarily identified with the original calibrated operator. The winding at 15 minus the one at 3 still pairs to 2.

For the modified marked magnitude t√κ(N), the product criterion forces Eₘ = t√m + O(1) among scalar laws on the fixed signed levels. Conversely, every positive sequence with that bound passes the same criterion. The metric requires its own bound. Changing E₄ by 2⁻²⁰/20 preserves the point metric, the unit crossing and Fourier symmetry. The numerical slope and the geometric inputs are choices in the construction.

## Reproduce the examples

Run these commands here with Python 3.10 or later. The calculator uses only the standard library. The tests import the programs in the sibling directories `diagonal`, `calibration`, `thermal` and `thom`.

~~~sh
python3 unbounded.py block 3 10 --frequency 1/2
python3 unbounded.py block 3 1/3
python3 unbounded.py bands 8
python3 check_unbounded.py
~~~

- `block PRIME N` takes a marked prime and a positive rational label. It displays the corrected numerator, the squared flip coefficients, the product magnitudes and the calibrated energy. The default frequency is 1/2. The command accepts primes up to one million and label numerators up to ten million.
- `bands K` compares two marked energies in each of the first K bands. Half their separation is the smallest possible worst error for a common energy. The command accepts K from 1 to 40.
- The tests compare 21,600 inputs with the earlier seed implementation. They check the finite signs, weights, dilation inequalities, Pauli doubling, rotation, projected connection witness, calibration and windings. The infinite-dimensional claims rely on the proofs and the lift estimates of the earlier notes.

## Rebuild the note

The vector diagram is included. To redraw it, run `python3 bands.py` with ReportLab installed.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-unbounded.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-unbounded.tex
~~~
