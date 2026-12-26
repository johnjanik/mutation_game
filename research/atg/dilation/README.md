# Tensor comparison and arithmetic dilation

[Research note 28](atg-dilation.pdf) · [Interactive experiments](dilation.html) · [Python calculator](dilation.py)

Does ordinary ATG comparison force a single reversible implementation with sublinear Lipschitz growth under arithmetic dilation? No. The sign at three in [note 27](../haar/) has an exact dyadic restriction with both errors zero. Every exact implementation by a transverse isometry with finitely many original Haar seeds has Lipschitz constant at least max{1, (1 + (n+1) log 2)/(1 + log 3)} at dilation 2ⁿ. The same parity control attains equality for all n.

The growth test uses the Lipschitz constant divided by the arithmetic height n log q. Taking the logarithm of the constant would make the test automatic.

## Results

- Pages 2–4 distinguish the observed average, the joint permutation and its graph with input and output paired at each prime. Only the last placement detects the control across primes.
- Pages 5–8 reconstruct every dilated Lipschitz constant from two-site comparisons. Sublinear growth at every prime for a fixed isometry is equivalent to domination of its graph by the identity graph at separate prime sites at arbitrarily fine levels. It implies preservation of all the dilated distances. Imposing this comparison is an extra hypothesis.
- Pages 9–10 give the minimum simulation error with any number of seeds and signs under a fixed Lipschitz bound. At a positive exponent below the threshold, one sign and one seed have error at least 1/6.
- Pages 11–13 solve the simultaneous inequalities for closed unit groups. A condition on finite image orders is necessary and sufficient for one isometry to meet the bounds. A single implementation can attain all prime-power optima.
- Page 14 shows that independent signs at five and seven need two seeds to meet the two individual one-seed optima for dilation by two and by ten simultaneously.
- Page 15 gives experiments and primary sources.

## Reproduce the examples

Open `dilation.html` locally. It runs offline. The calculator and tests use Python 3.10 or later with the standard library.

```sh
python3 dilation.py sign 8
python3 dilation.py error 1 1
python3 dilation.py error 6 4
python3 dilation.py rank 10 2 1
python3 dilation.py signs 1 2 5 7
python3 dilation.py signs 1 10 5 7
python3 dilation.py signs 2 10 5 7
python3 check_dilation.py
```

- `sign n` takes the exponent of two and reports the sharp lower bound and limiting ratio.
- `error r k` uses r independent signs and k total seeds. The two exact fractions in (7) refer to the cases below and at or above the threshold.
- `rank r A c` takes the tensor power, exponent bounding the entries of the restricted matrix and accuracy rate. It gives the finite lower bound in (3).
- `signs k a p ...` uses k seeds, integer dilation a and independent sign changes at distinct odd primes. The assignment lists the seed and digit numbers starting at one. For this family only the binary digits need scheduling. Each prime receives a deadline given by the latest digit consistent with all bounds. Ordering by deadline and filling k positions per digit implements (9). The code searches the finite set of possible constants using floating-point natural logarithms, so near ties should be checked at higher precision.

The tests compare pairwise distances with the tensor tests on all 4,608 isometries modulo 12 at ten dilations. They also check count allocations, rank estimates, finite groups and schedules for independent signs. These checks cover finite cases. The general proofs have not been independently peer reviewed.

## Build the PDF

The vector illustration is included. To regenerate it run `python3 choices.py` with ReportLab installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-dilation.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-dilation.tex
```
