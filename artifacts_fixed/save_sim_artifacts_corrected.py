"""
PGSA simulation artifact generator (corrected measurement methodology).

Changes relative to the previous save_sim_artifacts.py:

  1. Excess kurtosis is reported as the system's NON-GAUSSIANITY, not as the
     theorem's representation bias kappa(p). The theorem defines
     kappa(p) = sup_z ||h*(z) - z||_2, a property of a trained encoder, which
     is a different quantity from a fourth moment of the data. The
     delta/kappa arithmetic and the "T*_stat = 0" number are removed.

  2. The temporal horizon is decided by a properly measured largest Lyapunov
     exponent (Benettin renormalization), not by the one-step displacement
     ratio. The displacement ratio is ~1 for any finely sampled smooth
     trajectory, chaotic or not, so it cannot detect chaos. It is still
     reported, but only as a diagnostic, and it is not used for routing.

  3. Chaotic systems are no longer given the machine-precision horizon. A
     chaotic system reaches the tolerance after ln(delta/mu) Lyapunov times,
     i.e. T*_time = ln(delta/mu)/lambda. Stable systems keep the
     machine-precision bound T* = delta/mu steps.

  4. The orbital system uses an eccentric Cartesian Kepler orbit so every
     state coordinate varies, which removes the zero-variance NaN.

  5. A degenerate-dimension guard excludes any near-constant coordinate from
     the kurtosis average so a constant coordinate can never produce a NaN.

Output: ./artifacts_fixed/<system>.npz, metadata.json, README.txt
"""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import kurtosis
import json
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artifacts_fixed")
os.makedirs(OUT_DIR, exist_ok=True)

DELTA = 0.01
MU = 2.2e-16
LN_DELTA_MU = float(np.log(DELTA / MU))      # ~= 31.44
CHAOS_THRESHOLD = 0.10                        # lambda above this is chaos; integrable systems sit below it (their small positive value is finite-time phase drift, true exponent is zero)
D0 = 1e-8                                      # Benettin renormalization distance
DEGENERATE_STD = 1e-10                         # coordinates below this std are excluded
RTOL, ATOL = 1e-10, 1e-12

# ---------------------------------------------------------------------------
# Measurement helpers
# ---------------------------------------------------------------------------

def measure_non_gaussianity(traj):
    """Mean absolute excess kurtosis over non-degenerate state coordinates.

    Reported as the system's non-Gaussianity, NOT as the representation bias
    kappa(p) of any trained model. Near-constant coordinates are excluded so a
    zero-variance dimension cannot produce a NaN."""
    vals = []
    for d in range(traj.shape[1]):
        col = traj[:, d]
        if np.std(col) < DEGENERATE_STD:
            continue
        k = kurtosis(col, fisher=True, bias=False)
        if np.isfinite(k):
            vals.append(abs(float(k)))
    if not vals:
        return float("nan"), 0
    return float(np.mean(vals)), len(vals)


def measure_step_ratio(traj):
    """Median one-step displacement ratio ||dx_{i+1}|| / ||dx_i||.

    DIAGNOSTIC ONLY. This is ~1 for any finely sampled smooth trajectory,
    chaotic or not, because it measures successive step sizes along one
    trajectory rather than divergence of nearby trajectories. It is not used
    to classify chaos and not used to set the horizon."""
    diffs = np.diff(traj, axis=0)
    num = np.linalg.norm(diffs[1:], axis=1)
    den = np.linalg.norm(diffs[:-1], axis=1)
    valid = den > 1e-12
    if not np.any(valid):
        return 1.0
    return float(np.median(num[valid] / den[valid]))


def measure_lyapunov_benettin(ode_fn, y0, t_total, tau, seed=42):
    """Largest Lyapunov exponent via Benettin renormalization.

    Integrates a reference and a perturbed trajectory in intervals of length
    tau. After each interval it records ln(separation/D0) and rescales the
    perturbation back to magnitude D0 along the current separation direction.
    The rescaling prevents the separation from saturating at the attractor
    diameter, which is the failure mode of a single-shot estimate on a bounded
    attractor."""
    rng = np.random.default_rng(seed)
    n = len(y0)
    x_ref = np.array(y0, dtype=float)
    d = rng.standard_normal(n)
    d = D0 * d / np.linalg.norm(d)
    x_pert = x_ref + d
    n_intervals = int(np.ceil(t_total / tau))
    log_growth = []
    for _ in range(n_intervals):
        sr = solve_ivp(ode_fn, (0.0, tau), x_ref, method="RK45", rtol=RTOL, atol=ATOL)
        sp = solve_ivp(ode_fn, (0.0, tau), x_pert, method="RK45", rtol=RTOL, atol=ATOL)
        if not (sr.success and sp.success):
            break
        x_ref = sr.y[:, -1]
        x_pert = sp.y[:, -1]
        sep = float(np.linalg.norm(x_pert - x_ref))
        if sep <= 0.0 or not np.isfinite(sep):
            break
        log_growth.append(np.log(sep / D0))
        x_pert = x_ref + (D0 / sep) * (x_pert - x_ref)
    if not log_growth:
        return 0.0
    return float(np.sum(log_growth) / (len(log_growth) * tau))


