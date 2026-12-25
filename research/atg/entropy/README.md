# Relative entropy and ATG comparison

[Research note 21](atg-entropy.pdf) · [Interactive examples](entropy.html) · [Calculator](entropy.py)

Can the arithmetic modular state recover asymptotic comparison? Pages 3–9 show that, given the labeled tensor operations and a linear arithmetic price bound, a vanishing relative entropy test is equivalent to both approximation requirements in ATG. The resulting rate measures extra direct copies per tensor power. The operational proof uses the comparison definition. The spectral formula uses the [ATG preprint](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf).

The trace and state distinguish doubling in the adelic window. They leave open the choice of local transformations and how tensors enter the experiment. Page 10 gives an explicit obstruction if the partition is forgotten. Pages 12–17 recover the full order on parallel wires directly from two distributions on their canonical block algebra. Pages 18–22 prove a diagonal extraction formula and exhibit a four-site failure of an optimized crossing-cut test. Page 23 returns to winding correlations at 3 and 5.

## Reproduce the examples

Open `entropy.html` locally. It runs offline. In the first example the signed log difference is positive inside the interval and zero at both ends. Swap the tensors to reverse the comparison. In the second example, the two endpoints hide a unit discrepancy that the intermediate scale detects.

Run the following in this directory with Python 3.10 or newer.

```sh
python3 entropy.py probe 1 10
python3 entropy.py probe 1073741825/1048576 10
python3 entropy.py profile 4,4,4,4,4 1,1,1,1,16 --theta 0.5
python3 entropy.py triangle 8 13
python3 entropy.py extract 1,8,1,1 1,1,8,1 1,1,1,8
python3 entropy.py extract 2,3,4,6 3,2,9,2
python3 entropy.py crossing 25
python3 check_entropy.py
```

- `probe` reduces each rational phase exactly before applying the sine. The decision uses a phase distance of 1/4. This is a sufficient finite test. Page 7 uses increased accuracy to prove asymptotic equivalence. The normalization uses 120 terms of the convergent shell sum in [note 20](../measured/).
- `profile` takes comma-separated block sizes in demand, supply order. It evaluates the Gibbs law and its two divergences at one weight, then bounds the asymptotic rate using the curvature estimate on page 12. Increase `--steps` for a finer mesh.
- `triangle` uses integer cubes to decide the exact threshold for equal wires. `extract` accepts one or more blocks in the order `g,a,b,c` of page 18. It uses conditional gradient steps on the site weights. Every iterate supplies an upper bound and a separate lower bound from a feasible common law. A nonzero interval can remain after the step limit.
- `crossing` checks whether the four-site entropy upper bound certifies failure of the one-copy test. An inconclusive bound gives no verdict about the actual entropy ordering.

All logarithms are natural. Numerical upper and lower estimates omit floating-point roundoff. The calculator alone cannot prove general conversion results. The standard-library checks use the adjacent [comparison](../comparison/) and [measured](../measured/) modules from the complete research archive. The calculator itself is standalone.

## Build the note

The vector figure is included. Regenerating it with `python3 wire_gap.py` requires ReportLab. The PDF uses pdfLaTeX.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-entropy.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-entropy.tex
```
