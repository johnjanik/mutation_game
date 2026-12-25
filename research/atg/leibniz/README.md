# Does the product rule select the index?

[Read the 14-page note](atg-leibniz.pdf) or download [Which prime detects the change?](winding-lab.html) and open it locally. The experiment is standalone and uses no external assets.

## Main result

The [diagonal operator](../diagonal/) has fixed ordinary division factors and one marked prime in each index sector. With one even and one odd state at the marked prime, the one-prime index forces the two diagonal labels. Its pairing therefore achieves the [minimum height](../correlations/) and [rank-two diagonal completion](../comparison/) at every pair.

For general integral local coefficients in the same first derivative, the unobserved part at a single prime is an even signed vector of total zero. Its translates determine exactly how it enters each pair. The simultaneous minimum is equivalent to oddness of every marked coefficient under local negation. Pages 7–8 separate that condition from the Clifford sign rule. The operator realizations use the analytic construction of the earlier notes.

## Experiments

- **Marked at 5** with one copy changes 6 to 2 at modulus 15 while keeping the ordinary factors fixed. The full pair table at 55 is unchanged.
- **Marked at 13** changes 6 to 8 at modulus 663. All three pairs among 3, 13 and 17 miss it. The extra partner 5 detects it at modulus 65.
- **Ordinary at 5** retains the original marked signs but changes the division factor. The value at modulus 15 changes from 6 to 8.

The table varies the residue at the selected prime and fixes the other residues at 1. The change count covers the full joint table.

## Reproduction

Use Python 3.10 or later for the [calculator](leibniz.py) and [arithmetic checks](check_leibniz.py). They use the standard library. The parameter after the modulus names the example. The optional signed integer amount scales the displayed correction.

```sh
python3 leibniz.py
python3 leibniz.py index 15 five --amount 1 --table
python3 leibniz.py index 15 ordinary --amount 1 --table
python3 leibniz.py index 663 thirteen
python3 leibniz.py orbits 13 3 17
python3 leibniz.py orbits 13 3 17 5
python3 leibniz.py recover 13 thirteen
python3 check_leibniz.py
```

The recovery command assumes fixed ordinary factors. It reads pair indices and uses the group average on page 9. The checks compare the signed recurrence with direct expansion, test proper reductions, enumerate two-state coefficients, verify the pair and higher-order formulas and compare to the sibling calculators when available. Run `python3 check_lab.py` with Python Playwright and Chromium installed for the optional browser tests.

The [source](atg-leibniz.tex) includes a prebuilt vector figure. Run `python3 local.py` with ReportLab to redraw it. Build with pdfLaTeX twice.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-leibniz.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-leibniz.tex
```