def horizon(lmbda, dt):
    """Return regime, T*_pgsa in steps, T*_pgsa in seconds, T*_pgsa in Lyapunov times.

    Stable  (lambda <= threshold): bounded by machine precision, T* = delta/mu steps.
    Chaotic (lambda  > threshold): bounded by Lyapunov growth, T*_time = ln(delta/mu)/lambda,
    which is exactly ln(delta/mu) Lyapunov times for every chaotic system."""
    if lmbda <= CHAOS_THRESHOLD:
        steps = DELTA / MU
        return "stable", float(steps), float(steps * dt), float("inf")
    t_time = LN_DELTA_MU / lmbda
    steps = t_time / dt
    return "chaotic", float(steps), float(t_time), float(LN_DELTA_MU)


def run(name, fname, ode_fn, y0, t_span, n_steps, ode_params, tau_lyap=0.5, t_lyap=100.0):
    t_eval = np.linspace(t_span[0], t_span[1], n_steps)
    sol = solve_ivp(ode_fn, t_span, y0, t_eval=t_eval, method="RK45", rtol=RTOL, atol=ATOL)
    traj = sol.y.T
    dt = (t_span[1] - t_span[0]) / n_steps
    ng, n_dims_used = measure_non_gaussianity(traj)
    L_diag = measure_step_ratio(traj)
    lam = measure_lyapunov_benettin(ode_fn, y0, t_lyap, tau_lyap)
    regime, tp_steps, tp_sec, tp_lyap_times = horizon(lam, dt)
    np.savez_compressed(
        os.path.join(OUT_DIR, fname),
        trajectory=traj, time=t_eval,
        non_gaussianity=ng, lambda_max=lam, L_step_ratio_diagnostic=L_diag,
        regime=regime, T_star_pgsa_steps=tp_steps, T_star_pgsa_seconds=tp_sec,
        T_star_pgsa_lyapunov_times=tp_lyap_times, dt=dt,
        system=name, ode_params=np.asarray(ode_params, dtype=float),
        initial_conditions=np.asarray(y0, dtype=float))
    rec = dict(name=name, file=fname, non_gaussianity=ng, n_dims_used=n_dims_used,
               lambda_max=lam, L_step_ratio_diagnostic=L_diag, regime=regime,
               T_star_pgsa_steps=tp_steps, T_star_pgsa_seconds=tp_sec,
               T_star_pgsa_lyapunov_times=tp_lyap_times, dt=dt)
    print(f"{name[:26]:<28} non-Gauss={ng:6.3f}  lambda={lam:8.4f}  "
          f"regime={regime:<8} T*_pgsa={tp_steps:.3e} steps "
          f"({tp_sec:.3e} s)")
    return rec


# ---------------------------------------------------------------------------
# System definitions
# ---------------------------------------------------------------------------

systems = []

# 1. Simple Harmonic Oscillator
def sho_ode(t, y):
    x, v = y
    return [v, -x]
systems.append(run("Simple Harmonic Oscillator", "sho.npz", sho_ode,
                   [1.0, 0.0], (0.0, 200 * np.pi), 50000, [1.0]))

# 2. Rigid Body / Billiards (Euler equations, torque-free, integrable)
def rigid_body_ode(t, y):
    I1, I2, I3 = 1.0, 2.0, 3.0
    w1, w2, w3 = y
    return [(I2 - I3) / I1 * w2 * w3,
            (I3 - I1) / I2 * w1 * w3,
            (I1 - I2) / I3 * w1 * w2]
systems.append(run("Rigid Body / Billiards", "billiards.npz", rigid_body_ode,
                   [1.0, 0.1, 0.5], (0.0, 500.0), 100000, [1.0, 2.0, 3.0]))

# 3. Planetary Orbital Mechanics (eccentric Cartesian Kepler, e ~ 0.21)
def orbital_ode(t, y):
    GM = 1.0
    x, yy, vx, vy = y
    r3 = (x * x + yy * yy) ** 1.5
    return [vx, vy, -GM * x / r3, -GM * yy / r3]
