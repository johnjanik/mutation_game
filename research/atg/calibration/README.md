# Can arithmetic fix the energy scale?

[Read research note 13](atg-calibration.pdf) · [LaTeX source](atg-calibration.tex) · [Calculator](calibration.py) · [Research series](../README.md)

In the [diagonal model](../diagonal/atg-diagonal.pdf), write the index operator as a fixed phase times a positive energy assigned to each integer level. Arithmetic comparison of the level spaces and adelic Fourier duality allow many assignments. A primitive transfer of one energy unit fixes the ground magnitude at 1/2. Even the growth exponent of the higher energies can vary while keeping that transfer, the ATG point metric and the odd pairing away from zero.

The [previous note](../reconstruction/atg-reconstruction.pdf) reconstructs the signed ground projections. This note recovers every signed level of the inserted seed from a single local **phase commutator** and the represented actions, under the given Haar and Clifford assumptions. A separate local **Dirac commutator** records the energy differences on these subspaces. Knowing only its norm loses the differences in the calibrated examples.

## Reading guide

| Pages | Result |
| --- | --- |
| 1–3 | Ground transfer, variable slope and independent changes to individual levels |
| 4–8 | Failure of raw cost addition on the grouped levels, a graded alternative and recovery of a rational slope from two measured loss tables |
| 9–10 | Auxiliary shifts and repeated copies, including a pair with the same spectrum and all matrix commutator norms |
| 11–16 | Reconstruction of the dimensionless signed seed projections and a limit on auxiliary recovery |
| 17–18 | A local spacing measurement with a denominator bounded below by 1/32 |
| 19–21 | An exact bounded-commutator criterion for strictly increasing unbounded scalar laws in the diagonal model |
| 22–24 | Different growth rates after any common finite prefix, the certified dyadic scale and sources |

The criterion is a square-root upper bound on the energy and a uniform bound on successive differences. One modified tent function detects both failures. The metric estimate requires a numerical bound as well. The examples on page 22 satisfy it. Counts refer to distinct positive index energies. Each occurs with infinite multiplicity.

## Compute the examples

Run from this directory with Python 3.10 or later. The calculator and first test use only the standard library.

~~~sh
python3 calibration.py
python3 calibration.py --slope 1/2097152
python3 calibration.py --count 4 7
python3 calibration.py --phase 3/4 1/5
python3 calibration.py --recover 274878431232 68719738880
python3 calibration.py --ambiguity
python3 check_calibration.py
~~~

- `--count N S` keeps the first N square-root levels, varies the subsequent exponent and counts all levels through the ground plus S slope units, including equality. For N = 4 and S = 7 the three counts are 64, 1,024 and 16,384.
- `--phase` takes the squared even fraction on the low real band and the fraction in the arithmetic sector of level one. The example returns arithmetic level 3, real level 4 and total level 7.
- `--recover` takes primitive determinants reconstructed from the two finite-place loss tables at levels 4 and 9. It returns the ratio of slope to ground, and the slope given the selected ground magnitude. The default is 1/2. The inputs are extra measurements on energy-weighted matrices.
- `--ambiguity` gives two different slopes with identical losses at level 4. The second determinant distinguishes them.

For finite tests of the reconstruction in a scrambled basis, the local probes and the matrix norm example, run `python3 check_levels.py` with NumPy. These calculations supplement the analytic arguments. They do not test infinite-dimensional convergence.

## Rebuild

The vector figure is included. To redraw it, run `python3 energies.py` with ReportLab. Build the paper with pdfLaTeX.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-calibration.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-calibration.tex
~~~
