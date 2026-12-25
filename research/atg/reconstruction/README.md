# Can local windings rebuild ground space?

[Read the 24-page note](atg-reconstruction.pdf) or inspect its [source](atg-reconstruction.tex).

## Main result

Integer winding indices cannot force the reverse comparison. In the [calibrated contrast family](../correlations/), one actual compact phase commutator on the represented Hilbert space determines both signed ground projections. Take the Cayley winding over the finite coset \(1/3+\widehat{\mathbb Z}\). The same reconstruction works over \(2/5+\widehat{\mathbb Z}\), where the diagonal operator has index zero.

The inverse uses the represented position algebra, stabilized Fourier symmetry and the specified Haar insertion and energy rules. No multiplicity coordinates, sector list or mixed-prime winding measurements are given. The operator data are stronger than the integer indices. Changing the energy rule as in the [profile examples](../profiles/) can change the ground projection with the entire phase fixed.

| Pages | Result |
| --- | --- |
| 1–3 | Three obstructions to reconstruction from weaker information |
| 4–10 | Recover local lines, their relative phases and the Fourier overlap |
| 11–15 | Use rational dilation to read ordinary prime flips and build the inverse on the finite ground windows of the [diagonal model](../diagonal/) |
| 16–20 | Recover the ground projection of an unknown calibrated family member from one local operator, including all auxiliary ground states |
| 21–23 | Test for extra sectors by a weighted sum of singular values and show the lack of a uniform precision margin |
| 24 | Interpretation and sources |

The reverse comparison holds for the diagonal model. An added opposite pair can preserve every index and violate that comparison. The local operator detects the extra sectors. Admitting the data of the phase commutator does not require any minimality postulate.

## Reproduction

The [calculator](reconstruction.py) uses the standard library with Python 3.10 or later. It starts from the local lines proved in the note and tracks the discrete part of the isometry. A sign in its final column is the product of normalized flip signs in the displayed basis. The adjacent winding column records the signed count.

~~~sh
python3 reconstruction.py 15 --residue 11 --bounds
python3 reconstruction.py 105 --details
python3 check_reconstruction.py
~~~

At denominator 15 the reference and reconstructed spaces each have dimension 32. Residue 11 receives two positive directions and four negative ones, with index −2. The sum of absolute indices over all residues is 24.

The [finite checks](check_reconstruction.py) cover Fourier overlap in a self-dual finite group, packet bounds, the first resolution labels, Clifford permutation signs, and 45,072 routes at 1,005 denominators. When the [profile calculator](../profiles/profiles.py) is present, every table is compared with its independent enumeration.

The optional [matrix checks](check_inverse.py) use NumPy. Two finite Fourier models with random unitary changes of multiplicity basis test the input space intersection and inversion of the measured column. A separate model checks both auxiliary signs. The finite examples do not establish the infinite-dimensional statements.

~~~sh
python3 check_inverse.py
~~~

The [vector figure](routes.pdf) is included. To redraw it run [routes.py](routes.py) with ReportLab installed. Compile the note with pdfLaTeX twice.

~~~sh
pdflatex -interaction=nonstopmode -halt-on-error atg-reconstruction.tex
pdflatex -interaction=nonstopmode -halt-on-error atg-reconstruction.tex
~~~
