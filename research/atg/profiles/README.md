# Does ATG force the least ground profile?

[Read the 16-page note](atg-profiles.pdf) or download the [interactive comparison](profile-lab.html) and open it locally. The experiment runs offline.

## Results

Represent each detected direction from the [ground windows](../multiplicity/) by a shared label in a two-site identity tensor. In the calibrated [contrast family](../correlations/), the one-prime winding data and ordinary division bits determine a reference size. The diagonal operator attains it at every denominator. Pages 4–6 prove the lower comparison including both arithmetic errors. Requiring the reverse comparison would impose minimality. An opposite pair at 5 obeys the same arithmetic inequalities but violates the reverse comparison.

If admissibility preserves the geometric conditions listed on page 2 and allows energy assignments to change, even the lower bound can fail. Moving selected bands one energy level up changes the measured profile while preserving the transverse point metric, spectrum, phase and primitive crossings. With all original winding indices and both measurement identities fixed, the sum of absolute winding indices is the attainable least total at every denominator. The geometric conditions alone allow nonempty ground spaces that the original thresholds miss entirely.

Pages 12–15 compare finite direct sums over denominators. The leading relative cost can lose the signal from a finite excess. The coefficient of the first correction, on the scale 1/log log X, detects every excess in the calibrated family.

## Experiments

| Model | Ground count at 15 | Index at 1 modulo 15 | Test |
| --- | ---: | ---: | --- |
| Diagonal | 32 | 6 | Original calibrated family |
| Opposite | 64 | 6 | Compare at 5 and vary the power to see the factor of three per copy |
| Trimmed | 24 | 6 | Check residues 4 and 11 at 15 |
| Narrow | 0 | 6 | Compare the signed window with the actual index |
| Split | 48 | 10 | At 55 the entire index table agrees with Diagonal while the count at residue 34 falls from six to two |

The first, second and fifth models retain the full calibrated construction. The third and fourth change the assignment of frequencies to energy levels. A negative or fractional result from formal divisor inversion indicates failure of the calibrated counting formula. A nonnegative integer on one modulus does not prove membership.

## Reproduction

The [calculator](profiles.py) and [arithmetic checks](check_profiles.py) use Python 3.10 or later and the standard library. When present, sibling calculators provide independent comparisons. The finite checks illustrate the analytic proofs.

~~~sh
python3 profiles.py
python3 profiles.py 5 --power 8
python3 profiles.py 15 --details
python3 profiles.py 55 --details
python3 profiles.py --cutoffs 10 100 1000 10000 1000000
python3 check_profiles.py
~~~

Run [check_lab.py](check_lab.py) with Python Playwright and Chromium to verify the interactive output. Run [bands.py](bands.py) with ReportLab to redraw the included figure. Build the [source](atg-profiles.tex) with pdfLaTeX twice.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-profiles.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-profiles.tex
~~~
