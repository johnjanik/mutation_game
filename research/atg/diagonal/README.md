# Orientation from the rational diagonal

[Read the 18-page note](atg-diagonal.pdf) or open the [TeX source](atg-diagonal.tex). It builds on the [explicit spectrum](../spectrum/atg-spectrum.pdf) and the [ATG precision metric](../transverse/atg-transverse.pdf).

For the two diagonal units, the first separating modulus at a finite place is 4 at 2 and p at odd p. The precision is its natural logarithm. This leads to two choices.

- **Choose the least cost.** The minimizer is 3. Recalibrating the earlier operator keeps its positive projection and its entire odd K-homology class. See page 15.
- **Include every prime once.** Charging the actual precision of each local change gives local compactness, including as the sign prime grows. The index is +4 on the first positive unit branch at each prime and −4 on the negative branch. See pages 4–10.

Both operators have the same transverse point metric and stabilized Fourier symmetry. A primitive character transports a specified frequency band across the gap modulo compact errors. Requiring one unit of energy transfer fixes the endpoints at −1/2 and +1/2. The explicit formula keeps the earlier spacings on each side. The gap condition and the spacing rule are additional assumptions. Page 14 also gives an extremal slope defined by the metric, without a closed form.

The polynomial on page 16 combines the local signs. Its first derivative gives the all-prime cylinder index after antisymmetrization and the symmetry multiplicity. The constant term gives an extra summand with zero index on every single-prime cylinder and an additional +2 over 1 modulo 15. Thus even all the single-prime indices, metric and spectrum leave a mixed-prime ambiguity.

## Calculator

Run these commands in this directory with Python 3.10 or later. The calculator uses only the standard library.

```sh
python3 diagonal.py
python3 diagonal.py seed 2 1/4 1/2
python3 diagonal.py level 2
python3 diagonal.py cylinder 5 1
python3 diagonal.py cylinder 5 1 --minimum
python3 diagonal.py cylinder 15 1
python3 diagonal.py cylinder 15 1 --neutral
```

The seed inputs are the sign prime, the positive rational label and the real frequency. The level command takes the positive integer indexing the squared seed energy. The cylinder arguments are a positive modulus followed by one or more residues. Duplicates are ignored. The default includes all primes. The minimum option gives the earlier winding values. The neutral option gives the extra summand alone. The last two commands give 6 and 2, hence the enlarged operator gives 8.

Indices, corrected numerators, resolution thresholds and the commutator budget check use exact arithmetic. Decimal energies and coefficients are for display. For the unchanged geometric levels use the metric command of [the previous calculator](../spectrum/). The number of a coincident index level changes by the formula on page 13, implemented by `diagonal.matching_level`.

## Checks and build

```sh
python3 check_diagonal.py
pdflatex -interaction=nonstopmode -halt-on-error atg-diagonal.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-diagonal.tex
```

The checks require NumPy. They compare independent signed sums, local tensor products and direct enumeration. They also check the diagonal character on rational samples, valuations, Clifford matrices, frequency translation and the calibrated levels. Finite matrices test identities used by the construction. The index proof uses infinite-dimensional Hardy spaces.

The supplied `crossing.pdf` is sufficient for the TeX build. To regenerate the figure, use `python3 crossing.py` with ReportLab installed.
