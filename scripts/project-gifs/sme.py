"""SME: known optimal policy -> exact regret; hard geometric bounds -> clean WD / OOD shells."""
import sys
from math import erf
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from common import *

rng = np.random.default_rng(1)
NS = NA = 2
L = 2
PHI = np.vectorize(lambda z: 0.5 * (1 + erf(z / np.sqrt(2))))


def orth(n):
    q, _ = np.linalg.qr(rng.normal(size=(n, n)))
    return q


LAYERS = []
for _ in range(L):
    Wl = np.sqrt(12) * orth(NS)
    LAYERS.append((Wl, -0.5 * Wl @ np.ones(NS)))


def pi_star(S):
    X = np.atleast_2d(S)
    for Wl, bl in LAYERS:
        X = PHI(X @ Wl.T + bl)
    return X


W_T = rng.uniform(0, 1, (NA, NS)); W_T /= W_T.sum(1, keepdims=True)
B_T = rng.uniform(0, 1, NS)


def psi(x):
    return np.arccos(np.cos(2 * np.pi * x)) / np.pi


def step(s, a):
    return psi(s + a @ W_T + B_T)


def feats(S):
    x, y = S[:, 0] - 0.5, S[:, 1] - 0.5
    return np.stack([x ** i * y ** j for i in range(4) for j in range(4 - i)], 1)


S_tr = rng.uniform(0, 1, (4000, 2))
F_tr = feats(S_tr)
COEF = np.linalg.solve(F_tr.T @ F_tr + 1e-3 * np.eye(F_tr.shape[1]), F_tr.T @ pi_star(S_tr))


def agent(S):  # illustrative learner: fit on in-distribution states only
    return np.clip(feats(np.atleast_2d(S)) @ COEF, 0, 1)


def mae(a, b):
    return np.abs(a - b).mean(-1)


def expansion(S):
    return 2 * np.abs(S - 0.5).max(1) - 1


# geometry of the state-space panel (figure coords, square in pixels)
CX, CY, HALF = 0.27, 0.49, 0.34          # HALF in y-units; x-units scaled by aspect
ASP = 540 / 960


def to_fig(S):
    S = np.atleast_2d(S)
    return CX + (S[:, 0] - 0.5) * HALF * ASP, CY + (S[:, 1] - 0.5) * HALF


g = np.linspace(0, 1, 160)
GX, GY = np.meshgrid(g, g)
FIELD = pi_star(np.stack([GX.ravel(), GY.ravel()], 1))[:, 0].reshape(GX.shape)
REG_CMAP = LinearSegmentedColormap.from_list("r", [ACCENT, WARM, RED])
SHELLS = [0.2, 0.4, 0.6, 0.8, 1.0]


def square(ax, eps, **kw):
    h = (1 + eps) / 2
    xs = np.array([0.5 - h, 0.5 + h, 0.5 + h, 0.5 - h, 0.5 - h])
    ys = np.array([0.5 - h, 0.5 - h, 0.5 + h, 0.5 + h, 0.5 - h])
    fx, fy = to_fig(np.stack([xs, ys], 1))
    ax.plot(fx, fy, **kw)


def base(fig, shell_alpha):
    ax = canvas(fig)
    kicker(fig, "Synthetic monitoring environments")
    fx0, fy0 = to_fig([[0, 0]]); fx1, fy1 = to_fig([[1, 1]])
    ax.contour(np.linspace(fx0[0], fx1[0], 160), np.linspace(fy0[0], fy1[0], 160), FIELD,
               levels=np.linspace(0.05, 0.95, 13), colors=[ACCENT_SOFT], linewidths=1.0)
    square(ax, 0.0, color=INK, lw=1.2)
    if shell_alpha > 0:
        for e in SHELLS:
            square(ax, e, color=mix(MUTED, 0.55 * shell_alpha), lw=0.8, ls=(0, (1, 3)))
    return ax


class Cap:
    def __init__(self):
        self.t, self.k = None, 0

    def __call__(self, fig, t):
        if t != self.t:
            self.t, self.k = t, 0
        self.k += 1
        caption(fig, t, alpha=ease(self.k / 10), y=0.06)


