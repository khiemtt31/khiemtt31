#!/usr/bin/env python3
"""Generate clean, transparent-canvas 3D & 2D animated hero SVGs (dark & light variants)."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DARK = ROOT / "assets" / "hero-dark.svg"
OUT_LIGHT = ROOT / "assets" / "hero-light.svg"


THEMES = {
    "dark": {
        "text_primary": "#f0f6fc",
        "text_secondary": "#9da7b3",
        "text_muted": "#7d8590",
        "accent": "#58a6ff",
        "warm": "#f0883e",
        "skyline": "#21262d",
        "skyline_win": "#f2cc60",
        "desk_top": "#21262d",
        "desk_edge": "#30363d",
        "laptop_body": "#30363d",
        "laptop_screen": "#161b22",
        "code_1": "#58a6ff",
        "code_2": "#7ee787",
        "code_3": "#d2a8ff",
        "hair": "#161b22",
        "hoodie": "#1f2937",
        "hoodie_stroke": "#4b5563",
        "cup": "#e6edf3",
        "steam": "#8b949e",
        "poly_edge": "#58a6ff",
        "poly_rgb": (45, 130, 220),
        "ring_stroke": "#7d8590",
    },
    "light": {
        "text_primary": "#1f2328",
        "text_secondary": "#57606a",
        "text_muted": "#6e7781",
        "accent": "#0969da",
        "warm": "#cf222e",
        "skyline": "#eaeef2",
        "skyline_win": "#d4a72c",
        "desk_top": "#d0d7de",
        "desk_edge": "#afb8c1",
        "laptop_body": "#8c959f",
        "laptop_screen": "#1f2328",
        "code_1": "#79c0ff",
        "code_2": "#7ee787",
        "code_3": "#ffa657",
        "hair": "#24292f",
        "hoodie": "#32383f",
        "hoodie_stroke": "#57606a",
        "cup": "#ffffff",
        "steam": "#6e7781",
        "poly_edge": "#0969da",
        "poly_rgb": (25, 110, 210),
        "ring_stroke": "#8c959f",
    },
}


def rotate_point(
    x: float, y: float, z: float, ax: float, ay: float, az: float
) -> tuple[float, float, float]:
    """Rotate a 3D point around X, Y, then Z axes (radians)."""
    cy, sy = math.cos(ax), math.sin(ax)
    y, z = y * cy - z * sy, y * sy + z * cy
    cx, sx = math.cos(ay), math.sin(ay)
    x, z = x * cx + z * sx, -x * sx + z * cx
    cz, sz = math.cos(az), math.sin(az)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def project(
    x: float, y: float, z: float, cx: float, cy: float, fov: float = 175.0, dist: float = 4.0
) -> tuple[float, float, float]:
    """Perspective-project a 3D coordinate to 2D canvas."""
    factor = fov / (dist - z)
    return cx + x * factor, cy - y * factor, z


def build_3d_polyhedron(cx: float, cy: float, theme: dict[str, str], frames: int = 36) -> str:
    """Build a smoothly rotating 3D faceted octahedron + orbital ellipse."""
    scale = 0.72
    verts = [
        (0.0, scale * 1.28, 0.0),
        (scale, 0.0, 0.0),
        (0.0, 0.0, scale),
        (-scale, 0.0, 0.0),
        (0.0, 0.0, -scale),
        (0.0, -scale * 1.28, 0.0),
    ]
    faces = [
        (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1),
        (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4),
    ]
    edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (5, 1), (5, 2), (5, 3), (5, 4),
        (1, 2), (2, 3), (3, 4), (4, 1),
    ]

    angles = [2.0 * math.pi * i / frames for i in range(frames + 1)]
    face_pts: list[list[str]] = [[] for _ in faces]
    face_ops: list[list[str]] = [[] for _ in faces]
    face_cols: list[list[str]] = [[] for _ in faces]
    edge_coords: list[list[tuple[str, str, str, str, str]]] = [[] for _ in edges]
    ring_pts: list[str] = []

    br, bg, bb = theme["poly_rgb"]
    for a in angles:
        rot = [rotate_point(x, y, z, 0.38, a, 0.22) for (x, y, z) in verts]
        proj = [project(x, y, z, cx, cy) for (x, y, z) in rot]

        for idx, (i, j, k) in enumerate(faces):
            p1, p2, p3 = proj[i], proj[j], proj[k]
            v1, v2, v3 = rot[i], rot[j], rot[k]
            ux, uy, uz = v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]
            vx, vy, vz = v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nx, ny, nz = nx / nlen, ny / nlen, nz / nlen

            facing = max(0.0, nz)
            light = max(0.0, nx * (-0.35) + ny * 0.65 + nz * 0.65)
            op = 0.04 + 0.24 * (facing ** 0.9)
            r = min(255, int(br + 65 * light))
            g = min(255, int(bg + 65 * light))
            b = min(255, int(bb + 45 * light))

            face_pts[idx].append(f"{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}")
            face_ops[idx].append(f"{op:.2f}")
            face_cols[idx].append(f"rgb({r},{g},{b})")

        for idx, (i, j) in enumerate(edges):
            p1, p2 = proj[i], proj[j]
            avg_z = (rot[i][2] + rot[j][2]) * 0.5
            op = 0.22 + 0.65 * max(0.0, min(1.0, (avg_z + scale) / (2.0 * scale)))
            edge_coords[idx].append((f"{p1[0]:.1f}", f"{p1[1]:.1f}", f"{p2[0]:.1f}", f"{p2[1]:.1f}", f"{op:.2f}"))

        ring_step_pts: list[str] = []
        r_rad = scale * 1.48
        for s in range(29):
            theta = 2.0 * math.pi * s / 28
            rx, ry, rz = r_rad * math.cos(theta), 0.0, r_rad * math.sin(theta)
            rrx, rry, rrz = rotate_point(rx, ry, rz, -0.58 + 0.1 * math.sin(a), a * 0.5, -0.3)
            px, py, _ = project(rrx, rry, rrz, cx, cy)
            ring_step_pts.append(f"{px:.1f},{py:.1f}")
        ring_pts.append(" ".join(ring_step_pts))

    dur = "12s"
    out: list[str] = ["  <g>"]
    out.append(
        f'    <polyline points="{ring_pts[0]}" fill="none" stroke="{theme["ring_stroke"]}" '
        f'stroke-width="1.1" stroke-dasharray="4 4" opacity="0.55">'
        f'<animate attributeName="points" values="{";".join(ring_pts)}" dur="{dur}" repeatCount="indefinite"/>'
        f"</polyline>"
    )
    for idx in range(len(faces)):
        out.append(
            f'    <polygon points="{face_pts[idx][0]}" fill="{face_cols[idx][0]}" fill-opacity="{face_ops[idx][0]}">'
            f'<animate attributeName="points" values="{";".join(face_pts[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="fill-opacity" values="{";".join(face_ops[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="fill" values="{";".join(face_cols[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f"</polygon>"
        )
    for idx in range(len(edges)):
        x1s = ";".join(c[0] for c in edge_coords[idx])
        y1s = ";".join(c[1] for c in edge_coords[idx])
        x2s = ";".join(c[2] for c in edge_coords[idx])
        y2s = ";".join(c[3] for c in edge_coords[idx])
        ops = ";".join(c[4] for c in edge_coords[idx])
        out.append(
            f'    <line x1="{edge_coords[idx][0][0]}" y1="{edge_coords[idx][0][1]}" '
            f'x2="{edge_coords[idx][0][2]}" y2="{edge_coords[idx][0][3]}" '
            f'stroke="{theme["poly_edge"]}" stroke-width="1.35" stroke-linecap="round" stroke-opacity="{edge_coords[idx][0][4]}">'
            f'<animate attributeName="x1" values="{x1s}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{y1s}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{x2s}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{y2s}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="{ops}" dur="{dur}" repeatCount="indefinite"/>'
            f"</line>"
        )
    out.append("  </g>")
    return "\n".join(out)


def render_hero(mode: str) -> str:
    """Render clean transparent-canvas hero SVG for dark or light mode."""
    t = THEMES[mode]
    poly_3d = build_3d_polyhedron(cx=812.0, cy=78.0, theme=t)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 250" width="900" height="250" role="img" aria-label="Tran Trong Khiem — Software Engineer from Vietnam">
  <defs>
    <clipPath id="screenClip">
      <rect x="615" y="122" width="76" height="48" rx="3"/>
    </clipPath>
    <clipPath id="sceneClip">
      <rect x="490" y="16" width="396" height="218" rx="12"/>
    </clipPath>
  </defs>

  <!-- Left Editorial Identity (No card border, no fake terminal, no status dots) -->
  <g transform="translate(8, 44)">
    <!-- Minimal Vietnam Flag + Location -->
    <rect x="0" y="0" width="18" height="12" rx="2" fill="#da251d"/>
    <polygon points="9,2.4 9.9,5.1 12.7,5.1 10.4,6.7 11.3,9.4 9,7.8 6.7,9.4 7.6,6.7 5.3,5.1 8.1,5.1" fill="#ffcd00"/>
    <text x="26" y="10" fill="{t['text_muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="500">Ho Chi Minh City, Vietnam</text>

    <!-- Display Name -->
    <text x="0" y="56" fill="{t['text_primary']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="34" font-weight="700" letter-spacing="-0.6">Tran Trong Khiem</text>

    <!-- Concise Role & Bio -->
    <text x="0" y="92" fill="{t['text_secondary']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="16" font-weight="400">Software Engineer building backend systems,</text>
    <text x="0" y="116" fill="{t['text_secondary']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="16" font-weight="400">developer tooling, and web products.</text>

    <!-- Quiet Tech Summary Line -->
    <text x="0" y="158" fill="{t['text_muted']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5">TypeScript · Go · Java · Python · Distributed Systems</text>
  </g>

  <!-- Right 2D & 3D Animated Illustration -->
  <g clip-path="url(#sceneClip)">
    <!-- Minimalist Vietnam Skyline Silhouette (Landmark 81 & Saigon towers) -->
    <g fill="{t['skyline']}">
      <rect x="512" y="138" width="22" height="72"/>
      <rect x="540" y="114" width="28" height="96"/>
      <polygon points="576,210 576,102 590,88 604,102 604,210"/>
      <path d="M 622 210 L 622 104 L 628 92 L 628 74 L 633 58 L 633 38 L 635 22 L 637 38 L 637 58 L 642 74 L 642 92 L 648 104 L 648 210 Z"/>
      <rect x="658" y="128" width="26" height="82"/>
      <rect x="692" y="144" width="32" height="66"/>
      <rect x="732" y="118" width="24" height="92"/>
    </g>
    <!-- Subtle warm city window accents -->
    <g fill="{t['skyline_win']}" opacity="0.55">
      <rect x="548" y="126" width="3" height="4"/><rect x="556" y="126" width="3" height="4"/>
      <rect x="631" y="96" width="3" height="5"/><rect x="636" y="84" width="3" height="5"/>
      <rect x="665" y="138" width="3" height="4"/><rect x="739" y="130" width="3" height="4"/>
    </g>

    <!-- Gentle 2D drifting clouds -->
    <g fill="{t['skyline']}" opacity="0.75">
      <path d="M 520 56 C 526 50, 536 50, 542 56 L 552 56 C 556 56, 558 60, 554 62 L 516 62 C 512 62, 514 56, 520 56 Z">
        <animateTransform attributeName="transform" type="translate" values="0 0; 18 0; 0 0" dur="14s" repeatCount="indefinite"/>
      </path>
      <path d="M 684 44 C 689 39, 697 39, 702 44 L 710 44 C 713 44, 715 48, 711 50 L 680 50 C 677 50, 679 44, 684 44 Z">
        <animateTransform attributeName="transform" type="translate" values="0 0; -16 0; 0 0" dur="16s" repeatCount="indefinite"/>
      </path>
    </g>

    <!-- 3D Rotating Faceted Octahedron -->
{poly_3d}

    <!-- Clean 2D Desk -->
    <rect x="524" y="198" width="278" height="8" rx="4" fill="{t['desk_top']}"/>
    <rect x="536" y="206" width="254" height="3" rx="1.5" fill="{t['desk_edge']}" opacity="0.55"/>

    <!-- Monitor & Code Window -->
    <rect x="610" y="117" width="86" height="58" rx="6" fill="{t['laptop_body']}"/>
    <rect x="615" y="122" width="76" height="48" rx="3" fill="{t['laptop_screen']}"/>
    <rect x="649" y="175" width="8" height="17" fill="{t['laptop_body']}"/>
    <rect x="637" y="192" width="32" height="6" rx="3" fill="{t['desk_edge']}"/>

    <!-- Animated 2D Scrolling Code on Monitor -->
    <g clip-path="url(#screenClip)">
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 0; 0 -22; 0 0" dur="6s" repeatCount="indefinite"/>
        <rect x="621" y="128" width="26" height="3.5" rx="1.5" fill="{t['code_2']}"/>
        <rect x="651" y="128" width="18" height="3.5" rx="1.5" fill="{t['code_1']}"/>
        <rect x="626" y="136" width="38" height="3" rx="1.5" fill="#8b949e"/>
        <rect x="626" y="143" width="22" height="3" rx="1.5" fill="{t['code_3']}"/>
        <rect x="652" y="143" width="24" height="3" rx="1.5" fill="{t['code_1']}"/>
        <rect x="621" y="150" width="46" height="3" rx="1.5" fill="{t['code_2']}"/>
        <rect x="626" y="157" width="30" height="3" rx="1.5" fill="#8b949e"/>
        <rect x="621" y="164" width="40" height="3" rx="1.5" fill="{t['code_1']}"/>
        <rect x="626" y="171" width="28" height="3" rx="1.5" fill="{t['code_3']}"/>
        <rect x="621" y="178" width="44" height="3" rx="1.5" fill="{t['code_2']}"/>
      </g>
    </g>

    <!-- Vietnamese Ca Phe Phin Cup + 2D Rising Steam -->
    <g transform="translate(744, 188)">
      <!-- Saucer & Glass/Cup -->
      <rect x="-11" y="8" width="22" height="2.5" rx="1.2" fill="{t['desk_edge']}"/>
      <rect x="-7" y="-5" width="14" height="13" rx="2" fill="{t['cup']}" stroke="{t['desk_edge']}" stroke-width="1"/>
      <rect x="-7" y="1" width="14" height="7" rx="1.5" fill="#6f4e37"/>
      <!-- Phin Brewer Top -->
      <rect x="-8.5" y="-12" width="17" height="7" rx="1" fill="{t['desk_edge']}"/>
      <line x1="-10" y1="-12" x2="10" y2="-12" stroke="{t['text_muted']}" stroke-width="1.5" stroke-linecap="round"/>
      <!-- Steam wisps -->
      <path d="M -3 -16 Q -6 -22 -2 -28" fill="none" stroke="{t['steam']}" stroke-width="1.3" stroke-linecap="round">
        <animateTransform attributeName="transform" type="translate" values="0 0; 0 -5; 0 0" dur="3s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.65;0.15;0.65" dur="3s" repeatCount="indefinite"/>
      </path>
      <path d="M 3 -17 Q 6 -23 2 -30" fill="none" stroke="{t['steam']}" stroke-width="1.3" stroke-linecap="round">
        <animateTransform attributeName="transform" type="translate" values="0 -2; 0 -7; 0 -2" dur="3.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.2;0.65;0.2" dur="3.6s" repeatCount="indefinite"/>
      </path>
    </g>

    <!-- Minimalist 2D SWE Character Portrait -->
    <g transform="translate(566, 166)">
      <animateTransform attributeName="transform" type="translate" values="566 166; 566 164.5; 566 166" dur="4s" repeatCount="indefinite"/>
      <!-- Torso / Hoodie -->
      <path d="M -28 32 C -26 8, -14 2, 0 2 C 14 2, 26 8, 28 32 Z" fill="{t['hoodie']}" stroke="{t['hoodie_stroke']}" stroke-width="1"/>
      <!-- Neck & Head -->
      <rect x="-4.5" y="-5" width="9" height="9" rx="4" fill="#e8b896"/>
      <circle cx="0" cy="-19" r="16" fill="#f0c4a3"/>
      <!-- Hair -->
      <path d="M -16 -21 C -17 -38, 16 -40, 17 -21 C 14 -27, 7 -30, 0 -28 C -6 -27, -12 -28, -16 -21 Z" fill="{t['hair']}"/>
      <!-- Glasses -->
      <rect x="-11" y="-21" width="8.5" height="5.5" rx="1.5" fill="none" stroke="{t['text_secondary']}" stroke-width="1.3"/>
      <rect x="2.5" y="-21" width="8.5" height="5.5" rx="1.5" fill="none" stroke="{t['text_secondary']}" stroke-width="1.3"/>
      <line x1="-2.5" y1="-18.5" x2="2.5" y2="-18.5" stroke="{t['text_secondary']}" stroke-width="1.1"/>
      <!-- Headphones -->
      <path d="M -17 -20 C -19 -39, 19 -39, 17 -20" fill="none" stroke="{t['text_muted']}" stroke-width="2.6"/>
      <rect x="-19.5" y="-24" width="5" height="11" rx="2.5" fill="{t['laptop_body']}" stroke="{t['accent']}" stroke-width="1"/>
      <rect x="14.5" y="-24" width="5" height="11" rx="2.5" fill="{t['laptop_body']}" stroke="{t['accent']}" stroke-width="1"/>
      <!-- Subtle typing hands -->
      <ellipse cx="18" cy="28" rx="5.5" ry="3" fill="#e8b896">
        <animateTransform attributeName="transform" type="translate" values="0 0; 2 -1.5; 0 0" dur="0.55s" repeatCount="indefinite"/>
      </ellipse>
    </g>
  </g>
</svg>
"""


def main() -> None:
    OUT_DARK.parent.mkdir(parents=True, exist_ok=True)
    OUT_DARK.write_text(render_hero("dark"), encoding="utf-8")
    OUT_LIGHT.write_text(render_hero("light"), encoding="utf-8")
    print(f"Wrote {OUT_DARK} and {OUT_LIGHT}")


if __name__ == "__main__":
    main()
