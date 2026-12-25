# Modular time and the adelic factor

[Read note 19](atg-modular.pdf) · [Interactive clock](clock.html) · [LaTeX source](atg-modular.tex) · [Calculator](modular.py) · [Tests](check_modular.py) · [Research series](../README.md)

## A state for time and a trace for the index

On the finite adèles the Jacobian of a positive rational dilation by $q$ is $1/q$. With the convention $\sigma_t=\operatorname{Ad}\Delta^{it}$, the state obtained by taking the identity coefficient and integrating against finite Haar measure gives $q^{-it}$ on this arrow. This is the negative of the usual Bost–Connes time parameter at inverse temperature one.

On the full adèles the product formula instead gives a trace on the type $\mathrm{II}_\infty$ Haar crossed product. The lifted time comes from the weight with density $1/|x_\infty|$. To obtain a state, take integral finite coordinates $y$, real coordinate $0<\lambda\le 1$ and the arithmetic cutoff

$$
-\log \lambda \le \inf_\ell (1+v_\ell(y_\ell))\log \ell .
$$

The projection of this set cuts out a hyperfinite type $\mathrm{II}_1$ factor. Both its Haar volume and the weight of the projection are finite. Normalizing the weight gives a faithful state with all positive rational frequencies. The state is unique given the action on the diagonal and the rational arrows on this corner. Other cutoffs and other densities are possible.

- **Pages 2–7** derive the modular group, identify the continuous core, and compute the cutoff by least common multiples. The full spatial flow commutes with the ATG operator and additive Fourier duality reverses time. The finite window itself breaks Fourier symmetry.
- **Pages 8–9** keep the continuous observables and marked isometries and extend the final scalars of the product to the finite factor. The normalized trace preserves the winding index 2. A coefficient projection of trace $a$ gives index $2a$. Directly replacing the observables by the factor loses the winding in ordinary $K_1$.
- **Pages 10–15** classify the intermediate split extensions for the specific Haar insertion and tensor coordinates of [note 18](../unbounded/atg-unbounded.pdf). The smallest compact ideal preserves every sector indexed by a mark and bit set. A local measurement at 2 recovers each band. Every partition into parts of a single parity supports the product and the modular action.
- **Pages 16–19** distinguish the modular clock from the marked energy. Demanding the marked square generate time forces logarithmic squared energy up to a constant. The calibrated product requires magnitudes within bounded error of the compressed levels. These requirements are incompatible. Arithmetic comparison allows a dyadic change at the first band with the entire final product fixed.
- **Page 20** recovers the von Mangoldt function from normalized shell probabilities or the corresponding measured winding indices. This uses the marked integer shifts and the specified window.

## Reproduce the examples

Open `clock.html` locally in a modern browser. It is self-contained. Select an integer from 1 to 16. The two hands show the modular phase and its Fourier conjugate. The bars compare the state and trace on the source and range. Select 7, 8, 9 and 10 to see jumps by 7, 2, 3 and 1.

Run the following from this directory with Python 3.10 or later.

```sh
python3 modular.py clock 2 --time 1
python3 modular.py band 3 10
python3 modular.py separate 3 5 1
python3 check_modular.py
```

The standalone calculator uses the standard library. The clock command accepts shifts 1 through 100. It uses 224 terms, exact rational Haar volumes and floating-point logarithms and phases. The browser uses 100 terms and floating-point volumes. Both compute the least common multiples with integers. Page 4 bounds the tails. The band command uses exact dyadic probabilities. The separation command finds an integer dilation distinguishing two marks.

The tests import sibling modules from `diagonal`, `thom` and `unbounded`. They check the finite calculations. The infinite-dimensional claims depend on the proofs in this note and the earlier notes, and have not been independently peer reviewed.

## Build

The included vector figure is sufficient to build the PDF. To redraw it, install ReportLab and run `python3 window.py`.

```sh
pdflatex -interaction=nonstopmode -halt-on-error atg-modular.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-modular.tex
```
