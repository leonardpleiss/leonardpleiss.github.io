"""Chess taxonomy: WD (master openings) -> ND (random plies) -> OOD (random placement)."""
import sys, random
import chess  # pip install chess
import numpy as np
from matplotlib.patches import Rectangle, FancyArrowPatch
from common import *

LIGHT, DARK = "#efebe2", "#d6ddd3"
PIECE_LIGHT = "#fbfaf6"


def load_pieces(px=240):
    """Rasterise python-chess's piece SVGs (cburnett set) recoloured to the site palette.
    Needs `rsvg-convert` (librsvg) on PATH."""
    import subprocess, tempfile, os
    import chess.svg
    from PIL import Image as _I
    out, tmp = {}, tempfile.mkdtemp()
    for sym in "KQRBNPkqrbnp":
        svg = chess.svg.piece(chess.Piece.from_symbol(sym))
        svg = (svg.replace("#000000", INK).replace("#000", INK)
                  .replace("#ffffff", PIECE_LIGHT).replace("#fff", PIECE_LIGHT))
        f = os.path.join(tmp, sym + ("w" if sym.isupper() else "b"))
        open(f + ".svg", "w").write(svg)
        subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), "-b", "none", f + ".svg", "-o", f + ".png"],
                       check=True)
        out[sym] = np.asarray(_I.open(f + ".png").convert("RGBA")) / 255.0
    return out


PIECES = None

# Embedded in the GIF files (GIF comment extension) so the credit travels with them.
CREDIT = ("Chess pieces: Colin M.L. Burnett (cburnett set, via python-chess), "
          "https://commons.wikimedia.org/wiki/Category:SVG_chess_pieces - recoloured. "
          "See scripts/project-gifs/README.md for licence details.")


def wd_board():
    b = chess.Board()
    for m in ["e4", "e5", "Nf3", "Nc6", "Bb5", "a6"]:
        b.push_san(m)
    return b


def nd_board(seed=11):
    rnd = random.Random(seed)
    while True:
        b = chess.Board()
        for _ in range(20):
            moves = list(b.legal_moves)
            if not moves:
                break
            b.push(rnd.choice(moves))
        if not b.is_game_over() and len(b.move_stack) == 20:
            return b


def ood_board(seed=5):
    rnd = random.Random(seed)
    pool = "QRRBBNNPPPPPPPP"
    while True:
        b = chess.Board(None)
        sq = list(range(64)); rnd.shuffle(sq)
        b.set_piece_at(sq.pop(), chess.Piece(chess.KING, chess.WHITE))
        b.set_piece_at(sq.pop(), chess.Piece(chess.KING, chess.BLACK))
        for color in (chess.WHITE, chess.BLACK):
            for sym in rnd.sample(pool, rnd.randint(4, 10)):
                s = sq.pop()
                if sym == "P" and chess.square_rank(s) in (0, 7):
                    continue
                b.set_piece_at(s, chess.Piece.from_symbol(sym if color else sym.lower()))
        b.turn = chess.WHITE
        if b.is_valid() and not b.is_game_over():
            return b


def off_centre_move(b, seed=3):
    """A legal move whose arrow stays clear of the board centre (where the verdict badge sits)."""
    def xy(sq):
        return np.array([chess.square_file(sq) + 0.5, chess.square_rank(sq) + 0.5])
    moves = list(b.legal_moves)
    random.Random(seed).shuffle(moves)
    for m in moves:
        a, c, o = xy(m.from_square), xy(m.to_square), np.array([4.0, 4.0])
        t = np.clip(np.dot(o - a, c - a) / max(np.dot(c - a, c - a), 1e-9), 0, 1)
        if np.linalg.norm(a + t * (c - a) - o) > 1.9 and np.linalg.norm(c - a) > 1.5:
            return m
    return moves[0]


def illegal_move(b):
    for sq, pc in b.piece_map().items():
        if pc.color == b.turn and pc.piece_type == chess.BISHOP:
            for d in (10, 17, 15, 6):   # a knight-like jump for a bishop
                t = sq + d
                if 0 <= t < 64 and abs(chess.square_file(t) - chess.square_file(sq)) <= 2 \
                        and b.piece_at(t) is None:
                    return chess.Move(sq, t)
    sq = next(s for s, p in b.piece_map().items() if p.color == b.turn and p.piece_type != chess.KING)
    return chess.Move(sq, (sq + 9) % 64)


BOARD_W = 0.215                 # in x figure units; height scaled to be square
ASP = 960 / 540


