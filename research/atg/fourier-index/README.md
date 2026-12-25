# Fourier duality and an odd index

[Read the 16-page research note](atg-fourier.pdf) or open the [LaTeX source](atg-fourier.tex). It continues [Transverse distance on adèle classes](../transverse/atg-transverse.pdf) and restates the arithmetic comparison metric.

## What the construction does

In the crossed product of the adèles by nonzero rationals, additive Fourier transformation exchanges large and small balls. A reduced radial space at each prime gives an oriented shift with energy spacing log p. The positive real orientation and the product formula determine the signed steps once we impose the balance law. A unitary in a matrix algebra over the unitization realizes an index of −1 for each prime.

A faithful geometric representation preserves the ATG distance between the states obtained by evaluating the identity coefficient. Adding the prime operators to this representation preserves its commutator seminorm on every element of the specified dense algebra. There is also a coupled version with the same transverse distances.

The class factors through the fixed point 0. The note gives a separate obstruction for any index invariant under reflection at the real place alone. Such an index vanishes on classes coming from the complement of 0. The operator is unique up to unitary equivalence within the stated model at each prime. The full spectral triple still involves choices.

## Reading guide

| Pages | Main question |
| --- | --- |
| 1–2 | How do signed gains arise from arithmetic comparison? |
| 3–4 | Why do the prime energies fall halfway between integer multiples of log p? |
| 5–6 | Why does the index survive in the full nonunital algebra? |
| 7–11 | How do Fourier reversal, compact resolvent and the exact transverse metric coexist? |
| 12–14 | Which choices remain, and why does real reflection constrain the index? |
| 15–16 | How is an arbitrary odd pairing computed, and what remains open? |

## Reproduction

Use Python 3.10 or later with NumPy for the finite tests. The note uses pdfLaTeX with standard AMS, Palatino, Helvetica and Courier packages. No other research files are needed for the build.

```sh
python3 check_fourier.py
pdflatex -halt-on-error -interaction=nonstopmode atg-fourier.tex
pdflatex -halt-on-error -interaction=nonstopmode atg-fourier.tex
```

The script tests finite ball duality, signed shifts, height differences, the reflection projection paths and windings. A model over the field of 11 elements checks Fourier reversal, dilation covariance and the coupling. The finite positive shift is rectangular to show which output is missed. The Fredholm index and the symmetry obstruction depend on the infinite-dimensional arguments in the note. The proposals have not been independently peer reviewed.
