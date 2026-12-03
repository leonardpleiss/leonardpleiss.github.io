"""Co-design: a fixed body caps what any policy can achieve; co-design reshapes the body as it learns.

Two corner-mounted planar arms (shoulder limited to 0-90 deg) reach for the same target. Left: link
lengths fixed, only the policy learns; the tip stays inside the grey quarter-disc of reachable points and
stalls short of the target. Middle: link lengths are optimised together with the policy; the reachable
quarter-disc grows until the target lies inside. Right: return over training, starting from 0 for both.
"""
import sys
import numpy as np
from matplotlib.patches import Circle, Wedge
from common import *

TGT = np.array([1.30, 1.10])
L0 = np.array([0.66, 0.50])
L_CO = np.array([1.00, 0.86])
Q_START = np.array([1.45, -1.25])
YLO, YHI = -0.12, 1.95
FIX_X = (-0.12, 1.50)
CO_X = (-0.12, 1.98)
S = 172                            # pixels per world unit
GY = 0.12                          # figure y of the ground line (= chart x-axis)
T_RUN, T_HOLD = 190, 45


def ik(l, tgt):
    d = np.linalg.norm(tgt)
    if d >= l.sum() - 1e-6:
        return np.array([np.arctan2(tgt[1], tgt[0]), 0.0])
    c2 = np.clip((d * d - l[0] ** 2 - l[1] ** 2) / (2 * l[0] * l[1]), -1, 1)
    q2 = -np.arccos(c2)
    q1 = np.arctan2(tgt[1], tgt[0]) - np.arctan2(l[1] * np.sin(q2), l[0] + l[1] * np.cos(q2))
    return np.array([q1, q2])


def fk(l, q):
    p1 = l[0] * np.array([np.cos(q[0]), np.sin(q[0])])
    p2 = p1 + l[1] * np.array([np.cos(q[0] + q[1]), np.sin(q[0] + q[1])])
    return p1, p2


D0 = np.linalg.norm(fk(L0, Q_START)[1] - TGT)


def simulate(codesign):
    l, q = L0.copy(), Q_START.copy()
    out = []
    for t in range(T_RUN):
        if codesign and t > 25:
            l = l + (L_CO - l) * 0.035
        wig = 0.5 * np.exp(-t / 45) * np.array([np.sin(t * 0.33), np.cos(t * 0.27 + 1)]) * min(1, t / 8)
        q = q + (ik(l, TGT) - q) * 0.05
        qd = q + wig
        qd[0] = np.clip(qd[0], 0.0, np.pi / 2)
        p1, p2 = fk(l, qd)
        ret = max(0.0, 1 - np.linalg.norm(p2 - TGT) / D0)     # 0 at the start pose, 1 at the target
        out.append((l.copy(), qd, p1, p2, ret))
    return out


def ema(v, a=0.07):
    o, m = [], 0.0
    for x in v:
        m += (x - m) * a
        o.append(m)
    return np.array(o)


def workspace(ax, l, col, soft):
    r_in, r_out = abs(l[0] - l[1]), l.sum()
    ax.add_patch(Wedge((0, 0), r_out, 0, 90, width=r_out - r_in, color=soft, lw=0))
    ax.add_patch(Wedge((0, 0), r_out, 0, 90, fill=False, ec=mix(col, 0.55), lw=1, ls=(0, (2, 3))))


def arm(ax, st, col, hist, t):
    l, q, p1, p2, _ = st
    trail = [h[3] for h in hist[max(0, t - 24): t + 1]]
    for j, tp in enumerate(trail):
        ax.scatter(*tp, s=7, color=mix(col, 0.08 + 0.35 * j / max(len(trail), 1)), lw=0, zorder=3)
    ax.plot([0, p1[0], p2[0]], [0, p1[1], p2[1]], color=col, lw=7, zorder=7, solid_joinstyle="round")
    ax.add_patch(Circle(p1, 0.04, color=BG, ec=INK, lw=1.5, zorder=8))
    ax.add_patch(Circle(p2, 0.032, color=INK, zorder=8))


