#!/usr/bin/env python3
"""Generate clean, transparent-canvas animated tech-stack icon slider SVGs."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DARK = ROOT / "assets" / "slider-dark.svg"
OUT_LIGHT = ROOT / "assets" / "slider-light.svg"


def get_icons(mode: str) -> list[tuple[str, str]]:
    """Return (label, vector_markup) pairs tuned for dark or light canvas."""
    mono = "#e6edf3" if mode == "dark" else "#1f2328"
    mono_inv = "#0d1117" if mode == "dark" else "#ffffff"
    label_fill = "#8b949e" if mode == "dark" else "#57606a"
    _ = label_fill

    return [
        (
            "TypeScript",
            '<rect x="-14" y="-14" width="28" height="28" rx="5" fill="#3178c6"/>'
            '<text x="11" y="10" text-anchor="end" fill="#ffffff" font-family="system-ui,sans-serif" font-size="13" font-weight="800">TS</text>',
        ),
        (
            "JavaScript",
            '<rect x="-14" y="-14" width="28" height="28" rx="5" fill="#f7df1e"/>'
            '<text x="11" y="10" text-anchor="end" fill="#0f172a" font-family="system-ui,sans-serif" font-size="13" font-weight="800">JS</text>',
        ),
        (
            "Go",
            '<rect x="-16" y="-10" width="32" height="20" rx="10" fill="#00add8"/>'
            '<text x="0" y="4.5" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-size="12.5" font-weight="900">GO</text>',
        ),
        (
            "Java",
            '<path d="M -7 3 C -7 10, 7 10, 7 3 L 7 -3 L -7 -3 Z" fill="none" stroke="#ea580c" stroke-width="2.2" stroke-linejoin="round"/>'
            '<path d="M 7 -1 C 11 -1, 11 4, 7 4" fill="none" stroke="#ea580c" stroke-width="2"/>'
            '<path d="M -9 12 Q 0 14 9 12" fill="none" stroke="#3b82f6" stroke-width="2" stroke-linecap="round"/>'
            '<path d="M -2 -6 Q -4 -10 0 -14 M 3 -6 Q 1 -10 4 -14" fill="none" stroke="#f97316" stroke-width="1.8" stroke-linecap="round"/>',
        ),
        (
            "Python",
            '<path d="M -1 -13 C -7 -13 -8 -9 -8 -6 L -8 -2 L 1 -2 L 1 0 L -10 0 C -13 0 -14 2 -14 6 C -14 9 -12 12 -8 12 L -5 12 L -5 7 C -5 4 -3 2 0 2 L 6 2 C 8 2 9 0 9 -2 L 9 -8 C 9 -12 6 -13 -1 -13 Z" fill="#3776ab"/>'
            '<path d="M 1 13 C 7 13 8 9 8 6 L 8 2 L -1 2 L -1 0 L 10 0 C 13 0 14 -2 14 -6 C 14 -9 12 -12 8 -12 L 5 -12 L 5 -7 C 5 -4 3 -2 0 -2 L -6 -2 C -8 -2 -9 0 -9 2 L -9 8 C -9 12 -6 13 1 13 Z" fill="#ffd43b"/>'
            '<circle cx="-4" cy="-8" r="1.4" fill="#ffffff"/><circle cx="4" cy="8" r="1.4" fill="#ffffff"/>',
        ),
        (
            "C++",
            '<polygon points="0,-15 13,-7.5 13,7.5 0,15 -13,7.5 -13,-7.5" fill="#00599c"/>'
            '<text x="0" y="4" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-size="10.5" font-weight="800">C++</text>',
        ),
        (
            "Next.js",
            f'<circle cx="0" cy="0" r="14" fill="{mono}"/>'
            f'<path d="M -6 7 L -6 -7 L 7 9 M 6 -7 L 6 2" fill="none" stroke="{mono_inv}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
        ),
        (
            "Astro",
            f'<path d="M -8 4 L -2.5 -13 L 2.5 -13 L 8 4 L 3.5 4 L 0 -6 L -3.5 4 Z" fill="{mono}"/>'
            '<path d="M -3.5 6 Q 0 15 3.5 6 Q 0 9 -3.5 6 Z" fill="#ff5d01"/>',
        ),
        (
            "Hono",
            '<path d="M 0 -14 C 7 -8, 12 -1, 9 7 C 7 12, 2 14, 0 14 C -6 14, -10 9, -9 2 C -8 -3, -4 -5, -3 -8 C -1 -6, 0 -11, 0 -14 Z" fill="#f97316"/>'
            '<path d="M 0 -4 C 3.5 0, 4.5 6, 0 10 C -3.5 7, -2 1, 0 -4 Z" fill="#fde047"/>',
        ),
        (
            "FastAPI",
            '<circle cx="0" cy="0" r="14" fill="#009688"/>'
            '<polygon points="2,-9 -7,1 0,1 -2,9 7,-1 0,-1" fill="#ffffff"/>',
        ),
        (
            "Spring",
            '<polygon points="0,-14 12,-7 12,7 0,14 -12,7 -12,-7" fill="#6db33f"/>'
            '<line x1="0" y1="-6" x2="0" y2="1" stroke="#ffffff" stroke-width="2.3" stroke-linecap="round"/>'
            '<path d="M -4.8 -3.2 A 6 6 0 1 0 4.8 -3.2" fill="none" stroke="#ffffff" stroke-width="2.1" stroke-linecap="round"/>',
        ),
        (
            "Cloudflare",
            '<path d="M -10 8 L 10 8 C 13 8 15 5 14 2 C 13.5 0 11.5 -0.5 9.5 -0.5 C 9 -6 4 -9 -1 -8 C -5.5 -7 -8 -3.5 -8.5 0 C -11.5 0.5 -13 3 -12.5 6 C -12 7.2 -11 8 -10 8 Z" fill="#f38020"/>',
        ),
        (
            "Kafka",
            f'<circle cx="0" cy="0" r="3.8" fill="none" stroke="{mono}" stroke-width="2.2"/>'
            f'<circle cx="0" cy="-11" r="2.8" fill="none" stroke="{mono}" stroke-width="2"/>'
            f'<circle cx="9.5" cy="6.2" r="2.8" fill="none" stroke="{mono}" stroke-width="2"/>'
            f'<circle cx="-9.5" cy="6.2" r="2.8" fill="none" stroke="{mono}" stroke-width="2"/>'
            f'<line x1="0" y1="-3.8" x2="0" y2="-8.2" stroke="{mono}" stroke-width="1.8"/>'
            f'<line x1="3.2" y1="2" x2="7" y2="4.5" stroke="{mono}" stroke-width="1.8"/>'
            f'<line x1="-3.2" y1="2" x2="-7" y2="4.5" stroke="{mono}" stroke-width="1.8"/>',
        ),
        (
            "PostgreSQL",
            '<ellipse cx="0" cy="-1" rx="10" ry="9.5" fill="none" stroke="#336791" stroke-width="2.4"/>'
            '<path d="M -7 -2 C -12 -6, -13 2, -7 5 M 7 -2 C 12 -6, 13 2, 7 5" fill="none" stroke="#336791" stroke-width="2" stroke-linecap="round"/>'
            '<path d="M 0 6 L 0 12.5 C 0 14 2.5 14 3.5 11.5" fill="none" stroke="#60a5fa" stroke-width="2.2" stroke-linecap="round"/>',
        ),
        (
            "Docker",
            '<rect x="-8" y="-9" width="4.5" height="4" rx="0.6" fill="#2496ed"/>'
            '<rect x="-2.5" y="-9" width="4.5" height="4" rx="0.6" fill="#2496ed"/>'
            '<rect x="-8" y="-4" width="4.5" height="4" rx="0.6" fill="#2496ed"/>'
            '<rect x="-2.5" y="-4" width="4.5" height="4" rx="0.6" fill="#2496ed"/>'
            '<rect x="3" y="-4" width="4.5" height="4" rx="0.6" fill="#2496ed"/>'
            '<path d="M -13 1.5 L 11 1.5 C 13 1.5 14.5 -0.5 15 -2.5 C 13.2 -3 12 -1.8 11.5 -0.5 C 10.2 7 4.5 11 -3 11 C -9.5 11 -13.5 6.8 -13 1.5 Z" fill="#2496ed"/>',
        ),
        (
            "Git",
            '<polygon points="0,-14 14,0 0,14 -14,0" fill="#f05032"/>'
            '<line x1="-3.5" y1="-6" x2="3.5" y2="1" stroke="#ffffff" stroke-width="2"/>'
            '<line x1="-1.2" y1="-3.5" x2="-1.2" y2="6" stroke="#ffffff" stroke-width="2"/>'
            '<circle cx="-1.2" cy="-3.5" r="2.2" fill="#ffffff"/>'
            '<circle cx="-1.2" cy="6" r="2.2" fill="#ffffff"/>'
            '<circle cx="4" cy="1.6" r="2.2" fill="#ffffff"/>',
        ),
    ]


def render_slider(mode: str) -> str:
    """Render pure transparent-canvas tech icon marquee with alpha edge fade."""
    icons = get_icons(mode)
    label_fill = "#8b949e" if mode == "dark" else "#57606a"
    step = 86
    loop_width = len(icons) * step

    items: list[str] = []
    for copy_idx in range(2):
        base_x = copy_idx * loop_width
        for idx, (name, icon_svg) in enumerate(icons):
            cx = base_x + idx * step + 30
            items.append(
                f'      <g transform="translate({cx}, 24)">\n'
                f"        {icon_svg}\n"
                f'        <text x="0" y="32" text-anchor="middle" fill="{label_fill}" '
                f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" '
                f'font-size="10.5" font-weight="500">{name}</text>\n'
                f"      </g>"
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 68" width="900" height="68" role="img" aria-label="Tech stack icons">
  <defs>
    <linearGradient id="alphaFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="8%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="92%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="edgeMask">
      <rect x="0" y="0" width="900" height="68" fill="url(#alphaFade)"/>
    </mask>
  </defs>

  <g mask="url(#edgeMask)">
    <g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{-loop_width} 0" dur="30s" repeatCount="indefinite"/>
{chr(10).join(items)}
    </g>
  </g>
</svg>
"""


def main() -> None:
    OUT_DARK.parent.mkdir(parents=True, exist_ok=True)
    OUT_DARK.write_text(render_slider("dark"), encoding="utf-8")
    OUT_LIGHT.write_text(render_slider("light"), encoding="utf-8")
    print(f"Wrote {OUT_DARK} and {OUT_LIGHT}")


if __name__ == "__main__":
    main()
