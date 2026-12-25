# An explicit self-dual spectrum

[Read the 20-page note](atg-spectrum.pdf) or open its [LaTeX source](atg-spectrum.tex). This continues [An index away from zero](../reflection/atg-reflection.pdf) and uses the ATG distance of [Transverse distance on adèle classes](../transverse/atg-transverse.pdf).

The construction replaces the previous existence argument for a Fredholm representative with explicit Clifford matrices, a real Fourier multiplier and an isometry into Haar space. The operator commutes with stabilized additive Fourier duality, changes sign under real reflection and gives the exact ATG distance on point states. Its pairing with the winding over the units congruent to 1 modulo 3 is 4. This test survives removing zero.

The price of one prime determines its relative squared contribution under the Clifford rule of page 3. The unit, distinguished prime, orientation, growth sequence and numerical scales are choices. An index preserved up to sign by an open subgroup of the finite units must vanish on the punctured ideal. This is an obstruction to canonicity from the comparison costs alone.

The spectrum is pure point. The index levels are ±√m / 2²⁰ with infinite multiplicity. The metric levels and their multiplicities are on pages 15–16. The resolvent is locally compact. There is no finite global heat trace. The equality of distances concerns point states. The full Lipschitz seminorm is recovered on every translate of the prescribed window, with no such uniform equality claimed for arbitrary support.

## Calculator

Use Python 3.10 or later. The calculator requires only the standard library.

```sh
python3 spectrum.py
python3 spectrum.py seed 12/5 19
python3 spectrum.py cylinder 3 1
python3 spectrum.py cylinder 9 4
python3 spectrum.py metric 2 1 0 1 1 1 --count
```

| Command | Arguments | Result |
| --- | --- | --- |
| seed | Positive rational n, real frequency as a rational | Exact squared level and decimal squared coefficients of the active flips |
| cylinder | Modulus and one or more residues | Signed divisor sums and combined index |
| metric | i, r, real displacement, finite displacement, j, branch e | Exact energy and its possible coincidence with an infinite-multiplicity level |

The optional count flag enumerates geometric coincidences and reports the multiplicity per sign as a sum of the rank increments d_j from page 15. The enumeration grows exponentially with the height budget. Start with small examples. The final command above gives ±(24577/8192 + log 2) and 8 d_1 per sign.

## Reading guide

| Pages | Topic |
| --- | --- |
| 1–4 | The question, price rule, explicit label action and squared operator |
| 5–7 | Commutator estimates and the signed sum over divisors |
| 8–12 | The isometry through adelic balls and the level-preserving lift |
| 13–15 | Fourier symmetry, point distances and both families of levels |
| 16–18 | Coincidences of levels and the finite-unit symmetry obstruction |
| 19–20 | Calculator examples, choices and sources |

## Verification

Run the finite checks with NumPy installed. To regenerate the included vector figure, run cancellation.py with ReportLab. Only the TeX file and the included figure are needed to build the note.

```sh
python3 check_spectrum.py
pdflatex -interaction=nonstopmode -halt-on-error atg-spectrum.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-spectrum.tex
```

The checks cover the block identities, 666 residue cylinders at three refinements, a finite analogue of the Fourier estimate, copy weights, level compatibility, translated pairs and multiplicities. The analytic index and the general obstructions depend on the proofs in the research notes. The proposals have not been independently peer reviewed.
