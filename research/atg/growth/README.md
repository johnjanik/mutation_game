# Does ATG force maximal spectral growth?

[Research note 14](atg-growth.pdf) · [LaTeX source](atg-growth.tex) · [Calculator](growth.py) · [Research series](../README.md)

This note compares prime directions in the [diagonal representation](../diagonal/atg-diagonal.pdf) with the admissible energy laws from the [calibration note](../calibration/atg-calibration.pdf). It keeps the self-duality, reflection, off-zero pairing, primitive crossing and ATG point metric fixed. The results concern a common increasing, unbounded scalar assignment on the index summand.

## Results

- The phase recovers the prime directions of a single Clifford flip. Their maximum number at arithmetic level k is the largest r for which the product of the first r primes is at most 2 raised to the power 4^k. The logarithm of that count and the maximum Shannon entropy both equal 2k − log₂(2k) + o(1) bits.
- Bounded commutators impose a square-root upper bound. A matching lower bound is equivalent to preserving the unbounded domain of the reference operator. The same domain admits examples without any limiting coefficient.
- Matching the one-flip cost with squared excitation energy in both directions at a prescribed price γ would force the leading coefficient √(2/γ). The price is a trial conversion. ATG does not prescribe it. Even a perfect match across all levels can occur at different prices.
- Any closed interval in [0, 2⁻²⁰] is realized as the set of limits of the normalized energy along subsequences, while retaining any finite initial segment of the original law. The endpoints are measurable by two localized essential norms once the relative energy operator is given.

The count selects one prime per flip. Allowing every even subset of the active bits yields a much larger label at the very same energy. The partition sum in the note counts selected labels. The ordinary heat trace is infinite because every index energy has infinite multiplicity.

## Reading guide

| Pages | Question |
| --- | --- |
| 1–4 | How do the power exponent, two-sided growth and leading coefficient differ? |
| 5–9 | Which primes can the phase distinguish, and what do those labels cost? |
| 10–12 | How many extra copies does comparison require in either direction? |
| 13–15 | Can raw powers, weighted matrices or an additive rule fix the rate? |
| 16–18 | What do counts below a cutoff and their convergence threshold detect? |
| 19–22 | How can the crossed product and a local 2-adic test detect the limiting interval? |

## Reproduce the examples

Run from this directory with Python 3.10 or later. The calculator uses only the standard library.

~~~sh
python3 growth.py --numerator 30
python3 growth.py --capacity 10
python3 growth.py --compare 4 5
python3 growth.py --price 1
python3 growth.py --price 4
python3 growth.py --level 4
python3 check_growth.py
~~~

- `--numerator A` shows twice the local loss derivatives and the conditional probabilities. It accepts corrected numerators from 2 through 10¹².
- `--capacity K` enumerates primorial thresholds through K, up to 10. Integer arithmetic determines the cutoffs. The last entropy column uses the prime number theorem.
- `--compare K BITS` compares the maximum prime count with an integral binary budget. For k = 4, 43 labels need two copies of a 5-bit budget.
- `--price P` gives the two limiting extra-copy rates at γ = P times 2⁴¹. The default P = 1 matches the reference law. At P = 4 the half-slope law matches. The oscillating law never matches both directions.
- `--level K` compares finite squared excitations at the reference price. The column of bit budgets uses a ceiling, with floating-point values for the nonintegral energy examples. Finite costs can be large even when asymptotic overhead per level is zero.

For finite tests in hidden bases with repeated sectors run `python3 check_channels.py` with NumPy. They start with the finite center projections and test the extraction of Clifford weights, both signed identity tensors and the 2-adic commutator. The finite tests do not establish convergence or compactness in the infinite representation.

## Rebuild

Both vector figures are included. To redraw them use `python3 figures.py` with ReportLab. Then run pdfLaTeX twice.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-growth.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-growth.tex
~~~
