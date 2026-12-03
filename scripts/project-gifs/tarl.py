"""TARL: train on transitions whose online and target-network updates agree."""
import sys
import numpy as np
from matplotlib.patches import FancyArrowPatch
from common import *

D_OFF = np.array([1.0, -0.8, 1.3, -1.0, 0.7, -1.1])     # target-network TD error (fixed in a period)
D_END = np.array([1.5, 0.6, 0.55, -1.4, -0.4, -0.95])   # online TD error at the end of the period
Q0 = np.array([0.33, 0.37, 0.30, 0.39, 0.34, 0.36])
N, M = len(D_OFF), 3
ROW_Y = np.linspace(0.69, 0.13, N)
UNIT = 0.135
WOB = np.random.default_rng(3).uniform(0, 2 * np.pi, N)


def align(d, db, eps=1e-8):
    base = np.abs(d) / (np.abs(d) + np.abs(d - db) + eps)
    return np.where((d * db > 0) & (np.abs(d) >= np.abs(db)), 1.0, base)


class Captions:
    def __init__(self):
        self.text, self.k = None, 0

    def __call__(self, fig, text):
        if text != self.text:
            self.text, self.k = text, 0
        self.k += 1
        caption(fig, text, alpha=ease(self.k / 10))


def arrow(ax, x0, x1, y, color, alpha):
    if abs(x1 - x0) < 1e-3:
        return
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>,head_length=0.55,head_width=0.32",
                                 mutation_scale=14, color=mix(color, alpha), lw=2.4,
                                 shrinkA=0, shrinkB=0, capstyle="round", joinstyle="round"))


def main(out):
    fig = new_fig()
    frames = []
    row_alpha = Smooth(np.ones(N), 0.2)
    fill = Smooth(np.ones(N), 0.35)
    cap = Captions()

    def draw(d_on, d_off, age, select, text, sync=False):
        ax = canvas(fig)
        kicker(fig, "Target-aligned reinforcement learning")
        # legend
        for x, col, name in [(0.56, WARM, "target network"), (0.775, ACCENT, "online network")]:
            ax.plot([x, x + 0.025], [0.912, 0.912], color=col, lw=2.4)
            label(fig, x + 0.035, 0.905, name)
        # target age
        label(fig, 0.055, 0.805, "target age")
        ax.plot([0.18, 0.62], [0.81, 0.81], color=HAIR, lw=3)
        ax.plot([0.18, 0.18 + 0.44 * max(age, 1e-3)], [0.81, 0.81], color=WARM if sync else INK, lw=3)
        label(fig, 0.70, 0.805, "alignment")
        if sync:
            fig.text(0.635, 0.798, r"$\bar\theta \leftarrow \theta$", fontsize=12, color=WARM)

        A = align(d_on, d_off)
        kept = np.ones(N, bool)
        if select:
            kept[:] = False
            kept[np.argsort(-A, kind="stable")[:M]] = True
        al = row_alpha(np.where(kept, 1.0, 0.22))
        fv = fill(A)
        for i, y in enumerate(ROW_Y):
            ax.plot([0.07, 0.62], [y, y], color=HAIR, lw=0.8, alpha=0.6)
            q = Q0[i]
            arrow(ax, q, q + UNIT * d_off[i], y + 0.017, WARM, al[i])
            arrow(ax, q, q + UNIT * d_on[i], y - 0.017, ACCENT, al[i])
            ax.scatter([q], [y], s=42, color=mix(INK, al[i]), zorder=5, lw=0)
            ax.plot([0.70, 0.88], [y, y], color=HAIR, lw=7)
            ax.plot([0.70, 0.70 + 0.18 * fv[i]], [y, y], color=ACCENT if kept[i] else SOFT, lw=7)
            if select:
                label(fig, 0.905, y - 0.011, "train" if kept[i] else "defer",
                      color=mix(ACCENT if kept[i] else MUTED, max(al[i], 0.6)))
        frames.append(grab(fig))

    P, S, R, H = 130, 18, 18, 22
    for _ in range(H):
        draw(D_OFF, D_OFF, 0.0, False, "Right after a target update, both networks agree.")
    for k in range(P):
        t = k / (P - 1)
        d_on = D_OFF + (D_END - D_OFF) * ease(t) + 0.06 * np.sin(6 * np.pi * t + WOB) * np.sin(np.pi * t)
        sel = t > 0.42
        text = ("Training moves on, and the target network grows stale." if not sel else
                "TARL trains on aligned transitions and defers the rest.")
        draw(d_on, D_OFF, t, sel, text)
    d_last = d_on
    for k in range(S):
        s = ease(k / (S - 1))
        draw(d_last, D_OFF + (d_last - D_OFF) * s, 1.0, True, "The target syncs, and alignment resets.", sync=True)
    for k in range(R):
        s = ease(k / (R - 1))
        d = d_last + (D_OFF - d_last) * s
        draw(d, d, 1.0 - s, False, "The target syncs, and alignment resets.", sync=True)
    save_gif(frames, out)


if __name__ == "__main__":
    main(sys.argv[1])
