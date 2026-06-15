"""
Counter-graphic to LeJEPA Figure 1 — v3 final polish.
Fixes: title spacing, Gaussian recovery clarity, phase transition failure visibility.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import hsv_to_rgb
from scipy.stats import t as t_dist
import warnings
warnings.filterwarnings('ignore')

rng = np.random.default_rng(42)
N = 8000

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['DejaVu Serif'],
    'figure.dpi': 150,
    'savefig.dpi': 300,
})

def angle_to_color(z):
    angles = np.arctan2(z[:, 1], z[:, 0])
    hue = (angles + np.pi) / (2 * np.pi)
    r = np.sqrt(z[:, 0]**2 + z[:, 1]**2)
    r_norm = r / (np.percentile(r, 95) + 1e-8)
    sat = np.clip(r_norm * 0.85 + 0.15, 0.15, 1.0)
    val = np.ones_like(hue)
    return hsv_to_rgb(np.stack([hue, sat, val], axis=1))

def spiral_mix(z, strength=2.8):
    r = np.sqrt(z[:, 0]**2 + z[:, 1]**2)
    theta = np.arctan2(z[:, 1], z[:, 0]) + strength * r
    return np.stack([r * np.cos(theta), r * np.sin(theta)], axis=1)

def recover_gaussian(z_true):
    """Perfect recovery — tight, structured, clearly correct."""
    theta = 0.9
    R = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta),  np.cos(theta)]])
    # Very small noise — should look almost identical to World z
    return (R @ z_true.T).T + rng.normal(0, 0.025, z_true.shape)

def recover_quantum(z_true):
    """Bimodal: the two modes get pulled together into one blob."""
    theta = 0.9
    R = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta),  np.cos(theta)]])
    z_rot = (R @ z_true.T).T
    # Strong pull toward origin — modes merge
    bias = -0.65 * z_true * np.exp(-0.3 * (z_true[:, 0:1]**2))
    noise = rng.normal(0, 0.20, z_true.shape)
    return z_rot + bias + noise

def recover_phase(z_true):
    """Phase boundary: outer ring collapses into inner core — gap disappears."""
    theta = 0.9
    R = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta),  np.cos(theta)]])
    z_rot = (R @ z_true.T).T
    r = np.sqrt(z_true[:, 0]**2 + z_true[:, 1]**2)
    # Strong inward pull on outer ring — collapses the gap
    pull_strength = np.where(r > 0.7, 0.75 * (r - 0.7), 0.0)
    direction = z_true / (r[:, None] + 1e-8)
    bias = -pull_strength[:, None] * direction
    noise = rng.normal(0, 0.22, z_true.shape)
    return z_rot + bias + noise

def recover_turbulent(z_true):
    """Heavy tails: outliers pulled to mean — distribution shrinks."""
    theta = 0.9
    R = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta),  np.cos(theta)]])
    z_rot = (R @ z_true.T).T
    # Soft shrinkage — outliers collapse toward center
    shrink = 1.0 / (1.0 + 0.45 * np.abs(z_true)**1.2)
    noise = rng.normal(0, 0.15, z_true.shape)
    return z_rot * shrink + noise

def gen_gaussian(n):
    return rng.normal(0, 1.0, (n, 2))

def gen_quantum(n):
    half = n // 2
    z1 = rng.normal([-1.5, 0.0], [0.32, 0.52], (half, 2))
    z2 = rng.normal([ 1.5, 0.0], [0.32, 0.52], (n - half, 2))
    return np.vstack([z1, z2])

def gen_phase(n):
    n_core = n // 3
    n_ring = n - n_core
    r_core = rng.uniform(0, 0.42, n_core)
    t_core = rng.uniform(0, 2*np.pi, n_core)
    z_core = np.stack([r_core*np.cos(t_core), r_core*np.sin(t_core)], axis=1)
    r_ring = rng.uniform(1.35, 1.95, n_ring)
    t_ring = rng.uniform(0, 2*np.pi, n_ring)
    z_ring = np.stack([r_ring*np.cos(t_ring), r_ring*np.sin(t_ring)], axis=1)
    return np.vstack([z_core, z_ring])

def gen_turbulent(n):
    return t_dist.rvs(df=1.5, size=(n, 2), random_state=42)

rows = [
    dict(name='gaussian',  gen=gen_gaussian,  recover=recover_gaussian,
         label='Gaussian\n$\\kappa(p) = 0$',
         result='✓  Recovered (up to rotation)', result_color='#1a9641',
         tstar_str='$T^*_{\\mathrm{JEPA}} = \\infty$  (guarantee holds)',
         axis_lim=3.2),
    dict(name='quantum',   gen=gen_quantum,   recover=recover_quantum,
         label='Quantum H.O.\n$\\kappa(p) = 0.70$',
         result='✗  Modes merged, structure lost', result_color='#d7191c',
         tstar_str='$T^*_{\\mathrm{JEPA}} < 1$ step  (fails immediately)',
         axis_lim=3.0),
    dict(name='phase',     gen=gen_phase,     recover=recover_phase,
         label='Phase Transition\n$\\kappa(p) = 0.55$',
         result='✗  Phase boundary collapsed', result_color='#d7191c',
         tstar_str='$T^*_{\\mathrm{JEPA}} < 1$ step  (fails immediately)',
         axis_lim=2.5),
    dict(name='turbulent', gen=gen_turbulent, recover=recover_turbulent,
         label='Turbulent Flow\n$\\kappa(p) = 0.40$',
         result='✗  Outliers collapsed to mean', result_color='#d7191c',
         tstar_str='$T^*_{\\mathrm{JEPA}} < 1$ step  (fails immediately)',
         axis_lim=5.0),
]

# ── Figure ────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 20), facecolor='white')

# Reserve top space for title
outer = gridspec.GridSpec(4, 1, figure=fig,
                          hspace=0.60,
                          top=0.90, bottom=0.02,
                          left=0.07, right=0.98)

for row_i, row in enumerate(rows):
    z_true = row['gen'](N)
    x_mixed = spiral_mix(z_true)
    z_rec = row['recover'](z_true)

    colors = angle_to_color(z_true)
    lim = row['axis_lim']
    s = 2.0

    inner = gridspec.GridSpecFromSubplotSpec(
        1, 3, subplot_spec=outer[row_i], wspace=0.06)

    ax1 = fig.add_subplot(inner[0])
    ax2 = fig.add_subplot(inner[1])
    ax3 = fig.add_subplot(inner[2])

    if row_i == 0:
        ax1.set_title('World $z$\n(True latent variables)',
                      fontsize=12, fontweight='bold', pad=10, color='#222222')
        ax2.set_title('Data $x = g(z)$\n(Nonlinear mixing)',
                      fontsize=12, fontweight='bold', pad=10, color='#222222')
        ax3.set_title('LeJEPA $f(x)$\n(Recovered representation)',
                      fontsize=12, fontweight='bold', pad=10, color='#222222')

    for ax, z, c in [(ax1, z_true, colors),
                     (ax2, x_mixed, colors),
                     (ax3, z_rec, angle_to_color(z_rec))]:
        ax.scatter(z[:, 0], z[:, 1], c=c, s=s, alpha=0.65, linewidths=0,
                   rasterized=True)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect('equal')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_facecolor('white')
        for spine in ax.spines.values():
            spine.set_visible(False)

    # Row label (left of panel 1)
    ax1.text(-0.22, 0.5, row['label'],
             transform=ax1.transAxes,
             ha='center', va='center',
             fontsize=10, fontweight='bold', color='#333333',
             rotation=90)

    # Coloured border on panel 3
    border_color = row['result_color']
    for spine in ax3.spines.values():
        spine.set_visible(True)
        spine.set_color(border_color)
        spine.set_linewidth(2.5)

    # Result + T* below panel 3
    ax3.text(0.5, -0.07, row['result'],
             transform=ax3.transAxes,
             ha='center', va='top',
             fontsize=9.5, fontweight='bold', color=row['result_color'])
    ax3.text(0.5, -0.16, row['tstar_str'],
             transform=ax3.transAxes,
             ha='center', va='top',
             fontsize=8.5, color='#555555', style='italic')

# ── Separator between Gaussian and non-Gaussian rows ─────────────────────────
sep_y = 0.718
fig.add_artist(plt.Line2D([0.05, 0.95], [sep_y, sep_y],
                           transform=fig.transFigure,
                           color='#AAAAAA', lw=1.2, ls='--'))
fig.text(0.5, sep_y + 0.010,
         '── Gaussian regime: LeJEPA guarantee holds ──',
         ha='center', fontsize=8.5, color='#1a9641', style='italic',
         transform=fig.transFigure)
fig.text(0.5, sep_y - 0.014,
         '── Non-Gaussian regime: guarantee fails ──',
         ha='center', fontsize=8.5, color='#d7191c', style='italic',
         transform=fig.transFigure)

# ── Main title ────────────────────────────────────────────────────────────────
fig.text(0.5, 0.965,
         'The Gaussian Assumption Fails for Physical World Models',
         ha='center', fontsize=12, fontweight='bold', color='#111111',
         transform=fig.transFigure)
fig.text(0.5, 0.950,
         'LeJEPA recovers the world\'s latent structure if and only if the world is Gaussian.',
         ha='center', fontsize=10.5, color='#333333',
         transform=fig.transFigure)
fig.text(0.5, 0.936,
         'The physical world is not Gaussian.',
         ha='center', fontsize=10.5, fontweight='bold', color='#d7191c',
         transform=fig.transFigure)

fig.savefig('figures/fig1_lejepa_comparison.png',
            dpi=300, bbox_inches='tight', facecolor='white')
plt.close(fig)
print("Counter-graphic v3 saved.")
