# Letter to the Editor

**To:** The Editors, Nature Machine Intelligence
**Re:** Submission of "Identifiability Without Gaussianity: Symbolic World Models and Near-Infinite Temporal Consistency"
**Authors:** Seth Dobrin and Łukasz Chmiel, ARYA Labs, PBC

Dear Editors,

We submit for your consideration the manuscript "Identifiability Without Gaussianity: Symbolic World Models and Near-Infinite Temporal Consistency." We believe it is well suited to Nature Machine Intelligence given the journal's focus on foundational advances at the intersection of machine learning theory and real-world applicability.

**The problem.** The recent result of Klindt, LeCun, and Balestriero (arXiv:2605.26379, 2026) establishes a fundamental identifiability limit for Joint-Embedding Predictive Architectures: linear recovery of the world's true latent variables is guaranteed if and only if the world's latent dynamics follow a Gaussian, stationary process. The vast majority of physical systems of scientific and engineering interest do not satisfy this condition. The consequence for long-horizon simulation, the core task of a World Model, has not been formally characterized.

**Our contribution.** This paper provides that characterization: a complete theoretical account of temporal consistency across all three World Model paradigms (pixel-space, latent-space, and transformer). We prove five theorems, two propositions, and two corollaries. The central results are:

1. A Physics-Grounded Symbolic Architecture (PGSA) achieves exact identifiability for any latent distribution, without a Gaussianity assumption.
2. The accumulated error of a PGSA is bounded by machine precision and the system's Lipschitz constant alone, yielding a near-infinite simulation horizon for any non-chaotic physical system.
3. Any statistical World Model trained via spectral alignment on a non-Gaussian world has a finite temporal consistency horizon, regardless of model capacity or training data volume. Transformer world models with statistically aligned latents fall under the same ceiling: attention enlarges the constant in the horizon but cannot remove it.
4. As the symbolic Atom Registry grows, the residual error shrinks monotonically and without retraining.

The algebraic cores of four of these theorems are machine-checked in Lean 4 with Mathlib4 v4.31.0, with zero `sorry` placeholders; the Klindt et al. converse is recorded as an external premise.

**The measurements.** The theory is grounded in three measurement sets, all reproducible from the package accompanying the submission. First, we measure linear identifiability directly on the closed-form population-optimal isotropic-Gaussian representation, with no encoder trained: identifiability is exactly 1 at the Gaussian and degrades with non-Gaussianity, reproducing the Klindt et al. identifiability law and giving an upper bound on any trained Gaussian-prior encoder. Second, deterministic RK45 integrations of seven physical systems, from the simple harmonic oscillator to the Lorenz attractor, supply the non-Gaussianity and Lyapunov measurements that instantiate the temporal horizons. Third, the governing physics of four engineering systems (magnetostatic, modal, structural, and thermal) was solved by finite elements on our production solver stack (CalculiX, Elmer) and reproduces the closed-form fields within finite-element tolerance.

**Why now, and why Nature Machine Intelligence.** The field is at an inflection point. Transformer-based world models (Cosmos, Genie, Sora, Dreamer) are being proposed as foundations for autonomous systems in robotics, scientific simulation, and autonomous vehicles. The question of whether these architectures can serve as reliable long-horizon simulators, rather than only perceptual predictors, is urgent and unresolved. Our results provide the first formal framework for answering it, grounded in the identifiability theory the community has recently developed.

The paper is self-contained at approximately 3,500 words in the main text, with proofs and measurement methodology in the Methods section and a machine-verified Lean 4 artifact available in a public repository.

We have no conflicts of interest to declare. The manuscript has not been submitted elsewhere.

We would be grateful for the opportunity to have this work considered by Nature Machine Intelligence.

Yours sincerely,

**Seth Dobrin**, CEO & AI Engineer, ARYA Labs, PBC, seth@aryalabs.io
**Łukasz Chmiel**, CTO, ARYA Labs, PBC, lukasz@aryalabs.io

June 2026
