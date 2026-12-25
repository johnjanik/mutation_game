# ATG and the Bekenstein bound

[Read note 15](atg-bekenstein.pdf) · [LaTeX source](atg-bekenstein.tex) · [Calculator](bekenstein.py) · [Spectral growth](../growth/) · [Research series](../README.md)

The Bekenstein bound scales with total energy times radius. At a Schwarzschild horizon, the Bekenstein–Hawking area law gives 4π/ln 2 bits per squared Planck energy. The coefficient in note 14 is in squared ATG energy units. Comparing the two requires a physical energy scale and a choice of what the arithmetic labels represent.

Matching the leading coefficients gives a physical slope of about 0.332141 Planck energies. It leaves the dimensionless slope and the size of an ATG energy unit separately undetermined. The affine and graded spectra have the same leading coefficient but different finite area increments. The two-bit limit comes from the one-flip label and the chosen arithmetic resolution.

## Reproduce the comparisons

Run these commands in this directory with Python 3.10 or later. The calculator and checks use only the standard library.

~~~sh
python3 bekenstein.py
python3 bekenstein.py --unit 1
python3 bekenstein.py --slope 1/2097152 --level 4
python3 bekenstein.py --unit 1 --chi 1000000000000
python3 check_bekenstein.py
~~~

- `--unit` specifies the physical energy of one ATG unit as a multiple of the ordinary Planck energy. Omitting it fits the leading coefficient.
- `--chi` is the ratio of physical radius to Schwarzschild radius. The default 1 uses the black hole entropy formula. Applying the weak-gravity bound requires a ratio much larger than one.
- `--level` ranges from 1 to 10 for exact enumeration of the maximal one-flip rank.
- `--slope` sets the positive affine slope. The default is 2⁻²⁰. Numerical conversions do not establish that a proposed slope preserves the ATG metric.

The calculation uses the 2022 CODATA central value for Newton’s constant. The paper links to the physical references. The energy scale is conditional and carries no claim that the adelic space describes a black hole.

## Rebuild the note

The vector figure is included. Redraw it with `python3 crossover.py` using ReportLab if needed.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-bekenstein.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-bekenstein.tex
~~~