def main(out):
    fixed, co = simulate(False), simulate(True)
    RF, RC = ema([h[4] for h in fixed]), ema([h[4] for h in co])
    jstar, jss = RF[-1], RC[-1]
    hit = next(i for i, h in enumerate(co) if np.linalg.norm(h[3] - TGT) < 0.06)
    fig = new_fig()
    frames = []
    for t in range(T_RUN + T_HOLD):
        tt = min(t, T_RUN - 1)
        ax = canvas(fig)
        kicker(fig, "Embodiment–policy co-design")
        pulse = (t - hit) / 22 if t >= hit else 0.0
        gap_p = ease((tt - 120) / 25)
        x_fig = 0.03
        for (xlo, xhi), hist, col, soft, name, is_co in [
                (FIX_X, fixed, INK, "#e6e3dc", "fixed body", False),
                (CO_X, co, ACCENT, ACCENT_SOFT, "co-designed body", True)]:
            w = (xhi - xlo) * S / 960
            sc = fig.add_axes([x_fig, GY + YLO * S / 540, w, (YHI - YLO) * S / 540])
            sc.set_xlim(xlo, xhi); sc.set_ylim(YLO, YHI); sc.axis("off")
            label(fig, x_fig + 0.12 * S / 960, 0.80, name, color=col, size=8)
            workspace(sc, hist[tt][0], col, soft)
            sc.plot([xlo, xhi], [0, 0], color=HAIR, lw=1.2)
            sc.plot([0, 0], [0, YHI], color=HAIR, lw=1.2)
            reached = is_co and t >= hit
            tcol = ACCENT if reached else WARM
            sc.add_patch(Circle(TGT, 0.07, color=tcol, zorder=5))
            sc.add_patch(Circle(TGT, 0.12, fill=False, ec=mix(tcol, 0.45), lw=1.2, zorder=5))
            if is_co and 0 < pulse < 1:
                sc.add_patch(Circle(TGT, 0.12 + 0.35 * pulse, fill=False, ec=mix(ACCENT, 1 - pulse), lw=1.5,
                                    zorder=5))
            if not is_co and gap_p > 0:
                p2 = hist[tt][3]
                sc.plot([p2[0], TGT[0]], [p2[1], TGT[1]], color=mix(RED, gap_p), lw=1.6, ls=(0, (2, 2.5)),
                        zorder=4)
            arm(sc, hist[tt], col, hist, tt)
            sc.add_patch(Wedge((0, 0), 0.12, 0, 90, color=INK, zorder=9))
            sc.add_patch(Circle((0, 0), 0.04, color=BG, ec=INK, lw=1.5, zorder=10))
            x_fig += w + 0.03

        # return chart, x-axis on the ground line
        X0, X1, Y0, Y1 = 0.76, 0.935, GY, 0.70
        label(fig, X0, 0.80, "return")
        ax.plot([X0, X1], [Y0, Y0], color=HAIR, lw=1)
        label(fig, X1, Y0 - 0.05, "training", ha="right", size=7)
        xs = X0 + np.arange(tt + 1) / (T_RUN - 1) * (X1 - X0)

        def ymap(v):
            return Y0 + v * (Y1 - Y0)
        ax.plot(xs, ymap(RC[: tt + 1]), color=ACCENT, lw=2)
        ax.plot(xs, ymap(RF[: tt + 1]), color=INK, lw=2)
        ax.scatter([xs[-1]] * 2, [ymap(RF[tt]), ymap(RC[tt])], s=22, color=[INK, ACCENT], zorder=5, lw=0)
        if gap_p > 0:
            ax.plot([X0, X1], [ymap(jstar)] * 2, color=mix(INK, 0.35 * gap_p), lw=1, ls=(0, (1, 3)))
            gx = X1 + 0.018
            top = ymap(jstar) + (ymap(jss) - ymap(jstar)) * gap_p
            ax.plot([gx, gx], [ymap(jstar), top], color=mix(RED, gap_p), lw=1.4)
            for yy in (ymap(jstar), top):
                ax.plot([gx - 0.005, gx + 0.005], [yy, yy], color=mix(RED, gap_p), lw=1.4)
            label(fig, X1, ymap(jstar) - 0.045, "design gap", color=mix(RED, gap_p), ha="right", size=7)
        frames.append(grab(fig))
    save_gif(loop_crossfade(frames, 14), out)


if __name__ == "__main__":
    main(sys.argv[1])
