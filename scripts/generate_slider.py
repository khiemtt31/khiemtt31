#!/usr/bin/env python3
"""Generate an animated horizontal tech-stack icon slider SVG."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "tech-stack-slider.svg"


TECH_STACK: list[tuple[str, str, str]] = [
    (
        "TypeScript",
        "#3178c6",
        '<rect x="-12" y="-12" width="24" height="24" rx="4" fill="#3178c6"/>'
        '<text x="9.5" y="8.5" text-anchor="end" fill="#ffffff" font-family="system-ui,sans-serif" font-size="11.5" font-weight="800">TS</text>',
    ),
    (
        "JavaScript",
        "#f7df1e",
        '<rect x="-12" y="-12" width="24" height="24" rx="4" fill="#f7df1e"/>'
        '<text x="9.5" y="8.5" text-anchor="end" fill="#0f172a" font-family="system-ui,sans-serif" font-size="11.5" font-weight="800">JS</text>',
    ),
    (
        "Go",
        "#00add8",
        '<rect x="-13" y="-9" width="26" height="18" rx="9" fill="#00add8"/>'
        '<text x="0" y="4" text-anchor="middle" fill="#06131f" font-family="system-ui,sans-serif" font-size="11" font-weight="900">GO</text>',
    ),
    (
        "Java",
        "#f97316",
        '<path d="M -6 3 C -6 9, 6 9, 6 3 L 6 -2 L -6 -2 Z" fill="none" stroke="#f97316" stroke-width="2" stroke-linejoin="round"/>'
        '<path d="M 6 -1 C 10 -1, 10 3, 6 3" fill="none" stroke="#f97316" stroke-width="1.8"/>'
        '<path d="M -8 10 Q 0 12 8 10" fill="none" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M -2 -5 Q -4 -9 0 -12 M 3 -5 Q 1 -9 4 -12" fill="none" stroke="#fb923c" stroke-width="1.6" stroke-linecap="round"/>',
    ),
    (
        "Python",
        "#38bdf8",
        '<path d="M -1 -11 C -6 -11 -7 -8 -7 -5 L -7 -2 L 1 -2 L 1 0 L -9 0 C -11 0 -12 2 -12 5 C -12 8 -10 10 -7 10 L -5 10 L -5 6 C -5 3 -3 2 0 2 L 5 2 C 7 2 8 0 8 -2 L 8 -7 C 8 -10 5 -11 -1 -11 Z" fill="#3776ab"/>'
        '<path d="M 1 11 C 6 11 7 8 7 5 L 7 2 L -1 2 L -1 0 L 9 0 C 11 0 12 -2 12 -5 C 12 -8 10 -10 7 -10 L 5 -10 L 5 -6 C 5 -3 3 -2 0 -2 L -5 -2 C -7 -2 -8 0 -8 2 L -8 7 C -8 10 -5 11 1 11 Z" fill="#ffd43b"/>'
        '<circle cx="-3.5" cy="-7" r="1.2" fill="#0f172a"/><circle cx="3.5" cy="7" r="1.2" fill="#0f172a"/>',
    ),
    (
        "C++",
        "#3b82f6",
        '<polygon points="0,-13 11,-6.5 11,6.5 0,13 -11,6.5 -11,-6.5" fill="#00599c" stroke="#60a5fa" stroke-width="1"/>'
        '<text x="0" y="3.5" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-size="9.5" font-weight="800">C++</text>',
    ),
    (
        "Next.js",
        "#e2e8f0",
        '<circle cx="0" cy="0" r="12" fill="#020617" stroke="#e2e8f0" stroke-width="1.5"/>'
        '<path d="M -5 6 L -5 -6 L 6 8 M 5 -6 L 5 2" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    ),
    (
        "Astro",
        "#ff5d01",
        '<path d="M -7 4 L -2 -11 L 2 -11 L 7 4 L 3 4 L 0 -5 L -3 4 Z" fill="#f8fafc"/>'
        '<path d="M -3 6 Q 0 13 3 6 Q 0 8 -3 6 Z" fill="#ff5d01"/>',
    ),
    (
        "Hono",
        "#fb923c",
        '<path d="M 0 -12 C 6 -7, 10 -1, 8 6 C 6 10, 2 12, 0 12 C -5 12, -9 8, -8 2 C -7 -2, -4 -4, -3 -7 C -1 -5, 0 -9, 0 -12 Z" fill="#f97316"/>'
        '<path d="M 0 -3 C 3 0, 4 5, 0 9 C -3 6, -2 1, 0 -3 Z" fill="#fde047"/>',
    ),
    (
        "FastAPI",
        "#14b8a6",
        '<circle cx="0" cy="0" r="12" fill="#009688"/>'
        '<polygon points="2,-8 -6,1 0,1 -2,8 6,-1 0,-1" fill="#ffffff"/>',
    ),
    (
        "Spring Boot",
        "#6db33f",
        '<polygon points="0,-12 10.5,-6 10.5,6 0,12 -10.5,6 -10.5,-6" fill="#6db33f"/>'
        '<line x1="0" y1="-5" x2="0" y2="1" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M -4.2 -2.8 A 5.2 5.2 0 1 0 4.2 -2.8" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>',
    ),
    (
        "Cloudflare",
        "#f38020",
        '<path d="M -8 7 L 8 7 C 11 7 12.5 4.5 11.5 2 C 11 0.5 9.5 0 8 0 C 7.5 -4.5 3.5 -7.5 -1 -6.5 C -4.5 -5.8 -6.5 -3 -7 0 C -9.5 0.5 -11 2.5 -10.5 5 C -10.2 6.2 -9.2 7 -8 7 Z" fill="#f38020"/>'
        '<path d="M 6 7 L 11 7 C 12.5 7 13.5 5.5 13 4 C 12.6 3 11.5 2.5 10.2 2.8" fill="none" stroke="#fdba74" stroke-width="1.6" stroke-linecap="round"/>',
    ),
    (
        "Kafka",
        "#a78bfa",
        '<circle cx="0" cy="0" r="3.4" fill="none" stroke="#e2e8f0" stroke-width="2"/>'
        '<circle cx="0" cy="-9.5" r="2.6" fill="none" stroke="#38bdf8" stroke-width="1.8"/>'
        '<circle cx="8.2" cy="5.5" r="2.6" fill="none" stroke="#34d399" stroke-width="1.8"/>'
        '<circle cx="-8.2" cy="5.5" r="2.6" fill="none" stroke="#a78bfa" stroke-width="1.8"/>'
        '<line x1="0" y1="-3.4" x2="0" y2="-6.9" stroke="#e2e8f0" stroke-width="1.6"/>'
        '<line x1="2.9" y1="1.8" x2="6" y2="4" stroke="#e2e8f0" stroke-width="1.6"/>'
        '<line x1="-2.9" y1="1.8" x2="-6" y2="4" stroke="#e2e8f0" stroke-width="1.6"/>',
    ),
    (
        "PostgreSQL",
        "#60a5fa",
        '<ellipse cx="0" cy="-1" rx="9" ry="8.5" fill="none" stroke="#60a5fa" stroke-width="2"/>'
        '<path d="M -6 -2 C -10 -5, -11 2, -6 4 M 6 -2 C 10 -5, 11 2, 6 4" fill="none" stroke="#60a5fa" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M 0 5 L 0 11 C 0 12 2 12 3 10" fill="none" stroke="#93c5fd" stroke-width="2" stroke-linecap="round"/>'
        '<circle cx="-3" cy="-2" r="1.2" fill="#e2e8f0"/><circle cx="3" cy="-2" r="1.2" fill="#e2e8f0"/>',
    ),
    (
        "Docker",
        "#2496ed",
        '<rect x="-7" y="-8" width="4" height="3.5" rx="0.6" fill="#38bdf8"/>'
        '<rect x="-2" y="-8" width="4" height="3.5" rx="0.6" fill="#38bdf8"/>'
        '<rect x="-7" y="-3.5" width="4" height="3.5" rx="0.6" fill="#2496ed"/>'
        '<rect x="-2" y="-3.5" width="4" height="3.5" rx="0.6" fill="#2496ed"/>'
        '<rect x="3" y="-3.5" width="4" height="3.5" rx="0.6" fill="#2496ed"/>'
        '<path d="M -11 1.5 L 9 1.5 C 11 1.5 12.5 -0.5 13 -2 C 11.5 -2.5 10.5 -1.5 10 -0.5 C 9 6 4 9.5 -2.5 9.5 C -8 9.5 -11.5 6 -11 1.5 Z" fill="#2496ed"/>',
    ),
    (
        "Git",
        "#f05032",
        '<polygon points="0,-12 12,0 0,12 -12,0" fill="#f05032"/>'
        '<line x1="-3" y1="-5" x2="3" y2="1" stroke="#ffffff" stroke-width="1.8"/>'
        '<line x1="-1" y1="-3" x2="-1" y2="5" stroke="#ffffff" stroke-width="1.8"/>'
        '<circle cx="-1" cy="-3" r="1.9" fill="#ffffff"/>'
        '<circle cx="-1" cy="5" r="1.9" fill="#ffffff"/>'
        '<circle cx="3.5" cy="1.5" r="1.9" fill="#ffffff"/>',
    ),
]


def render_pill(name: str, accent: str, icon_svg: str, x: int, y: int) -> str:
    """Render one tech stack pill at (x, y)."""
    return f"""    <g transform="translate({x}, {y})">
      <rect x="0" y="0" width="132" height="52" rx="11" fill="#111827" stroke="#1f2937" stroke-width="1.2"/>
      <rect x="0" y="0" width="132" height="2" rx="1" fill="{accent}" opacity="0.65"/>
      <g transform="translate(24, 26)">
        {icon_svg}
      </g>
      <text x="44" y="30" fill="#e2e8f0" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12" font-weight="600">{name}</text>
    </g>"""


def generate_slider_svg() -> str:
    """Build seamless looping horizontal tech stack marquee SVG."""
    step = 146
    loop_width = len(TECH_STACK) * step
    pills: list[str] = []
    # Render two identical contiguous sets for seamless infinite marquee wrap
    for copy_idx in range(2):
        offset_x = copy_idx * loop_width
        for idx, (name, accent, icon_svg) in enumerate(TECH_STACK):
            pills.append(render_pill(name, accent, icon_svg, offset_x + idx * step, 42))

    pills_markup = "\n".join(pills)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 112" width="920" height="112" role="img" aria-label="Tech Stack Slider">
  <defs>
    <linearGradient id="sliderBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="50%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#0b101b"/>
    </linearGradient>
    <linearGradient id="fadeLeft" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0b101b" stop-opacity="1"/>
      <stop offset="100%" stop-color="#0b101b" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fadeRight" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0b101b" stop-opacity="0"/>
      <stop offset="100%" stop-color="#0b101b" stop-opacity="1"/>
    </linearGradient>
    <clipPath id="sliderClip">
      <rect x="1" y="1" width="918" height="110" rx="14"/>
    </clipPath>
    <clipPath id="trackClip">
      <rect x="16" y="34" width="888" height="68"/>
    </clipPath>
  </defs>

  <g clip-path="url(#sliderClip)">
    <rect width="920" height="112" fill="url(#sliderBg)"/>

    <!-- Header bar -->
    <circle cx="26" cy="21" r="3.5" fill="#38bdf8"/>
    <text x="38" y="25" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.8" font-weight="700" letter-spacing="1.4">TECH STACK &amp; CORE TOOLS</text>
    <text x="898" y="25" text-anchor="end" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">16 technologies</text>

    <!-- Scrolling icon track -->
    <g clip-path="url(#trackClip)">
      <g>
        <animateTransform attributeName="transform" type="translate" from="16 0" to="{16 - loop_width} 0" dur="34s" repeatCount="indefinite"/>
{pills_markup}
      </g>
    </g>

    <!-- Edge fade masks -->
    <rect x="14" y="34" width="54" height="68" fill="url(#fadeLeft)"/>
    <rect x="852" y="34" width="54" height="68" fill="url(#fadeRight)"/>
  </g>

  <rect x="1" y="1" width="918" height="110" rx="14" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>
"""


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(generate_slider_svg(), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
