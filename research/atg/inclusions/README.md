# Modular inclusions and local tensor maps

[Research note 22](atg-inclusions.pdf) · [Interactive examples](inclusions.html) · [Python calculator](inclusions.py)

The note reconstructs ATG's linear-height map class from the requirement that maps respect the equivalence detected by repeated finite modular probes. A second condition on two copies recovers tensor locality. The proof works for arbitrary real matrices, including rectangular and singular maps. A separate argument starts with continuous maps commuting with the shift on the compact space of phases.

The arithmetic state specifies a first full dilation and its periodic algebra in the window of [notes 19](../modular/) and [20](../measured/). The experiments use the faithful inner perturbations of [note 21](../entropy/). The tensor problem specifies labeled sites and its power parameter. Compatibility with the two-copy inclusions, the choice of periodic measurements and the matching of probe power to tensor power enter the reconstruction. One-copy modular invariance alone does not imply the conclusion.

## Results by page

- Pages 3–7 show why half-sided modular inclusions collapse in this model, construct finite invariant probes and recover dyadic matrices on the solenoid.
- Pages 8–11 give the sharp finite loss and its asymptotic converse. A map sending all invisible errors to invisible errors automatically has dyadic entries of linear height at all sufficiently large powers for ATG dimensions.
- Pages 12–16 use the state-preserving expectation for exchanging one site of two copies. The mixed minors vanish exactly for product maps. The proof constructs controlled dyadic factors. A shared random flip passes single-copy checks and fails this test.
- Pages 17–21 separate consequences of the state from choices about the comparison and address the quantifier order in [ATG, Definition 5.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L925-L950).

## Reproduce the finite examples

Open `inclusions.html` locally. The three experiments run offline. From this directory, use Python 3.10 or newer.

```sh
python3 inclusions.py matrix "1,1,1,1" --loss 1
python3 inclusions.py matrix "3/8,1/2|0,1/3" --loss 4
python3 inclusions.py matrix --loss 2 --resolution 3 -- "-1/8,2|0,3"
python3 inclusions.py exchange 1/4 --power 5
python3 inclusions.py factor "2,0,1,0|0,2,0,1" --in-dims 2,2 --out-dims 1,2
python3 inclusions.py factor "3/4,0,0,1/4|0,3/4,1/4,0|0,1/4,3/4,0|1/4,0,0,3/4" --in-dims 2,2 --out-dims 2,2
python3 inclusions.py round 5 2
python3 check_inclusions.py
```

The standalone calculator takes rational matrices in row order. Use commas within rows and `|` between rows. If a matrix starts with a minus sign, put options first and use `--` before the matrix. For factorization the last site varies fastest, with input dimensions for columns and output dimensions for rows. A nonlocal witness reports a site starting at 1 and two tuples of paired labels starting at 0. Each paired label is the output index times the input dimension plus the input index of that site.

The calculator uses exact fractions for membership decisions. Trigonometric responses and formatted decimal displays are numerical. The checks use the adjacent [entropy module](../entropy/entropy.py) for an independent evaluation of phases. They exercise finite cases and the examples in the proofs. They cannot certify a statement about all sequences.

## Build the PDF

The vector figure is included. To regenerate it use `python3 exchange.py` with ReportLab installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-inclusions.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-inclusions.tex
```
