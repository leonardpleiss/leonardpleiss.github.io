"""ReaPER: replay TD errors once the downstream estimates they bootstrap from are reliable.

Visual grammar (no captions):
  bars        current value estimate, tick = true value
  colour      green = correct, amber = still wrong
  dot row     one dot per replayed update: green = it stuck, amber = it must be redone
"""
import sys
import numpy as np
from matplotlib.patches import FancyArrowPatch
from common import *

N, G = 8, 0.9
R_ENV = np.zeros(N); R_ENV[-1] = 1.0
QSTAR = np.array([G ** (N - 1 - t) for t in range(N)])
Q_INIT = np.random.default_rng(6).uniform(0, 1, N)
BAR_H, BAR_Y = 0.30, 0.34
DOT_Y = 0.15


def td(Q):
    return R_ENV + G * np.append(Q[1:], 0.0) - Q


def prio(Q, rule):
    a = np.abs(td(Q))
    if rule == "per":
        return a
    rel = 1.0 - (a.sum() - np.cumsum(a)) / max(a.sum(), 1e-12)   # R_t = 1 - sum_{i>t}|d_i| / sum_i |d_i|
    return rel * a


def ok(Q):
    return np.abs(Q - QSTAR) < 2e-3


def trace(rule):
    Q, hist = Q_INIT.copy(), []
    while not ok(Q).all():
        i = int(np.argmax(prio(Q, rule)))
        new = Q.copy(); new[i] += td(Q)[i]
        hist.append((Q.copy(), i, new, bool(ok(new)[i])))
        Q = new
    return hist, Q


def lane(ax, fig, x0, name, sub, hist, final, k, s):
    xs = x0 + 0.0095 + np.arange(N) * 0.042
    xt = xs[-1] + 0.05
    label(fig, x0, 0.80, name, color=INK, size=9)
    label(fig, x0, 0.765, sub, size=7)
    done = k >= len(hist)
    if done:
        Q, sel, newQ = final, None, final
    else:
        Q, sel, newQ, _ = hist[k]
    Qd = Q + (newQ - Q) * ease(s) if sel is not None else Q
    good = ok(Qd) if sel is None or s >= 1 else ok(Q)

    ax.plot([x0, xt], [BAR_Y, BAR_Y], color=HAIR, lw=1)
    ax.scatter([xt], [BAR_Y], s=70, facecolor=BG, edgecolor=ACCENT, lw=1.4, zorder=4)
    fig.text(xt, BAR_Y - 0.045, "+1", ha="center", fontsize=9, color=ACCENT)
    for i, x in enumerate(xs):
        col = ACCENT if good[i] else WARM_SOFT
        ax.plot([x, x], [BAR_Y, BAR_Y + BAR_H * Qd[i]], lw=11, color=col, solid_capstyle="butt")
        ax.plot([x - 0.014, x + 0.014], [BAR_Y + BAR_H * QSTAR[i]] * 2, lw=1.5, color=INK)
        if i == sel:
            ax.plot([x - 0.01, x + 0.01], [BAR_Y - 0.02] * 2, lw=2.5, color=INK)

    # one dot per update: green = the update stuck, amber = it will have to be redone
    n_shown = min(k + (1 if s >= 1 else 0), len(hist))
    label(fig, x0, DOT_Y + 0.045, "updates", size=7)
    for j in range(len(hist)):
        x = x0 + 0.005 + j * 0.022
        if j < n_shown:
            ax.scatter([x], [DOT_Y], s=34, color=ACCENT if hist[j][3] else WARM, lw=0, zorder=3)


SUB_P = "priority: TD error"
SUB_R = "priority: TD error × reliability"


def main(out):
    hp, fp = trace("per")
    hr, fr = trace("reaper")
    K = max(len(hp), len(hr))
    fig = new_fig()
    frames = []
    F = 11

    def frame(k, s, arc_p, reset=None):
        ax = canvas(fig)
        kicker(fig, "Reliability-adjusted prioritized replay")
        for x, col, name in [(0.575, ACCENT, "correct"), (0.70, WARM, "still wrong")]:
            ax.plot([x, x + 0.02], [0.912, 0.912], color=col, lw=6, solid_capstyle="butt")
            label(fig, x + 0.03, 0.905, name)
        ax.plot([0.875, 0.895], [0.912, 0.912], color=INK, lw=1.5)
        label(fig, 0.905, 0.905, "Q*")
        if reset is None:
            lane(ax, fig, 0.07, "PER", SUB_P, hp, fp, k, s)
            lane(ax, fig, 0.54, "ReaPER", SUB_R, hr, fr, k, s)
        else:   # glide back to the initial estimates for a seamless loop
            for x0, nm, fm, fin in [(0.07, "PER", SUB_P, fp), (0.54, "ReaPER", SUB_R, fr)]:
                Qr = fin + (Q_INIT - fin) * reset
                lane(ax, fig, x0, nm, fm, [], Qr, 0, 0.0)
        frames.append(grab(fig))

    for _ in range(12):
        frame(0, 0.0, 0.0)
    for k in range(K):
        for f in range(F):
            frame(k, np.clip((f - 4) / 5, 0, 1), ease(f / 3) * (1 - ease((f - 8) / 3)))
    for _ in range(50):
        frame(K, 0.0, 0.0)
    for j in range(16):
        frame(0, 0, 0, reset=ease(j / 15))
    save_gif(frames, out)


if __name__ == "__main__":
    main(sys.argv[1])
