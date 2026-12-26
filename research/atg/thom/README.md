# The full Connes–Thom comparison

[Read note 17](atg-thom.pdf) · [LaTeX source](atg-thom.tex) · [Calculator](thom.py) · [Tests](check_thom.py) · [Research series](../README.md)

The [marked Bost–Connes triple](../thermal/) has even class x. Let ρ negate the finite coordinate while fixing the prime shifts. With increasing real winding, the [all-prime self-dual Dirac operator](../diagonal/) restricts to the Thom transform of 2(x − ρ⁎x) on the dual system. Here ρ⁎x denotes pullback. Pages 3–5 show why the cylinder tests determine this entire class integrally.

## How to recover the global class

The dual system omits all adèles whose real coordinate is zero. Page 9 gives an independent boundary class for each prime that disappears under restriction. For the self-dual operator, real reflection resolves this ambiguity. Lift the Thom transform of x − ρ⁎x to the full algebra, then subtract its real reflection. Every choice of lift gives the same odd class.

Pages 6–8 construct a specific lift using the positive rational subgroup and the two rational signs. The eight copies of the adelic operator give two copies of this induced class in ordinary complex analytic K-homology. This works for every [admissible positive energy law](../calibration/). The metric summand has zero class. Recovering the ATG distance and the implementation of Fourier symmetry requires additional operator data.

## Three test windings

For a positive winding over 1 modulo M, the induced class and the full class have the following indices.

| M | Marked | Finite reflection | Induced | Self-dual |
|---|---:|---:|---:|---:|
| 3 | 1 | −1 | 2 | 4 |
| 15 | 3 | 0 | 3 | 6 |
| 105 | 3 | 0 | 3 | 6 |

Subtract the winding at 3 from the one at 15. The induced index is 1, so the doubling is exact. Both loops can live over the real interval [1, 3], away from the entire omitted locus. The windings at 15 and 105 have different integral coordinates after transfer and the same index.

## Reproduce the calculations

Run these commands inside this directory with Python 3.10 or later. The calculator uses the standard library. The tests also import the earlier programs in the sibling directories `diagonal` and `thermal`.

~~~sh
python3 thom.py 15 1
python3 thom.py 15 1 --subtract 3 1
python3 thom.py 15 1 --subtract 105 1
python3 thom.py 6 2 --scale 5
python3 check_thom.py
~~~

The calculator accepts a residue modulo a positive integer, an optional second residue to subtract and an optional positive dilation. It gives the coinvariant basis coordinates before and after reflection and transfer. The command-line limit is 10,000 for each scaled modulus. Equation (8) applies to arbitrary matrix unitaries once their transfer is known. The program computes transfers for cylinder windings.

The tests compare all 15,581 sampled residues with the original marked index. They also check the basis, subdivision into finer cylinders, dilation, copy orientations, the shift defects in the boundary unitary and heat scaling. The infinite-dimensional conclusions rely on the arguments in the note.

## Rebuild the note

The vector diagram is included. Run `python3 copies.py` with ReportLab installed to redraw it.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-thom.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-thom.tex
~~~