def main(out):
    fig = new_fig()
    frames = []
    cap = Cap()
    nrng = np.random.default_rng(4)
    T = 36
    s = np.array([0.22, 0.70])
    traj, score, ghosts = [s], [], []
    for t in range(T):
        a_opt = pi_star(s)[0]
        a = np.clip(agent(s)[0] + nrng.normal(0, 0.13, 2), 0, 1)   # agent mid-training (exploring)
        score.append(1 - mae(a, a_opt))
        ghosts.append(step(s, a_opt))
        s = step(s, a)
        traj.append(s)
    traj, score, ghosts = map(np.array, (traj, score, ghosts))

    SPX0, SPX1, SPY0, SPY1 = 0.60, 0.94, 0.30, 0.66

    def spark_y(v):
        return SPY0 + (v - 0.55) / 0.45 * (SPY1 - SPY0)

    # ---- phase A: an episode -------------------------------------------------
    SUB = 4
    for k in range(T * SUB + 30):
        kk = min(k / SUB, T - 1e-6)
        n, frac = int(kk), ease(kk - int(kk))
        ax = base(fig, 0.0)
        pos = traj[n] + (traj[n + 1] - traj[n]) * frac
        trail = list(traj[max(0, n - 5): n + 1]) + [pos]
        for j in range(len(trail) - 1):
            a_ = (j + 1) / len(trail)
            px, py = to_fig(np.array(trail[j:j + 2]))
            ax.plot(px, py, color=mix(INK, 0.15 + 0.6 * a_), lw=1.3)
        gx, gy = to_fig(ghosts[n])
        cx, cy = to_fig(traj[n])
        ax.plot([cx[0], gx[0]], [cy[0], gy[0]], color=mix(ACCENT, 0.8 * (1 - frac)), lw=1.2, ls=(0, (2, 2.5)))
        ax.scatter(gx, gy, s=60, facecolor=BG, edgecolor=mix(ACCENT, 1 - frac), lw=1.8, zorder=5)
        px, py = to_fig(pos)
        ax.scatter(px, py, s=55, color=INK, zorder=6, lw=0)
        # legend
        ax.scatter([0.60], [0.913], s=30, color=INK, lw=0); label(fig, 0.615, 0.905, "agent")
        ax.scatter([0.71], [0.913], s=34, facecolor=BG, edgecolor=ACCENT, lw=1.6)
        label(fig, 0.725, 0.905, "optimal next state")
        # sparkline
        label(fig, SPX0, SPY1 + 0.07, "action accuracy   1 − |a − a*|")
        ax.plot([SPX0, SPX1], [spark_y(0.75)] * 2, color=RED, lw=1, ls=(0, (3, 3)))
        label(fig, SPX1, spark_y(0.75) + 0.015, "reward threshold", color=RED, ha="right", size=7)
        ax.plot([SPX0, SPX1], [SPY0, SPY0], color=HAIR, lw=1)
        m = n + 1
        xs = SPX0 + np.arange(m) / (T - 1) * (SPX1 - SPX0)
        ys = spark_y(score[:m])
        ax.fill_between(xs, spark_y(0.75), ys, where=score[:m] >= 0.75, color=ACCENT_SOFT, lw=0,
                        interpolate=True)
        ax.plot(xs, ys, color=INK, lw=1.6)
        ax.scatter(xs[-1:], ys[-1:], s=20, color=INK, zorder=5)
        reg = 1 - score[n]
        fig.text(SPX0, 0.17, f"{reg:.3f}", fontsize=24, weight="medium", color=INK)
        label(fig, SPX0, 0.135, "exact regret this step")
        frames.append(grab(fig))

    # ---- phase B: evaluation outward through OOD shells ------------------------
    P = rng.uniform(-0.5, 1.5, (900, 2))
    E = expansion(P)
    reg = mae(agent(P), pi_star(P))
    shell = np.where(E <= 0, 0, np.clip(np.ceil(E / 0.2 - 1e-9).astype(int), 1, 5))
    means = np.array([reg[shell == c].mean() for c in range(6)])
    order = np.argsort(E)
    NB, HOLD = 60, 50
    bars = Smooth(np.zeros(6), 0.18)
    for k in range(NB + HOLD + 14):
        fade_out = ease((k - NB - HOLD) / 13) if k > NB + HOLD else 0.0
        ax = base(fig, ease(k / 12) * (1 - fade_out))
        m = int(len(P) * ease(min(k, NB) / NB))
        idx = order[:m]
        fx, fy = to_fig(P[idx])
        cols = [mix(c, 1 - fade_out) for c in REG_CMAP(np.clip(reg[idx] / 0.4, 0.0, 1.0))]
        ax.scatter(fx, fy, s=7, c=cols, lw=0, zorder=4)
        cur_e = E[order[m - 1]] if m else -1
        target = [means[c] if (c == 0 and m) or (c > 0 and cur_e > 0.2 * (c - 1)) else 0 for c in range(6)]
        bv = bars(np.array(target) * (1 - fade_out))
        label(fig, SPX0, SPY1 + 0.07, "mean regret by region")
        ax.plot([SPX0, SPX1], [SPY0, SPY0], color=HAIR, lw=1)
        bx = np.linspace(SPX0 + 0.02, SPX1 - 0.02, 6)
        for c in range(6):
            col = REG_CMAP(min(means[c] / 0.4, 1.0))
            h = bv[c] / means.max() * (SPY1 - SPY0)
            if h > 0.002:
                ax.plot([bx[c], bx[c]], [SPY0, SPY0 + h], color=col, lw=12, solid_capstyle="butt")
            label(fig, bx[c], SPY0 - 0.05, ["WD", "+20", "+40", "+60", "+80", "+100"][c], ha="center",
                  size=7, color=INK if c == 0 else MUTED)
        label(fig, SPX1, SPY0 - 0.10, "% beyond the training region", ha="right", size=7)
        frames.append(grab(fig))
    save_gif(frames, out)


if __name__ == "__main__":
    main(sys.argv[1])