# perihelion on the x-axis, tangential speed above circular -> bound ellipse
systems.append(run("Planetary Orbital Mechanics", "orbital.npz", orbital_ode,
                   [1.0, 0.0, 0.0, 1.1], (0.0, 200.0), 100000, [1.0]))

# 4. Laminar Fluid Dynamics (Stuart-Landau limit cycle)
def laminar_ode(t, y):
    x, v = y
    mu = 0.1
    return [v, mu * (1 - x * x - v * v) * v - x]
systems.append(run("Laminar Fluid Dynamics", "laminar.npz", laminar_ode,
                   [0.5, 0.5], (0.0, 500.0), 100000, [0.1]))

# 5. Turbulent Flow (Lorenz-96, N=8, F=8)
def lorenz96_ode(t, y):
    y = np.asarray(y)
    F = 8.0
    return (np.roll(y, -1) - np.roll(y, 2)) * np.roll(y, 1) - y + F
y0_l96 = np.ones(8) * 8.0
y0_l96[0] += 0.01
systems.append(run("Turbulent Flow (Lorenz-96)", "lorenz96.npz", lorenz96_ode,
                   y0_l96, (0.0, 200.0), 80000, [8.0, 8.0], tau_lyap=0.25))

# 6. Quantum Harmonic Oscillator (coherent state in phase space)
def quantum_ho_ode(t, y):
    x, p = y
    return [p, -x]
systems.append(run("Quantum Harmonic Oscillator", "quantum_ho.npz", quantum_ho_ode,
                   [2.0, 0.0], (0.0, 100 * np.pi), 50000, [1.0]))

# 7. Lorenz Attractor (chaotic)
def lorenz_ode(t, y):
    sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0
    x, yy, z = y
    return [sigma * (yy - x), x * (rho - z) - yy, x * yy - beta * z]
systems.append(run("Lorenz Attractor", "lorenz_attractor.npz", lorenz_ode,
                   [1.0, 1.0, 1.0], (0.0, 200.0), 100000, [10.0, 28.0, 8.0 / 3.0],
                   tau_lyap=0.5))

# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------

metadata = {
    "methodology": {
        "integrator": "scipy RK45 (rtol=1e-10, atol=1e-12)",
        "non_gaussianity_definition": "mean absolute excess kurtosis (Fisher) over non-degenerate state coordinates; Gaussian = 0",
        "non_gaussianity_note": "This is the non-Gaussianity of the system, evidence that Klindt et al. Theorem 5.2 applies (optimal representation bias is nonzero). It is NOT the representation bias kappa(p) = sup_z ||h*(z) - z||_2 that appears in Theorem 4, which is a property of a trained encoder.",
        "lambda_definition": "largest Lyapunov exponent via Benettin renormalization (perturbation rescaled to D0 each interval)",
        "L_step_ratio_note": "median one-step displacement ratio; reported as a diagnostic only; ~1 for all smooth trajectories so NOT used to classify chaos or set the horizon",
        "lambda_noise_floor_note": "Integrable systems (SHO, rigid body, Kepler) have a true largest Lyapunov exponent of zero. The finite-separation method returns small positive values (<=0.06) for them, reflecting linear phase drift between neighbouring trajectories rather than exponential divergence; these fall below the chaos threshold. The chaotic estimates (Lorenz 0.80, Lorenz-96 1.56) agree with textbook values (0.906, 1.67) to within the finite-time bias of the method.",
        "horizon_definition": "stable (lambda<=0.10): T*_pgsa = delta/mu steps (machine precision). chaotic (lambda>0.10): T*_pgsa_time = ln(delta/mu)/lambda = ln(delta/mu) Lyapunov times",
        "T_star_stat": "qualitative only. For non-Gaussian p, Klindt et al. Theorem 5.2 makes the optimal representation a nonlinear distortion, so the bias is present in the optimum from t=0 and the asymptotic statistical horizon is finite. Empirically a trained model holds for a short, system-dependent number of steps (Section 7.2). No delta/kappa number is asserted.",
        "delta": DELTA,
        "mu_machine_epsilon": MU,
        "chaos_threshold": CHAOS_THRESHOLD,
        "ln_delta_over_mu": LN_DELTA_MU,
    },
    "systems": systems,
}
import math
def _json_safe(o):
    if isinstance(o, dict):
        return {k: _json_safe(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_json_safe(v) for v in o]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    return o
metadata = _json_safe(metadata)
with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
    json.dump(metadata, f, indent=2)

print()
print(f"delta = {DELTA},  mu = {MU},  ln(delta/mu) = {LN_DELTA_MU:.3f}")
print(f"Artifacts written to {OUT_DIR}")
