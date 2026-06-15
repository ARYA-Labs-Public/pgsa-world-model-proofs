# Identifiability Without Gaussianity

Symbolic World Models and Near-Infinite Temporal Consistency.

This repository holds the manuscript sources, figures, measurement code, trajectory data, and Lean 4 proofs for the paper. The paper shows that the isotropic-Gaussian objective behind modern latent predictive world models (the LeJEPA optimum) is identifiable only when the latent distribution is Gaussian, that the resulting representation bias compounds over a rollout, and that symbolic inversion on a causal basis recovers the latent state exactly. It proves a temporal-consistency ceiling that is near-infinite for smooth dynamics and finite at about 31 Lyapunov times for chaotic systems, and it verifies the core theorems in Lean 4.

**Authors:** Seth Dobrin and Łukasz Chmiel, ARYA Labs PBC.

**Paper:** arXiv:2606.12471 (https://arxiv.org/abs/2606.12471). The Nature Machine Intelligence version is under review; the JMLR-format version is included here.

## Repository layout

    manuscript/
      pgsa_nature_final_measured.tex      Nature MI manuscript source
      pgsa_nature_final_measured.pdf      compiled manuscript
      cover_letter/                       editor cover letter (tex, pdf, md)
      jmlr/                               JMLR-format build and section drop-ins
    figures/                              the eight figures the manuscripts include
    artifacts_fixed/                      seven trajectory datasets (.npz) + metadata.json + generator
    identifiability_results.json          measured linear-identifiability results (Table 3)
    solver_validation/                    finite-element validation of the four engineering systems
    proofs/lean/                          Lean 4 formalization of the core theorems
    *.py                                  figure and measurement scripts (run from the repo root)

## Reproduce the figures

Run from the repository root. The scripts read `./artifacts_fixed` and write `./figures`.

    pip install numpy scipy matplotlib
    python3 figs_data.py             # fig2, fig3, fig5, fig6 from artifacts_fixed/metadata.json
    python3 exp_identifiability.py   # fig_identifiability_measured + identifiability_results.json
    python3 fig_recovery_grid_gen.py # fig_recovery_grid (measured recovery, JMLR Figure 2)
    python3 fig1_gen.py              # fig1_lejepa_comparison (schematic)
    python3 qo_chart_paper.py        # fig4_four_paradigm_qo (reads solver_validation/BATCH_SUMMARY.json)

To regenerate the seven trajectories (deterministic RK45 integrations):

    cd artifacts_fixed && python3 save_sim_artifacts_corrected.py

## Formal verification

`proofs/lean/pgsa_theorems_complete.lean` formalizes the core theorems. Verified with Lean 4.31.0-rc1 and Mathlib v4.31.0, zero errors and zero `sorry` in the proof terms. See `proofs/lean/Lean4_Verification_Report.md`.

    cd proofs/lean && lake update && lake build

## Notes on reproduction

The manuscripts compile with `pdflatex` run twice. `lmodern` and `microtype` are commented out in the preamble for portability; re-enable them if your TeX installation has them. A few scripts had absolute working paths from the build environment; those now point at the repository-relative `figures/`, `artifacts_fixed/`, and `solver_validation/` locations.

## Citation

    @article{dobrin2026identifiability,
      title         = {Identifiability Without Gaussianity: Symbolic World Models and Near-Infinite Temporal Consistency},
      author        = {Dobrin, Seth and Chmiel, {\L}ukasz},
      year          = {2026},
      eprint        = {2606.12471},
      archivePrefix = {arXiv},
      primaryClass  = {stat.ML},
      url           = {https://arxiv.org/abs/2606.12471}
    }

## License

The license is being finalized. The intended split is CC BY 4.0 for the manuscript, figures, and data, and a permissive code license (MIT or Apache 2.0) for the scripts. A LICENSE file will accompany the first public release.

## Contact

seth@aryalabs.io
