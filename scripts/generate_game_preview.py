#!/usr/bin/env python3
"""Generate transparent-canvas animated Snake preview SVGs for README.md."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DARK_OUT = ROOT / "assets" / "game-preview-dark.svg"
LIGHT_OUT = ROOT / "assets" / "game-preview-light.svg"

THEMES = {
    "dark": {
        "cell_fill": "#161b22",
        "cell_stroke": "#30363d",
        "head": "#3fb950",
        "body": "#238636",
        "food": "#f85149",
        "title": "#e6edf3",
        "muted": "#8b949e",
        "cta_bg": "#21262d",
        "cta_border": "#30363d",
        "cta_text": "#58a6ff",
    },
    "light": {
        "cell_fill": "#f6f8fa",
        "cell_stroke": "#d0d7de",
        "head": "#1a7f37",
        "body": "#2da44e",
        "food": "#cf222e",
        "title": "#1f2328",
        "muted": "#57606a",
        "cta_bg": "#f6f8fa",
        "cta_border": "#d0d7de",
        "cta_text": "#0969da",
    },
}

# Closed 12-cell perimeter loop inside a 14x5 grid (cols 2..11, rows 1..3)
LOOP_CELLS = [
    (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1), (8, 1), (9, 1), (10, 1), (11, 1),
    (11, 2), (11, 3),
    (10, 3), (9, 3), (8, 3), (7, 3), (6, 3), (5, 3), (4, 3), (3, 3), (2, 3),
    (2, 2),
]


def render_preview(mode: str) -> str:
    """Render clean transparent-canvas animated Snake board preview."""
    t = THEMES[mode]
    cols, rows = 14, 5
    cell = 20
    pitch = 24
    grid_x0 = 510
    grid_y0 = 14

    cells_svg: list[str] = []
    for r in range(rows):
        for c in range(cols):
            x = grid_x0 + c * pitch
            y = grid_y0 + r * pitch
            cells_svg.append(
                f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4" '
                f'fill="{t["cell_fill"]}" stroke="{t["cell_stroke"]}" stroke-opacity="0.5" stroke-width="0.8"/>'
            )

    # Compute seamless discrete/smooth segment positions along the closed loop
    n = len(LOOP_CELLS)
    dur = "5.5s"
    snake_len = 5
    segs_svg: list[str] = []
    for seg_idx in range(snake_len):
        xs: list[str] = []
        ys: list[str] = []
        for step in range(n + 1):
            c, r = LOOP_CELLS[(step - seg_idx) % n]
            xs.append(str(grid_x0 + c * pitch + 2))
            ys.append(str(grid_y0 + r * pitch + 2))
        col = t["head"] if seg_idx == 0 else t["body"]
        op = "1" if seg_idx == 0 else f"{1.0 - seg_idx * 0.11:.2f}"
        segs_svg.append(
            f'  <rect x="{xs[0]}" y="{ys[0]}" width="{cell - 4}" height="{cell - 4}" rx="4.5" fill="{col}" opacity="{op}">\n'
            f'    <animate attributeName="x" values="{";".join(xs)}" dur="{dur}" calcMode="discrete" repeatCount="indefinite"/>\n'
            f'    <animate attributeName="y" values="{";".join(ys)}" dur="{dur}" calcMode="discrete" repeatCount="indefinite"/>\n'
            f"  </rect>"
        )

    # Food dot pulsing softly on the loop
    fx = grid_x0 + 8 * pitch + cell / 2
    fy = grid_y0 + 1 * pitch + cell / 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 868 148" width="868" height="148" role="img" aria-label="Playable Snake mini-game preview">
  <!-- Left Editorial Prompt -->
  <g transform="translate(8, 28)">
    <text x="0" y="16" fill="{t['title']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="18" font-weight="600">Snake</text>
    <text x="0" y="42" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13.5">Play directly in the browser with WASD, arrow keys, or touch.</text>
    <g transform="translate(0, 62)">
      <rect x="0" y="0" width="112" height="32" rx="6" fill="{t['cta_bg']}" stroke="{t['cta_border']}" stroke-width="1"/>
      <text x="56" y="20.5" text-anchor="middle" fill="{t['cta_text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="600">Play now ↗</text>
    </g>
  </g>

  <!-- Right Minimal Animated Board -->
{chr(10).join(cells_svg)}
  <circle cx="{fx:.1f}" cy="{fy:.1f}" r="6" fill="{t['food']}">
    <animate attributeName="r" values="5.2;6.8;5.2" dur="1.6s" repeatCount="indefinite"/>
  </circle>
{chr(10).join(reversed(segs_svg))}
</svg>
"""


def main() -> None:
    DARK_OUT.parent.mkdir(parents=True, exist_ok=True)
    DARK_OUT.write_text(render_preview("dark"), encoding="utf-8")
    LIGHT_OUT.write_text(render_preview("light"), encoding="utf-8")
    print(f"Wrote {DARK_OUT} and {LIGHT_OUT}")


if __name__ == "__main__":
    main()
