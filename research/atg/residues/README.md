# Transverse distance and residue fields

[Research note 25](atg-residues.pdf) · [Interactive experiments](residues.html) · [Python calculator](residues.py)

This note uses the first shell and the arithmetic expectations of [note 24](../sufficiency/). An expectation averages over a closed group H of adelic unit multipliers and preserves the trace, the arithmetic state and the canonical rational arrows. Write a for the order of its image modulo a prime p. Sufficiency means that one channel can recover the original first-field states from their restrictions.

## What does ATG force?

A fair sign at one odd place contracts transverse transport, fixes all the functions measuring lengths of rational arrows and acts by a tensor product of dyadic maps of linear height. It still merges the original residues 1 and −1. The ordinary one-way ATG restriction allows this.

There is an exact additional test. Share a nonzero label between two records and compare that tensor with the one obtained by adding 1 to both records. Translation is a height-zero isometry. Require that the translated tensor can still be obtained from the original at zero ATG rate after the expectation acts independently on the two records. The observed ranks are (p−1)/a and (p−1)/a + 1 if a > 1. They agree if a = 1. The comparison survives exactly when the field is sufficient.

Three numbers coincide in nats, each equal to log a.

- The relative entropy lost on residue 1 against the normalized shell.
- The ATG copy rate to restore the nonzero equality tensor.
- The sum of the local logarithmic operator gains of the normalized average. Only places dividing a contribute.

The equality of costs does not impose their vanishing. If the translated comparisons survive at all first prime splits, the averaging group splits across primes, and the least possible range averages over all principal units. When actual matrix entries must be dyadic at every precision, only the unit group at two can remain.

## Guide to the proofs

- Pages 2–6 give the assumptions, the metric partitions, the two-record cost formula and the sign counterexample.
- Pages 7–13 prove the translated comparison, the full rank growth criterion, the recovery cost and a two-record interpretation of the index from note 24.
- Pages 14–18 distinguish the original arrow-length function from the distance between observed endpoint laws. They prove a gap dichotomy, a finite test using rational labels and the optimal height for detecting a sign.
- Pages 19–20 distinguish exact dyadic entries from varying-accuracy comparison, and independent repetitions from a common multiplier on an entire word.
- Pages 21–22 identify the operator price at each place and show how normalization and approximation affect the price.
- Pages 23–25 discuss nonidempotent channels, the least range and the sources.

## Reproduce the examples

Open `residues.html` locally. The interactive experiments run offline. The calculator and finite checks use Python 3.10 or later and the standard library.

```sh
python3 residues.py field 3 2
python3 residues.py field 7 3
python3 residues.py labels 13
python3 residues.py arrow 3 2 5/4
python3 residues.py arrow 7 3 9/8
python3 residues.py arrow 7 3 11/10
python3 residues.py height 5 50
python3 residues.py copies 5 2 8 --blocks 3
python3 check_residues.py
```

The first argument to each subcommand is p. The `field`, `arrow` and `copies` commands take the subgroup order a next. The `arrow` command uses the ratio up to inversion and tests for a strict drop on a positive-measure set. The first-field order suffices for this decision. The optional distance infimum assumes the specific sign lift {1, −1} at an odd p. The `height` example uses this lift with the target resolution N. Its witness uses the finite coordinate Bz with z the least common multiple through N divided by the largest power of p at most N.

The checks compare rational ranks, operator norms, congruences and orbits, including shared signs, under changes of resolution, multiplier and replica count. These are finite examples. The general arguments in the note have not been independently peer reviewed.

## Build the PDF

The vector figure is included. To regenerate it, run `python3 branches.py` with ReportLab installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-residues.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-residues.tex
```
