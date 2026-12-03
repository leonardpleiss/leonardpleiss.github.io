"""Shared visual language for the project-intuition GIFs.

Design rules: no titles (the project card has one), one short caption per phase,
hairlines instead of axes, flat colours, rounded strokes, eased motion.
Frames are rendered at 2x and downsampled for clean anti-aliasing.
"""
import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

# palette (derived from src/index.css)
BG = "#f7f5f0"
INK = "#1d222b"
MUTED = "#8b919b"
HAIR = "#e2dfd8"
SOFT = "#d5d8d2"
ACCENT = "#4f8467"
ACCENT_SOFT = "#d9e6dd"
WARM = "#c98a4b"
WARM_SOFT = "#f0e2d1"
RED = "#c0605a"

W_PX, H_PX, DPI, SS = 960, 540, 120, 2
HD = 2                        # high-res output = 2x the layout size (1920x1080)
PREVIEW_W = 768               # lightweight preview used inside the page
FONT = "Avenir Next"

plt.rcParams.update({
    "font.family": FONT,
    "font.size": 10,
    "mathtext.fontset": "stixsans",
    "text.color": INK,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "lines.solid_capstyle": "round",
    "lines.dash_capstyle": "round",
})


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def new_fig():
    return plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI)


def canvas(fig):
    """Full-figure axes in [0,1]x[0,1] (y up) for free drawing."""
    fig.clf()
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return ax


def caps(s):
    """Letter-spaced small caps look."""
    return " ".join(s.upper())


def kicker(fig, text, color=ACCENT):
    fig.text(0.055, 0.905, caps(text), fontsize=8.5, color=color, weight="demibold")


def caption(fig, text, alpha=1.0, y=0.075):
    fig.text(0.055, y, text, fontsize=13, color=INK, alpha=float(np.clip(alpha, 0, 1)), weight="medium")


def label(fig, x, y, text, color=MUTED, size=7.5, **kw):
    fig.text(x, y, caps(text), fontsize=size, color=color, weight="demibold", **kw)


def grab(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=DPI * SS * HD, facecolor=BG)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    return im.resize((W_PX * HD, H_PX * HD), Image.LANCZOS)


def _write(frames, path, fps, comment=None):
    step = max(1, len(frames) // 16)
    samples = frames[::step]
    w, h = samples[0].size
    montage = Image.new("RGB", (w, h * len(samples)))
    for i, f in enumerate(samples):
        montage.paste(f, (0, h * i))
    pal = montage.quantize(colors=200, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    extra = {"comment": comment.encode("ascii")} if comment else {}
    q[0].save(path, save_all=True, append_images=q[1:], duration=int(1000 / fps),
              loop=0, optimize=True, disposal=1, **extra)
    print(f"wrote {path}: {len(q)} frames, {w}x{h}")


def save_gif(frames, path, fps=25, comment=None):
    """Write <name>-hd.gif (1920x1080, for the lightbox) and <name>.gif (preview)."""
    import os
    peek = os.environ.get("PEEK")
    if peek:  # debug: dump raw frames, e.g. PEEK=dir:10,50
        d, idx = peek.split(":")
        for i in map(int, idx.split(",")):
            frames[min(i, len(frames) - 1)].save(f"{d}/{os.path.basename(path)}_{i}.png")
    root, ext = os.path.splitext(path)
    _write(frames, root + "-hd" + ext, fps, comment)
    ph = round(PREVIEW_W * H_PX / W_PX)
    _write([f.resize((PREVIEW_W, ph), Image.LANCZOS) for f in frames], path, fps, comment)


class Smooth:
    """Per-element exponential smoothing so state changes glide instead of snap."""
    def __init__(self, init, rate=0.25):
        self.v = np.array(init, float); self.r = rate

    def __call__(self, target):
        self.v += (np.asarray(target, float) - self.v) * self.r
        return self.v


def mix(color, a, bg=BG):
    """Opaque colour that looks like `color` at opacity `a` on the background (no overlap artefacts)."""
    from matplotlib.colors import to_rgb
    c, b = np.array(to_rgb(color)), np.array(to_rgb(bg))
    return tuple(b + (c - b) * float(np.clip(a, 0, 1)))


def loop_crossfade(frames, n=12):
    """Append frames blending the last frame into the first, for a seamless loop."""
    a, b = frames[-1], frames[0]
    return frames + [Image.blend(a, b, float(ease((k + 1) / n))) for k in range(n)]