def draw_board(ax, x0, y0, b, a, move, mcol, mprog, cross=0.0, legal=True):
    sq = BOARD_W / 8
    sqy = sq * ASP
    for f in range(8):
        for r in range(8):
            ax.add_patch(Rectangle((x0 + f * sq, y0 + r * sqy), sq, sqy, lw=0,
                                   color=mix(LIGHT if (f + r) % 2 else DARK, a)))
    for s, pc in b.piece_map().items():
        f, r = chess.square_file(s), chess.square_rank(s)
        img = PIECES[pc.symbol()].copy()
        img[..., 3] *= a
        ax.imshow(img, extent=(x0 + f * sq, x0 + (f + 1) * sq, y0 + r * sqy, y0 + (r + 1) * sqy),
                  interpolation="lanczos", zorder=3, aspect="auto")
    if cross > 0:   # verdict: grey the position out (the move arrow stays on top)
        ax.add_patch(Rectangle((x0, y0), BOARD_W, BOARD_W * ASP, color=BG, alpha=0.5 * cross, lw=0, zorder=4))
    if move is not None and mprog > 0:
        p0 = np.array([x0 + (chess.square_file(move.from_square) + 0.5) * sq,
                       y0 + (chess.square_rank(move.from_square) + 0.5) * sqy])
        p1 = np.array([x0 + (chess.square_file(move.to_square) + 0.5) * sq,
                       y0 + (chess.square_rank(move.to_square) + 0.5) * sqy])
        p1 = p0 + (p1 - p0) * mprog
        ax.add_patch(FancyArrowPatch(tuple(p0), tuple(p1), arrowstyle="-|>,head_length=0.5,head_width=0.35",
                                     mutation_scale=16, color=mcol, lw=4, alpha=0.9, zorder=5,
                                     capstyle="round", joinstyle="round", shrinkA=0, shrinkB=2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    if cross > 0:   # verdict badge in the middle of the board, outline and label
        H = BOARD_W * ASP
        col = ACCENT if legal else RED
        ax.add_patch(Rectangle((x0, y0), BOARD_W, H, fill=False, ec=mix(col, cross), lw=2, zorder=7))
        sc = 0.8 + 0.2 * cross
        ax.text(x0 + BOARD_W / 2, y0 + H / 2, "\u2713" if legal else "\u26a0", fontsize=24 * sc, color=BG,
                ha="center", va="center", zorder=9, family="DejaVu Sans", alpha=cross,
                bbox=dict(boxstyle="circle,pad=0.35", fc=mix(col, cross), ec="none"))
        label(ax.figure, x0 + BOARD_W / 2, y0 - 0.045, "legal move" if legal else "illegal move",
              color=mix(col, cross), ha="center", size=8)

CONDS = [
    ("Within distribution", "master-game openings", 1.00, ACCENT),
    ("Near distribution", "20 random legal plies", 4.75, WARM),
    ("Out of distribution", "random piece placement", 7.79, RED),
]


def main(out):
    global PIECES
    PIECES = load_pieces()
    boards = [wd_board(), nd_board(), ood_board()]
    moves = [chess.Move.from_uci("b5a4"), off_centre_move(boards[1]), illegal_move(boards[2])]
    fig = new_fig()
    frames = []
    X0 = [0.055 + i * 0.32 for i in range(3)]
    BY = 0.26
    cap_k = {"t": None, "k": 0}

    def frame(tt, fade=1.0):
        ax = canvas(fig)
        kicker(fig, "Memorization vs. generalization")
        # density-of-priors scale
        n = 120
        xs = np.linspace(0.055, 0.945, n)
        for j in range(n - 1):
            ax.plot(xs[j:j + 2], [0.815, 0.815], lw=2.5, color=mix(ACCENT, (1 - j / n) * fade))
        label(fig, 0.055, 0.835, "dense training priors", color=mix(MUTED, fade), size=7)
        label(fig, 0.945, 0.835, "few training priors", color=mix(MUTED, fade), size=7, ha="right")
        for i, (name, how, ratio, col) in enumerate(CONDS):
            t = np.clip(tt - i * 1.0, 0, 1.0 if i < 2 else 1.0)  # each board gets one unit of time
            appear = ease(t / 0.3) * fade
            if appear <= 0:
                continue
            rise = (1 - ease(t / 0.3)) * 0.03
            x0 = X0[i]
            mp = ease((t - 0.3) / 0.3)
            bp = ease((t - 0.55) / 0.4) * fade
            draw_board(ax, x0, BY - rise, boards[i], appear, moves[i], mix(col, fade), mp * (fade > 0.05),
                       cross=bp, legal=boards[i].is_legal(moves[i]))
            label(fig, x0, BY + BOARD_W * ASP + 0.075 - rise, name, color=mix(col, appear), size=8)
            fig.text(x0, BY + BOARD_W * ASP + 0.042 - rise, how, fontsize=9.5, color=mix(MUTED, appear))
            # centipawn-loss bar
            bp = ease((t - 0.55) / 0.4) * fade
            ax.plot([x0, x0 + BOARD_W], [0.145, 0.145], color=mix(HAIR, appear), lw=5)
            label(fig, x0, 0.095, "rel. centipawn loss", color=mix(MUTED, appear), size=7)
            if bp > 0:
                ax.plot([x0, x0 + BOARD_W * ratio / 8.0 * bp], [0.145, 0.145], color=col, lw=5)
        frames.append(grab(fig))

    PER = 38
    for k in range(3 * PER):
        frame(k / PER)
    for _ in range(60):
        frame(3.0)
    for k in range(14):
        frame(3.0, fade=1 - ease(k / 13))
    for _ in range(6):
        frame(0.0, fade=0.0)
    save_gif(frames, out, comment=CREDIT)


if __name__ == "__main__":
    main(sys.argv[1])
