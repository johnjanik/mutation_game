# Transverse distance on adèle classes

[Read the research note](atg-transverse.pdf). It continues the [seven-weight example](../atg-lie.pdf). The main constructions use only the uniform local gain calculation on page 2. The signed correction on page 10 retains the full seven-weight price.

The question is what arithmetic comparison determines about a spectral triple for the action of nonzero rationals on the adèles. The note gives an extremal property of the normalized metric, two explicit operators, a formula for distances between states induced by probability measures and a heat-trace obstruction. The constructions are research proposals with proofs for review.

## Reading guide

| Pages | Question |
| --- | --- |
| 1–3 | How can a comparison detect a change in a local unit? |
| 4 | How can one obtain finite heat trace without choosing an enumeration? |
| 5–7 | How can one represent all adèle pairs with Haar measure and retain compact resolvent? |
| 8–9 | Which state distances are determined, and what prevents finite heat trace in the Haar model? |
| 10–11 | Where does the exceptional representation enter, and which choices remain? |

## Reproduction

Run the checks in this directory with Python 3.10 or later.

```sh
python3 check_transverse.py
```

The standard library checks cover the one-prime example, 42 rational points, rational dilations, numerical Fourier multipliers, the signed correction and the elementary residue count. If NumPy is available, the script also checks the multiplier and commutator bounds on residues modulo 8 using finite matrices. These finite tests illustrate the arguments. They do not verify the analytic or spectral triple proofs.

To build the PDF, run pdfLaTeX twice. The note is a single TeX file.

```sh
pdflatex -halt-on-error -interaction=nonstopmode atg-transverse.tex
pdflatex -halt-on-error -interaction=nonstopmode atg-transverse.tex
```
