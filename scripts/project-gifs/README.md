# Project animations

Scripts that generate the animated previews shown in the publications section
(`public/gifs/`). Each script writes two files:

- `<name>.gif`: 768 px preview, shown in the publication card
- `<name>-hd.gif`: 1920 × 1080, loaded when the preview is opened full size

| Script | Output | Project |
|---|---|---|
| `tarl.py` | `tarl.gif` | Target-Aligned Reinforcement Learning |
| `chess_llm.py` | `chess_llm.gif` | Disentangling generalization and memorization in LLMs using chess |
| `sme.py` | `sme.gif` | Synthetic Monitoring Environments |
| `reaper.py` | `reaper.gif` | Reliability-adjusted Prioritized Experience Replay |
| `codesign.py` | `codesign.gif` | Co-design Gym |

## Regenerate

```sh
pip install numpy matplotlib pillow chess   # chess only needed for chess_llm.py
# chess_llm.py also needs `rsvg-convert` (librsvg, e.g. `brew install librsvg`)
cd scripts/project-gifs
for f in tarl chess_llm sme reaper codesign; do python3 $f.py ../../public/gifs/$f.gif; done
```

Shared style (palette, fonts, GIF writer) lives in `common.py`.

## Third-party credits

**Chess pieces** (used in `chess_llm.gif` / `chess_llm-hd.gif`):
the "cburnett" piece set by Colin M.L. Burnett, as bundled with
[python-chess](https://github.com/niklasf/python-chess) (`chess.svg`).
Source: <https://commons.wikimedia.org/wiki/Category:SVG_chess_pieces>.
The set is offered by its author under several licences (see the individual
files on Wikimedia Commons, e.g. *Chess klt45.svg*); check there which one
applies to your use. The pieces were recoloured to the site palette for these
animations. The same credit is embedded as a comment in both chess GIF files.
