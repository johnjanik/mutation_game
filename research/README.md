# Adelic ATG

**What can we learn about an arithmetic space by measuring it one prime at a time?**

[Arithmetic Tensor Geometry](https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026) (ATG) asks when many copies of one tensor can be converted into another by local linear maps with controlled arithmetic cost and approximation error. Each local map acts at one specified tensor site.

**Adelic ATG** uses that comparison to study the noncommutative geometry of the **adèle class space**. Our goal is to determine which distances, spectra and relations between primes follow from arithmetic alone. When several models fit the same data, we look for a measurement that distinguishes them.

[Guide to all 28 research notes](atg/README.md) · [Run the first experiment](#a-three-prime-experiment) · [Current research question](#the-open-question)

## A three-prime experiment

Two Dirac operators in [Note 7](atg/correlations/atg-correlations.pdf) have the same spectrum, including multiplicities, and give the same distances between points. To probe their topology, choose a residue class and pair a loop supported over it with each operator. The resulting integer is a *winding index*. The two operators agree on **every such test involving one or two primes**.

Now test the residue 1 modulo 105. This asks for 1 at **3, 5 and 7 simultaneously**. The first operator gives **6** and the second gives **10**.

The extra term is four times a product of three factors. Each factor is +1 at residue 1, −1 at residue −1 and zero elsewhere. Summing over any one coordinate cancels the term. No increase in the precision of the other two can reveal it.

Run the two calculations from the repository root with Python 3.10 or later. They use only the standard library.

```sh
python3 atg/correlations/correlations.py 105 1
python3 atg/correlations/correlations.py 105 1 \
  --contrast 3 1 -1 --contrast 5 1 -1 --contrast 7 1 -1
```

You can also open the [interactive table](atg/correlations/prime-correlations.html) locally. Choose **3 × 5 × 7**, add one extra copy, check **Show change only**, then select **Sum all six** at 7. The entire table becomes zero.

## From Dynkin mutations to adèles

[Wildberger’s mutation game](https://doi.org/10.1142/S1005386720000061) led us to ask how far a reflection moves a weight. In the [seven-dimensional representation of split G₂](atg/atg-lie.pdf), the integers controlling a mutation give the exponents of a diagonal matrix. For the long coroot, shifting the exponents to start at zero gives $M(x)=\operatorname{diag}(I_2,xI_3,x^2I_2)$. We can now compute the cost of the same matrix over the reals and at each prime.

An adèle collects a real coordinate and a $p$-adic coordinate for each prime, integral at almost every prime. The adèle class space identifies points related by multiplication by a nonzero rational. The identity $M(qx)=M(q)M(x)$ lets us track this scaling even when some coordinates vanish. We keep the arrows $x\mapsto qx$ through the crossed product

$$
C_0(\mathbb A_{\mathbb Q})\rtimes_r\mathbb Q^\times.
$$

Here $q$ acts at every prime at once. On this algebra we build operators that measure differences in the adèle coordinates themselves, even between points on the same rational orbit. We call this the *transverse distance*.

```mermaid
flowchart TD
    G["Dynkin mutations<br/>Seven weights of G₂"]
    T["Tensor comparison<br/>Local arithmetic costs"]
    G --> A["Adèle class space<br/>Rational dilations"]
    T --> A
    A --> S["Spectral geometry<br/>Distance and winding"]
    A --> M["Measured geometry<br/>Trace and modular time"]
    S --> W["Joint winding indices<br/>Can pairs miss a signal?"]
    M --> R["Relative entropy<br/>What survives averaging?"]
    W --> P["Locality across primes<br/>Test the full reversible map"]
    R --> P
    classDef focus fill:#e2f4ef,stroke:#117367,color:#0d423d
    classDef source fill:#f1f5fb,stroke:#68829c,color:#19344d
    classDef question fill:#fff4e9,stroke:#b36138,color:#6c3215
    class G,T,S,M source
    class A,P focus
    class W,R question
```

## Research goals and reading paths

| Notes | Goal | Where to start |
| --- | --- | --- |
| 1–6 | Recover a transverse distance that sees changes in local units. Construct a Fourier self-dual Dirac operator after stabilization. Test its orientation under real reflection and its winding index away from zero. | [Seven weights of G₂](atg/atg-lie.pdf) · [Transverse distance](atg/transverse/atg-transverse.pdf) · [Rational orientation](atg/diagonal/atg-diagonal.pdf) |
| 7–15 | Determine how much joint winding, ground-state multiplicity and spectral growth the local data fix. | [Prime correlations](atg/correlations/README.md) · [Ground spaces](atg/reconstruction/README.md) · [Energy calibration](atg/calibration/README.md) |
| 16–18 | Relate the marked Bost–Connes system to the adelic K-homology class. Identify the extra operator data needed to recover the metric and energy levels. | [Connes–Thom comparison](atg/thom/README.md) · [Unbounded Kasparov product](atg/unbounded/README.md) |
| 19–20 | Equip a finite corner of the Haar crossed product with a trace that measures dimension and a faithful arithmetic state that determines Tomita–Takesaki modular time. | [The type II₁ factor](atg/modular/README.md) · [Measured distance](atg/measured/README.md) |
| 21–24 | Use relative entropy to test tensor comparison and determine which information a conditional expectation preserves. | [Entropy tests](atg/entropy/README.md) · [Modular sufficiency](atg/sufficiency/README.md) |
| 25–28 | Determine when averaging preserves the original residue information and the rings generated by Haar probabilities. Test locality before and after averaging. | [Residue fields](atg/residues/README.md) · [Haar probabilities](atg/haar/README.md) · [Arithmetic dilation](atg/dilation/README.md) |

## How to apply the framework

- **Compare arithmetic transformations.** For a reduced positive rational $q=a/b$, compare modular speed $|\log q|$ with arithmetic height $\log\max(a,b)$. The shift $101/100$ has speed about 0.010 and height about 4.615. The [measured geometry calculator](atg/measured/measured.html) shows which primes contribute to the discrepancy.
- **Distinguish observables with equal indices.** In the [marked Bost–Connes model](atg/thermal/README.md), the winding over 1 modulo 15 and the winding over 1 modulo 105 both give 6. Their signed heat traces distinguish them at every positive inverse temperature $\beta$. One contains the term $15^{-\beta}$ where the other contains $7^{-\beta}$.
- **Detect hidden dependence.** In the [sign experiment](atg/sufficiency/sufficiency.html), compare three independent signs with signs whose product must be positive. Every pair has the same distribution in both models. The joint relative entropy detects one bit of dependence. Here the observations are probabilities, while the winding experiment uses signed integers.
- **Test a reversible algorithm.** Keep the random input visible, change one prime’s digits and record which other outputs change. The [dilation experiment](atg/dilation/dilation.html) uses these finite tests to compute metric distortion. It also shows how two individually attainable bounds can compete for the same random digit.
- **Extend the Lie group calculation.** For another representation, choose a coroot and compute the distribution of its weights. Test whether the second variation of the local tensor cost recovers the invariant metric, as it does for the [split G₂ example](atg/atg-lie.pdf). Extending compatible prices across different flats remains open.

## The open question

ATG takes the tensor sites as given. What would justify treating each prime as a separate site, even for the variables hidden by averaging?

An average can pass ordinary ATG comparison while its implementation draws randomness from another prime. For example, a fair sign at three sends 1 to either 1 or −1 with equal probability. A continuous exact implementation using finitely many independent adelic Haar samples must read the coordinate at two. Finite observations at odd primes alone give probabilities with odd denominators.

[Note 28](atg/dilation/atg-dilation.pdf) gives a stronger test. For a fixed reversible transverse isometry, pair each prime’s inputs and outputs, including the auxiliary variables. Ask whether ATG can produce the map’s graph from the identity graph at arbitrarily fine resolutions. This holds exactly when each prime’s output depends only on its own input. In that case the map preserves the transverse distance under every integer dilation.

**Can the trace, arithmetic state and modular inclusions on repeated copies single out this full graph comparison without an additional axiom?**

## Working with the notes

The [series index](atg/README.md) links the manuscripts, LaTeX sources, calculators and finite checks. Open the HTML experiments locally in a browser. Individual note directories list dependencies and build commands. The programs check finite examples and identities. The general arguments in the notes have not been independently peer reviewed.
