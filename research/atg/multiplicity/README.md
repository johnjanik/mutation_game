# Can the representation count the states?

[Read the 16-page note](atg-multiplicity.pdf) or download [What does the winding miss?](ground-windows.html) and open it locally. The experiment runs offline.

## Result

In the calibrated [contrast family](../correlations/), compress the projection onto absolute energy 1/2 to a real interval and one finite-adèle coset of exact denominator B. Count eigenvalues above 1/8 and sum over the unit residues to get N(B). Dividing by four times the number of subsets of primes of B gives the total number of sectors whose conductor divides B. Möbius inversion recovers the number at each conductor. The proof on pages 4–9 includes the Haar embedding and all eight symmetry copies.

For the [diagonal operator](../diagonal/) this recovers a single pair at each odd prime and a single pair at conductor 4. With the one-prime windings and the usual division factors, [saturation](../leibniz/) then gives the least-height correlations. The class of lifts already specifies the two-state form of each marked bit. The calculation determines the number of copies, including those which cancel in the index.

The same represented actions, spectrum, matrix commutator norms and odd K-homology class permit extra pairs. Pages 12–15 give counterexamples, distinguish actual multiplicity from multiplicity after cancellation and prove stability under compact differences of the ground projections with position fixed.

## Experiments

- At 5, compare **Diagonal** and **Opposite**. Adding oppositely oriented copies changes the count from 8 to 24. The winding at 1 stays 4.
- At 15, compare **Balanced** and **Aligned**. These have the same absolute operator and the same one-prime windings. The populations at residue 1 change from (10, 4) to (6, 8). Their difference changes from 6 to −2.
- At 105, compare **Diagonal** and **Triple**. The new sector contributes 32 bands. All proper divisors of 105 miss it.
- At 1, compare **Diagonal** and **Neutral**. Only the neutral case has a sector with empty mark.

## Reproduction

The [calculator](multiplicity.py) and [arithmetic checks](check_multiplicity.py) use Python 3.10 or later and the standard library. The checks compare directly enumerated labels with the denominator formula. They also compare window signs with the earlier contrast and product-rule calculators when present.

~~~sh
python3 multiplicity.py
python3 multiplicity.py 15 --table
python3 multiplicity.py 5 --model cancel --table
python3 multiplicity.py 15 --model balanced
python3 multiplicity.py 15 --model aligned
python3 multiplicity.py 105 --model triple
python3 check_multiplicity.py
~~~

Run [windows.py](windows.py) with NumPy and ReportLab to check the real-variable quadrature and regenerate the included vector figure. Run [check_windows.py](check_windows.py) with Python Playwright and Chromium to test the interactive tables. The finite calculations illustrate the analytic estimates. They do not simulate the whole infinite-dimensional operator.

Build the [source](atg-multiplicity.tex) from this directory with pdfLaTeX twice.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-multiplicity.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-multiplicity.tex
~~~
