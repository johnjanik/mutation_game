# A Bost–Connes triple for ATG

[Read note 16](atg-thermal.pdf) · [LaTeX source](atg-thermal.tex) · [Calculator](thermal.py) · [Tests](check_thermal.py) · [Research series](../README.md)

The finite flip in the [adelic operator](../diagonal/) exchanges one boson and one fermion at the same prime. On each block the exchange has square log A. Its normalized phase is the ATG Clifford involution, including the signs and the square roots of prime multiplicities.

Using the finite ATG coordinates to represent cyclotomic observables gives a compact even spectral triple for the rational Bost–Connes algebra. Its square generates the prescribed time evolution. The signed heat trace of a residue projection is a finite Dirichlet polynomial. At zero it gives the even index, which recovers the earlier odd winding values after reflection and doubling. Pages 9–12 give the construction, the commutator bounds, the index and the exact partition function.

For example, both 1 modulo 15 and 1 modulo 105 have winding index 6. Their traces share the terms from 3 and 5. The remaining term comes from 15 in the first trace and 7 in the second. A winding supported on 1 modulo 3 retains index 4 in the dual system, away from the entire locus of zero real coordinate.

The original operator remains Fourier self-dual. The new even triple has a different distance on the finite diagonal. The discrepancy grows without bound at high precision, even allowing scalar changes of the block magnitudes compatible with Bost–Connes time and bounded commutators.

## Information and energy

As inverse temperature decreases to 1, the mean conditional entropy per flip tends to 1/ln 2 bits for the original boson ensemble and 3/(2 ln 2) bits for the graded ensembles. The corresponding probabilities that two independent trials in the same input block flip the same prime are 1/2 and 1/3. These results use the block label as known information.

The [maximal one-flip rate](../growth/) compares exceptional integers at each level. Under thermal sampling the one-flip rate per squared ATG energy unit tends to zero in probability. Counting all patterns of a typical graded block gives 2 ln 2 times the maximal one-flip rate. The [Schwarzschild comparison](../bekenstein/) remains conditional on a physical energy unit, a radius and a choice of entropy.

Pages 13–16 connect the local trace, the dual system and number-field extensions to the six manuscripts. A Gaussian integer example tests the counting argument in the supplied arXiv version of the arithmetic-model paper. The construction uses ideal-norm measures independently of that argument.

## Reproduce the calculations

Run the following commands with Python 3.10 or later. The calculator and tests use only the standard library.

~~~sh
python3 thermal.py 12
python3 thermal.py 12 --bits 2
python3 thermal.py 30 --beta 2 --cutoff 20000
python3 thermal.py --cylinder 3 1
python3 thermal.py --cylinder 15 1 --beta 2
python3 thermal.py --cylinder 105 1 --beta 2
python3 check_thermal.py
~~~

- The positional argument is the corrected integer A. The displayed boson label refers to the exchange model on pages 2–4. The number of marks and the spectral multiplicities use the marked representation on pages 9–12.
- `--bits` accepts distinct prime divisors of A. Changing the initial bits can reverse signs while preserving the output probabilities.
- `--cutoff N` averages over the finite conditional range 2 through N. The infinite critical limits are computed separately from the analytic formulas. A fixed cutoff distorts the distribution near the transition.
- `--cylinder M R` displays signed coefficients for R and −R modulo M. A printed coefficient c at A contributes c times A raised to the power −β. The continued value at β = 0 is the sum of the coefficients.
- The tests check finite blocks, the tensor signs, the marked representation and trace, estimates on shifts and projections, prime moments, the field-extension example and the Gaussian residue counts. The limiting laws are proved in the note.

## Rebuild the note

The vector diagram is included. To redraw it, run `python3 exchange.py` with ReportLab installed.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-thermal.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-thermal.tex
~~~
