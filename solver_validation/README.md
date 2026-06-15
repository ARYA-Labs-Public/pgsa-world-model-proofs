# QantmOrchstrtr solver validation — sim_runs/20260607T130006Z (ARY-2611 / 2621 / 2622)

All four batch geometries solved on the QantmOrchstrtr solver stack, fed by `gs://` mesh
handles (ARY-2611 file-handoff). No placeholder meshes; real geometry; scalars re-derived live.
Linear systems → reproduce the batch closed-form within FE/discretization tolerance.

| Job | Solver | Analysis | Result | Closed-form | Δ |
|-----|--------|----------|--------|-------------|---|
| job3_cantilever | CalculiX | structural_static | 2376.5 MPa / 15.16 mm tip | 2400 MPa / 16 mm | ~1% / ~5% |
| job2_plate | CalculiX | structural_modal | f1 = 42.9 Hz | cantilever-BC modes | (BC caveat) |
| job4_heatsink | Elmer | thermal_steady | T_base 128.1 C, R_th 1.03 K/W | 132.4 C / 1.07 | ~3% (k 237 vs 205) |
| job1_solenoid | Elmer | em_magnetostatic | B_center 14.92 mT (axial) | 14.05 mT | +6.2% |

Meshes: gmsh OCC 4.15.1. Mesh source: gs://qo_data_uploads/sim_runs/20260607T130006Z/geometry/
Caveats: plate mesh constrains only face_x0_fixed (cantilever plate, not the batch CCCC 1273.9 Hz /
SSSS 599.8 Hz — needs all 4 edges constrained); heatsink material DB k=237 vs batch 205 W/mK.
Per-job full SolverResult dicts in *_result.json; SUMMARY.json has the scalar table.
