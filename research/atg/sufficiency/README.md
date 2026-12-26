# Modular sufficiency and prime independence

[Research note 24](atg-sufficiency.pdf) · [Interactive experiments](sufficiency.html) · [Python calculator](sufficiency.py)

This note works in the measured adelic window of [notes 19](../modular/) and [20](../measured/). An arithmetic conditional expectation preserves the trace and the arithmetic state and fixes every canonical rational arrow. It averages unit multipliers over a closed subgroup H by [note 23](../selection/). Independence means that H is the product P of its local projections.

## Which information must survive?

- **Only the reference pair and arrows.** The common fixed algebra under all unit multipliers is the smallest sufficient algebra. Shared and independent signs both preserve these data.
- **The one-prime output states as well.** The unique smallest sufficient algebra is the fixed algebra of P. Its expectation E satisfies EF = FE = E for every arithmetic expectation F with these same one-prime outputs. A correlated F can be sufficient while retaining additional information.
- **The original residue 1 at each odd prime.** For the first shell, losing strictly less than one bit on each comparison with the full shell already forces independence. The local groups then have pairwise coprime finite orders. This uses idempotence. It does not hold for arbitrary channels.

## Guide to the proofs

- Pages 2–5 describe the intermediate algebras and the unit directions.
- Pages 6–11 prove the minimum theorem among arbitrary von Neumann subalgebras, for any list of moduli. Two relative-entropy equalities suffice, using one explicit faithful perturbation in addition to the trace and state.
- Pages 12–18 identify the worst possible entropy loss with the logarithm of the index of H in P. A single arithmetic experiment gives a different, weighted loss. The examples distinguish pairwise observations from joint laws.
- Pages 19–23 characterize uniqueness for fixed local groups, prove the first-residue theorem and bound its scope, including the case of exact dyadic matrices.
- Page 24 gives an entropy minimization principle and distinguishes full local states from their numerical prices. Two different 2-adic groups can have the same single-residue prices at every precision.
- Pages 25–27 show that the local expectations commute even for correlated multipliers. One fixed probe has additive relative entropy across a partition precisely when the local algebras together suffice for the joint algebra. This detects independence across the blocks of that partition.
- Page 28 lists program commands and references. These results use the chosen experiments. They do not derive a requirement that every ATG morphism preserve them.

## Reproduce the examples

Open `sufficiency.html` locally. The interactive experiments run offline. The calculator and finite checks use Python 3.10 or newer and the standard library.

```sh
python3 sufficiency.py signs shared 3 5
python3 sufficiency.py signs independent 3 5
python3 sufficiency.py signs parity 3 5 7
python3 sufficiency.py signs shared 4 7
python3 sufficiency.py group 91 16
python3 sufficiency.py group 225 31
python3 sufficiency.py group 8 3
python3 sufficiency.py group 8 7
python3 sufficiency.py shells 15 --limit 80
python3 check_sufficiency.py
```

The `signs` command takes powers of distinct primes at which both signs are visible. Enter 4 or a higher power for the place 2. Only the listed places carry signs. To marginalize a parity law, use the visibility controls in the interactive example. The `group` command takes a modulus and one or more unit generators. It averages over the whole generated group. Use `shells` for a one-bit defect present exactly at multiples of the first detecting modulus. Its truncation estimates use numerical logarithms without directed rounding.

The checks enumerate 667 subgroups across 48 moduli and compare subgroup containment with invariance of every recorded event. They also test recovery costs, dyadic entries, first-residue sufficiency, the two 2-adic calibrations, parity laws, commuting squares and entropy additivity over partitions. These are finite checks of the formulas. The operator-algebraic arguments are in the note.

## Build the PDF

The vector figure is included. Regenerate it with `python3 cosets.py` if ReportLab is installed.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-sufficiency.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-sufficiency.tex
```
