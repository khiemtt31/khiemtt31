#!/usr/bin/env python3
"""Generate the 3D & 2D animated SWE-from-Vietnam hero SVG banner."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "hero-swe-vietnam.svg"


def rotate_point(
    x: float, y: float, z: float, ax: float, ay: float, az: float
) -> tuple[float, float, float]:
    """Rotate a 3D point around X, Y, then Z axes (radians)."""
    # X rotation
    cy, sy = math.cos(ax), math.sin(ax)
    y, z = y * cy - z * sy, y * sy + z * cy
    # Y rotation
    cx, sx = math.cos(ay), math.sin(ay)
    x, z = x * cx + z * sx, -x * sx + z * cx
    # Z rotation
    cz, sz = math.cos(az), math.sin(az)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def project(
    x: float, y: float, z: float, cx: float, cy: float, fov: float = 280.0, dist: float = 4.2
) -> tuple[float, float, float]:
    """Perspective-project a 3D point onto 2D SVG canvas coordinates."""
    factor = fov / (dist - z)
    return cx + x * factor, cy - y * factor, z


def build_octahedron_elements(cx: float, cy: float, scale: float = 0.85, frames: int = 36) -> str:
    """Create SMIL-animated 3D rotating octahedron faces, wireframe, and orbital ring."""
    verts = [
        (0.0, scale * 1.25, 0.0),
        (scale, 0.0, 0.0),
        (0.0, 0.0, scale),
        (-scale, 0.0, 0.0),
        (0.0, 0.0, -scale),
        (0.0, -scale * 1.25, 0.0),
    ]
    faces = [
        (0, 1, 2),
        (0, 2, 3),
        (0, 3, 4),
        (0, 4, 1),
        (5, 2, 1),
        (5, 3, 2),
        (5, 4, 3),
        (5, 1, 4),
    ]
    edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (5, 1), (5, 2), (5, 3), (5, 4),
        (1, 2), (2, 3), (3, 4), (4, 1),
    ]

    # Sample angles evenly for seamless 0..2pi loop (last frame equals first frame)
    angles = [2.0 * math.pi * i / frames for i in range(frames + 1)]
    tilt_x = 0.42
    tilt_z = 0.24

    face_points_anim: list[list[str]] = [[] for _ in faces]
    face_opacity_anim: list[list[str]] = [[] for _ in faces]
    face_color_anim: list[list[str]] = [[] for _ in faces]

    edge_x1: list[list[str]] = [[] for _ in edges]
    edge_y1: list[list[str]] = [[] for _ in edges]
    edge_x2: list[list[str]] = [[] for _ in edges]
    edge_y2: list[list[str]] = [[] for _ in edges]
    edge_op: list[list[str]] = [[] for _ in edges]

    ring_pts_list: list[str] = []
    ring_steps = 28

    for a in angles:
        rot = [rotate_point(x, y, z, tilt_x, a, tilt_z) for (x, y, z) in verts]
        proj = [project(x, y, z, cx, cy, fov=185.0, dist=3.9) for (x, y, z) in rot]

        for idx, (i, j, k) in enumerate(faces):
            p1, p2, p3 = proj[i], proj[j], proj[k]
            v1, v2, v3 = rot[i], rot[j], rot[k]
            ux, uy, uz = v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]
            vx, vy, vz = v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            norm_len = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nx, ny, nz = nx / norm_len, ny / norm_len, nz / norm_len

            # Camera looks along +Z towards origin -> front face has nz > 0
            facing = max(0.0, nz)
            light = max(0.0, nx * (-0.4) + ny * 0.65 + nz * 0.65)
            # Smooth front-face opacity so zero popping happens at silhouette
            op = 0.06 + 0.34 * (facing ** 0.85)
            r = int(16 + 40 * light)
            g = int(155 + 85 * light)
            b = int(195 + 55 * light)

            pts = f"{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}"
            face_points_anim[idx].append(pts)
            face_opacity_anim[idx].append(f"{op:.2f}")
            face_color_anim[idx].append(f"rgb({r},{g},{b})")

        for idx, (i, j) in enumerate(edges):
            p1, p2 = proj[i], proj[j]
            avg_z = (rot[i][2] + rot[j][2]) * 0.5
            op = 0.25 + 0.72 * max(0.0, min(1.0, (avg_z + scale) / (2.0 * scale)))
            edge_x1[idx].append(f"{p1[0]:.1f}")
            edge_y1[idx].append(f"{p1[1]:.1f}")
            edge_x2[idx].append(f"{p2[0]:.1f}")
            edge_y2[idx].append(f"{p2[1]:.1f}")
            edge_op[idx].append(f"{op:.2f}")

        # Tilted orbital 3D ring precessing smoothly
        ring_coords: list[str] = []
        r_rad = scale * 1.48
        for s in range(ring_steps + 1):
            theta = 2.0 * math.pi * s / ring_steps
            rx, ry, rz = r_rad * math.cos(theta), 0.0, r_rad * math.sin(theta)
            rrx, rry, rrz = rotate_point(rx, ry, rz, -0.55 + 0.12 * math.sin(a), a * 0.5, -0.35)
            px, py, _ = project(rrx, rry, rrz, cx, cy, fov=185.0, dist=3.9)
            ring_coords.append(f"{px:.1f},{py:.1f}")
        ring_pts_list.append(" ".join(ring_coords))

    dur = "10s"
    parts: list[str] = ['<g id="holo-core-3d">']
    parts.append(
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="54" fill="url(#holoGlow)" opacity="0.55">'
        f'<animate attributeName="r" values="50;58;50" dur="4s" repeatCount="indefinite"/>'
        f"</circle>"
    )

    # Orbital ring behind/around crystal
    parts.append(
        f'  <polyline points="{ring_pts_list[0]}" fill="none" stroke="#38bdf8" '
        f'stroke-width="1.4" stroke-dasharray="5 4" opacity="0.72">'
        f'<animate attributeName="points" values="{";".join(ring_pts_list)}" dur="{dur}" repeatCount="indefinite"/>'
        f"</polyline>"
    )

    # Faceted 3D faces
    for idx in range(len(faces)):
        parts.append(
            f'  <polygon points="{face_points_anim[idx][0]}" fill="{face_color_anim[idx][0]}" '
            f'fill-opacity="{face_opacity_anim[idx][0]}">'
            f'<animate attributeName="points" values="{";".join(face_points_anim[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="fill-opacity" values="{";".join(face_opacity_anim[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="fill" values="{";".join(face_color_anim[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f"</polygon>"
        )

    # 3D wireframe edges
    for idx in range(len(edges)):
        parts.append(
            f'  <line x1="{edge_x1[idx][0]}" y1="{edge_y1[idx][0]}" '
            f'x2="{edge_x2[idx][0]}" y2="{edge_y2[idx][0]}" '
            f'stroke="#67e8f9" stroke-width="1.35" stroke-linecap="round" stroke-opacity="{edge_op[idx][0]}">'
            f'<animate attributeName="x1" values="{";".join(edge_x1[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{";".join(edge_y1[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{";".join(edge_x2[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{";".join(edge_y2[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="{";".join(edge_op[idx])}" dur="{dur}" repeatCount="indefinite"/>'
            f"</line>"
        )

    parts.append("</g>")
    return "\n".join(parts)


def build_isometric_cube(cx: float, cy: float, size: float, top: str, left: str, right: str, label: str, float_dur: str, float_delay: str = "0s") -> str:
    """Render an isometric 3D floating architecture cube with smooth levitation."""
    w = size * 0.866
    h = size * 0.5
    top_pts = f"0,{-size} {w},{-h} 0,0 {-w},{-h}"
    left_pts = f"{-w},{-h} 0,0 0,{size} {-w},{h}"
    right_pts = f"0,0 {w},{-h} {w},{h} 0,{size}"
    return f"""  <g transform="translate({cx:.1f}, {cy:.1f})">
    <ellipse cx="0" cy="{size + 14:.1f}" rx="{w * 0.72:.1f}" ry="4.5" fill="#020617" opacity="0.5">
      <animate attributeName="rx" values="{w * 0.72:.1f};{w * 0.55:.1f};{w * 0.72:.1f}" dur="{float_dur}" begin="{float_delay}" repeatCount="indefinite"/>
    </ellipse>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0; 0 -7; 0 0" dur="{float_dur}" begin="{float_delay}" repeatCount="indefinite"/>
      <polygon points="{top_pts}" fill="{top}" stroke="#94a3b8" stroke-opacity="0.25" stroke-width="0.8"/>
      <polygon points="{left_pts}" fill="{left}" stroke="#94a3b8" stroke-opacity="0.2" stroke-width="0.8"/>
      <polygon points="{right_pts}" fill="{right}" stroke="#94a3b8" stroke-opacity="0.2" stroke-width="0.8"/>
      <text x="0" y="{-h + 2:.1f}" text-anchor="middle" fill="#e2e8f0" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="7.5" font-weight="700">{label}</text>
    </g>
  </g>"""


def build_perspective_grid() -> str:
    """Build a 3D receding cyber-grid floor at the bottom of the hero scene."""
    lines: list[str] = ['<g id="perspective-grid" opacity="0.34">']
    vx, vy = 620.0, 175.0
    floor_top = 264.0
    floor_bottom = 350.0
    # Radial perspective rays
    for bx in range(-220, 1180, 65):
        t = (floor_top - vy) / (floor_bottom - vy)
        tx = vx + (bx - vx) * t
        lines.append(
            f'  <line x1="{tx:.1f}" y1="{floor_top:.1f}" x2="{bx:.1f}" y2="{floor_bottom:.1f}" '
            f'stroke="#22d3ee" stroke-width="0.7" stroke-opacity="0.45"/>'
        )
    # Horizontal perspective rungs with subtle forward pulse
    for idx, frac in enumerate([0.04, 0.13, 0.25, 0.42, 0.64, 0.90]):
        y = floor_top + (floor_bottom - floor_top) * frac
        op = 0.22 + 0.25 * frac
        lines.append(
            f'  <line x1="0" y1="{y:.1f}" x2="920" y2="{y:.1f}" stroke="#10b981" stroke-width="0.75" stroke-opacity="{op:.2f}">'
            f'<animate attributeName="stroke-opacity" values="{op:.2f};{min(0.85, op + 0.3):.2f};{op:.2f}" dur="3.6s" begin="{idx * 0.45:.2f}s" repeatCount="indefinite"/>'
            f"</line>"
        )
    lines.append("</g>")
    return "\n".join(lines)


def generate_hero_svg() -> str:
    """Compose the full self-contained 3D + 2D animated SVG banner."""
    holo_3d = build_octahedron_elements(cx=815.0, cy=105.0, scale=0.82, frames=36)
    cube_api = build_isometric_cube(502.0, 58.0, 17.0, "#38bdf8", "#0284c7", "#0369a1", "API", "4.2s", "0s")
    cube_cloud = build_isometric_cube(758.0, 222.0, 16.0, "#34d399", "#059669", "#047857", "SYS", "3.8s", "0.7s")
    cube_vn = build_isometric_cube(706.0, 82.0, 15.0, "#fbbf24", "#dc2626", "#991b1b", "VN", "4.6s", "1.3s")
    grid_3d = build_perspective_grid()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 350" width="920" height="350" role="img" aria-label="Khiem Hanzo Tran — Software Engineer from Vietnam">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090d16"/>
      <stop offset="55%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#0b1322"/>
    </linearGradient>
    <radialGradient id="vnGlow" cx="72%" cy="54%" r="44%">
      <stop offset="0%" stop-color="#dc2626" stop-opacity="0.22"/>
      <stop offset="48%" stop-color="#f59e0b" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="cyanGlow" cx="62%" cy="42%" r="45%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.18"/>
      <stop offset="55%" stop-color="#10b981" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="holoGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameAccent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="55%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#fbbf24"/>
    </linearGradient>
    <linearGradient id="screenGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#132238"/>
    </linearGradient>
    <linearGradient id="deskTop" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#334155"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="918" height="348" rx="18"/>
    </clipPath>
    <clipPath id="monitorLeftClip">
      <rect x="526" y="158" width="84" height="50" rx="4"/>
    </clipPath>
    <clipPath id="monitorRightClip">
      <rect x="630" y="160" width="76" height="48" rx="4"/>
    </clipPath>
  </defs>

  <g clip-path="url(#cardClip)">
    <!-- Base backdrop -->
    <rect width="920" height="350" fill="url(#bgGrad)"/>
    <rect width="920" height="350" fill="url(#vnGlow)"/>
    <rect width="920" height="350" fill="url(#cyanGlow)"/>

    <!-- Subtle starfield particles -->
    <g fill="#94a3b8">
      <circle cx="480" cy="36" r="1.2" opacity="0.6"><animate attributeName="opacity" values="0.3;0.9;0.3" dur="3.1s" repeatCount="indefinite"/></circle>
      <circle cx="565" cy="52" r="1.4" opacity="0.45"><animate attributeName="opacity" values="0.2;0.85;0.2" dur="4.3s" repeatCount="indefinite"/></circle>
      <circle cx="678" cy="34" r="1.1" opacity="0.5"><animate attributeName="opacity" values="0.25;0.8;0.25" dur="2.9s" repeatCount="indefinite"/></circle>
      <circle cx="725" cy="68" r="1.5" opacity="0.4"><animate attributeName="opacity" values="0.2;0.75;0.2" dur="3.7s" repeatCount="indefinite"/></circle>
      <circle cx="880" cy="48" r="1.3" opacity="0.55"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.4s" repeatCount="indefinite"/></circle>
      <circle cx="445" cy="82" r="1.1" opacity="0.4"><animate attributeName="opacity" values="0.15;0.7;0.15" dur="4.8s" repeatCount="indefinite"/></circle>
    </g>

    <!-- Stylized Vietnam Skyline (Saigon Landmark 81 inspired silhouette) -->
    <g id="vietnam-skyline" opacity="0.62">
      <path d="M 435 264 L 435 215 L 456 215 L 456 264 Z" fill="#162033"/>
      <path d="M 462 264 L 462 192 L 490 192 L 490 264 Z" fill="#1a2740"/>
      <path d="M 498 264 L 498 172 L 516 154 L 534 172 L 534 264 Z" fill="#152136"/>
      <!-- Landmark 81 spire silhouette -->
      <path d="M 552 264 L 552 146 L 560 132 L 560 112 L 566 96 L 566 72 L 568 52 L 570 72 L 570 96 L 576 112 L 576 132 L 584 146 L 584 264 Z" fill="#1e2d48"/>
      <path d="M 594 264 L 594 185 L 622 185 L 622 264 Z" fill="#162238"/>
      <path d="M 692 264 L 692 178 L 718 178 L 718 264 Z" fill="#1a2740"/>
      <path d="M 724 264 L 724 202 L 758 202 L 758 264 Z" fill="#141e30"/>
      <path d="M 774 264 L 774 188 L 804 174 L 814 264 Z" fill="#18243b"/>
      <path d="M 822 264 L 822 210 L 866 210 L 866 264 Z" fill="#141e30"/>
      <!-- Spire aviation light & golden windows -->
      <circle cx="568" cy="52" r="2.2" fill="#f87171">
        <animate attributeName="opacity" values="0.2;1;0.2" dur="1.8s" repeatCount="indefinite"/>
      </circle>
      <g fill="#fbbf24" opacity="0.55">
        <rect x="470" y="202" width="3" height="4"/><rect x="478" y="202" width="3" height="4"/>
        <rect x="470" y="214" width="3" height="4"/><rect x="562" y="138" width="3" height="5"/>
        <rect x="571" y="122" width="3" height="5"/><rect x="700" y="190" width="4" height="4"/>
        <rect x="734" y="214" width="3" height="4"/><rect x="786" y="196" width="3" height="4"/>
      </g>
    </g>

    <!-- 3D Receding Grid Floor -->
    {grid_3d}

    <!-- Floating 3D Isometric Architecture Cubes -->
{cube_api}
{cube_cloud}
{cube_vn}

    <!-- True 3D Rotating Hologram Polyhedron -->
    {holo_3d}

    <!-- 2D Stylized Developer Portrait & Isometric Workstation -->
    <g id="developer-scene">
      <!-- Isometric 3D Desk Slab -->
      <polygon points="482,238 698,224 762,262 522,282" fill="url(#deskTop)" stroke="#475569" stroke-width="1.2"/>
      <polygon points="482,238 522,282 522,292 482,248" fill="#1e293b"/>
      <polygon points="522,282 762,262 762,272 522,292" fill="#0f172a"/>
      <!-- Desk Neon Edge Strip -->
      <line x1="522" y1="282" x2="762" y2="262" stroke="#22d3ee" stroke-width="1.8" opacity="0.8">
        <animate attributeName="opacity" values="0.45;0.95;0.45" dur="3.2s" repeatCount="indefinite"/>
      </line>

      <!-- Dual Monitors -->
      <!-- Left IDE Monitor -->
      <rect x="522" y="154" width="92" height="58" rx="6" fill="#090d16" stroke="#38bdf8" stroke-width="1.4"/>
      <rect x="526" y="158" width="84" height="50" rx="4" fill="url(#screenGlow)"/>
      <rect x="563" y="212" width="10" height="16" fill="#334155"/>
      <ellipse cx="568" cy="230" rx="18" ry="4" fill="#1e293b"/>
      <g clip-path="url(#monitorLeftClip)">
        <g>
          <animateTransform attributeName="transform" type="translate" values="0 0; 0 -24; 0 0" dur="5.5s" repeatCount="indefinite"/>
          <rect x="532" y="164" width="32" height="4" rx="2" fill="#34d399"/>
          <rect x="568" y="164" width="22" height="4" rx="2" fill="#38bdf8"/>
          <rect x="538" y="173" width="44" height="3.5" rx="1.5" fill="#94a3b8"/>
          <rect x="538" y="181" width="28" height="3.5" rx="1.5" fill="#fbbf24"/>
          <rect x="570" y="181" width="26" height="3.5" rx="1.5" fill="#a78bfa"/>
          <rect x="532" y="189" width="52" height="3.5" rx="1.5" fill="#38bdf8"/>
          <rect x="538" y="197" width="36" height="3.5" rx="1.5" fill="#34d399"/>
          <rect x="532" y="205" width="46" height="3.5" rx="1.5" fill="#64748b"/>
          <rect x="538" y="213" width="38" height="3.5" rx="1.5" fill="#fbbf24"/>
          <rect x="532" y="221" width="56" height="3.5" rx="1.5" fill="#38bdf8"/>
        </g>
      </g>

      <!-- Right System Topology / Metrics Monitor -->
      <rect x="626" y="156" width="84" height="56" rx="6" fill="#090d16" stroke="#34d399" stroke-width="1.4"/>
      <rect x="630" y="160" width="76" height="48" rx="4" fill="url(#screenGlow)"/>
      <rect x="663" y="212" width="10" height="15" fill="#334155"/>
      <ellipse cx="668" cy="229" rx="16" ry="4" fill="#1e293b"/>
      <g clip-path="url(#monitorRightClip)">
        <polyline points="634,194 646,194 653,174 661,199 670,168 679,192 688,180 702,180" fill="none" stroke="#34d399" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="90" stroke-dashoffset="0">
          <animate attributeName="stroke-dashoffset" values="0;-180" dur="3.4s" repeatCount="indefinite"/>
        </polyline>
        <circle cx="645" cy="171" r="3" fill="#38bdf8"/>
        <circle cx="692" cy="196" r="3" fill="#fbbf24"/>
        <line x1="648" y1="171" x2="689" y2="196" stroke="#38bdf8" stroke-width="0.9" stroke-opacity="0.45"/>
      </g>

      <!-- Mechanical Keyboard -->
      <polygon points="568,247 648,242 662,256 580,262" fill="#0f172a" stroke="#38bdf8" stroke-width="0.9"/>
      <line x1="578" y1="251" x2="646" y2="246" stroke="#34d399" stroke-width="1.5" stroke-dasharray="4 3" opacity="0.75"/>
      <line x1="582" y1="256" x2="652" y2="251" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="4 3" opacity="0.75"/>

      <!-- Vietnamese Coffee Cup (Ca Phe) + Rising Steam -->
      <g transform="translate(684, 240)">
        <rect x="-7" y="-12" width="14" height="14" rx="2.5" fill="#e2e8f0"/>
        <rect x="-7" y="-5" width="14" height="7" rx="1.5" fill="#78350f"/>
        <path d="M 7 -9 C 12 -9, 12 -2, 7 -2" fill="none" stroke="#e2e8f0" stroke-width="2"/>
        <!-- 2D Animated Steam -->
        <path d="M -3 -15 Q -6 -22 -2 -28" fill="none" stroke="#cbd5e1" stroke-width="1.3" stroke-linecap="round" opacity="0.65">
          <animateTransform attributeName="transform" type="translate" values="0 0; 0 -6; 0 0" dur="2.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.7;0.2;0.7" dur="2.6s" repeatCount="indefinite"/>
        </path>
        <path d="M 3 -15 Q 6 -23 2 -30" fill="none" stroke="#cbd5e1" stroke-width="1.3" stroke-linecap="round" opacity="0.55">
          <animateTransform attributeName="transform" type="translate" values="0 -2; 0 -8; 0 -2" dur="3.1s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.25;0.75;0.25" dur="3.1s" repeatCount="indefinite"/>
        </path>
      </g>

      <!-- Stylized 2D Developer Character Portrait (Head, Headphones, Hoodie, Typing Hands) -->
      <g id="swe-character" transform="translate(612, 226)">
        <animateTransform attributeName="transform" type="translate" values="612 226; 612 224; 612 226" dur="3.2s" repeatCount="indefinite"/>
        <!-- Shoulders / Dark Tech Hoodie -->
        <path d="M -36 36 C -34 10, -20 2, 0 2 C 20 2, 34 10, 36 36 Z" fill="#1e293b" stroke="#34d399" stroke-width="1.3"/>
        <path d="M -11 4 L 0 18 L 11 4" fill="none" stroke="#38bdf8" stroke-width="1.4" stroke-linecap="round"/>
        <!-- Small Crimson-Gold Star Patch on Hoodie -->
        <circle cx="-18" cy="20" r="5" fill="#da251d"/>
        <polygon points="-18,16.8 -17.1,19.1 -14.7,19.1 -16.6,20.5 -15.9,22.8 -18,21.4 -20.1,22.8 -19.4,20.5 -21.3,19.1 -18.9,19.1" fill="#ffcd00"/>

        <!-- Neck & Head -->
        <rect x="-5" y="-6" width="10" height="10" rx="4" fill="#f1c29b"/>
        <circle cx="0" cy="-21" r="18" fill="#f5cca8"/>
        <!-- Stylish Dark Hair -->
        <path d="M -18 -23 C -19 -41, 17 -44, 19 -23 C 16 -30, 8 -33, 0 -31 C -7 -29, -13 -31, -18 -23 Z" fill="#0f172a"/>
        <path d="M -16 -24 C -10 -34, 8 -36, 16 -26" fill="none" stroke="#334155" stroke-width="1.2"/>
        <!-- Subtle Glasses reflecting Monitor Cyan Glow -->
        <rect x="-12" y="-23" width="9" height="6" rx="1.8" fill="#0f172a" fill-opacity="0.28" stroke="#38bdf8" stroke-width="1.2"/>
        <rect x="3" y="-23" width="9" height="6" rx="1.8" fill="#0f172a" fill-opacity="0.28" stroke="#38bdf8" stroke-width="1.2"/>
        <line x1="-3" y1="-20" x2="3" y2="-20" stroke="#38bdf8" stroke-width="1.1"/>
        <!-- Confident Subtle Smile -->
        <path d="M -4 -12 Q 0 -9.5 4 -12" fill="none" stroke="#9a6b4c" stroke-width="1.3" stroke-linecap="round"/>

        <!-- Over-Ear Studio Headphones -->
        <path d="M -19 -21 C -21 -43, 21 -43, 19 -21" fill="none" stroke="#475569" stroke-width="3.4"/>
        <rect x="-22" y="-26" width="6" height="13" rx="3" fill="#0f172a" stroke="#22d3ee" stroke-width="1.2"/>
        <rect x="16" y="-26" width="6" height="13" rx="3" fill="#0f172a" stroke="#22d3ee" stroke-width="1.2"/>

        <!-- Animated Typing Hands -->
        <ellipse cx="-16" cy="27" rx="6" ry="3.5" fill="#f1c29b">
          <animateTransform attributeName="transform" type="translate" values="0 0; 0 -2; 0 0" dur="0.45s" repeatCount="indefinite"/>
        </ellipse>
        <ellipse cx="16" cy="27" rx="6" ry="3.5" fill="#f1c29b">
          <animateTransform attributeName="transform" type="translate" values="0 -2; 0 0; 0 -2" dur="0.45s" repeatCount="indefinite"/>
        </ellipse>
      </g>

      <!-- Floating 2D Code Tokens -->
      <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="700" font-size="12">
        <text x="452" y="208" fill="#38bdf8" opacity="0.85">
          &lt;/&gt;
          <animateTransform attributeName="transform" type="translate" values="0 0; 0 -10; 0 0" dur="3.5s" repeatCount="indefinite"/>
        </text>
        <text x="720" y="138" fill="#34d399" opacity="0.85">
          {{ }}
          <animateTransform attributeName="transform" type="translate" values="0 -4; 0 6; 0 -4" dur="4.1s" repeatCount="indefinite"/>
        </text>
        <text x="862" y="198" fill="#fbbf24" opacity="0.8">
          fn()
          <animateTransform attributeName="transform" type="translate" values="0 0; 0 -9; 0 0" dur="3.8s" repeatCount="indefinite"/>
        </text>
      </g>
    </g>

    <!-- Left Content Overlay: Identity, Vietnam Emblem & Terminal -->
    <g id="hero-identity">
      <!-- Vietnam SWE Badge Pill -->
      <rect x="40" y="34" width="292" height="28" rx="14" fill="#111c2e" stroke="#24344d" stroke-width="1"/>
      <!-- Crisp Vector Vietnam Flag -->
      <rect x="52" y="41" width="20" height="14" rx="2.5" fill="#da251d"/>
      <polygon points="62,43.4 63.1,46.6 66.5,46.6 63.8,48.6 64.8,51.8 62,49.8 59.2,51.8 60.2,48.6 57.5,46.6 60.9,46.6" fill="#ffcd00"/>
      <text x="80" y="52" fill="#e2e8f0" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="11.2" font-weight="600" letter-spacing="1.1">SOFTWARE ENGINEER · VIETNAM</text>
      <circle cx="315" cy="48" r="4" fill="#10b981">
        <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
      </circle>

      <!-- Main Name Title -->
      <text x="40" y="106" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="34" font-weight="800" letter-spacing="0.4">
        KHIEM <tspan fill="url(#nameAccent)">HANZO</tspan> TRAN
      </text>

      <!-- Subtitle / Tagline -->
      <text x="40" y="136" fill="#cbd5e1" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="15.5" font-weight="500">
        The Relentless Builder — Crafting Scalable Systems &amp; Web
      </text>
      <text x="40" y="160" fill="#94a3b8" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="13.2">
        Full-Stack · Backend Architecture · Distributed Tooling · UTC+7
      </text>

      <!-- 2D Animated Studio Terminal Card -->
      <rect x="40" y="188" width="382" height="118" rx="11" fill="#080d17" fill-opacity="0.9" stroke="#1e293b" stroke-width="1.2"/>
      <rect x="40" y="188" width="382" height="24" rx="11" fill="#111a2b"/>
      <rect x="40" y="201" width="382" height="11" fill="#111a2b"/>
      <circle cx="56" cy="200" r="4" fill="#ef4444" opacity="0.85"/>
      <circle cx="70" cy="200" r="4" fill="#f59e0b" opacity="0.85"/>
      <circle cx="84" cy="200" r="4" fill="#10b981" opacity="0.85"/>
      <text x="102" y="204" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5">khiemtt31@vietnam ~ studio</text>

      <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">
        <text x="56" y="232" fill="#34d399">$ whoami</text>
        <text x="120" y="232" fill="#e2e8f0">Tran Trong Khiem (@khiemtt31)</text>

        <text x="56" y="253" fill="#38bdf8">$ focus</text>
        <text x="112" y="253" fill="#cbd5e1">Backend, Cloud &amp; Developer Craft</text>

        <text x="56" y="274" fill="#fbbf24">$ motto</text>
        <text x="112" y="274" fill="#cbd5e1">"Keep moving forward. Build to last."</text>

        <text x="56" y="295" fill="#34d399">$</text>
        <text x="70" y="295" fill="#94a3b8">ready to collaborate</text>
        <rect x="218" y="285" width="7" height="12" rx="1" fill="#38bdf8">
          <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
        </rect>
      </g>
    </g>
  </g>

  <!-- Crisp Outer Border Frame -->
  <rect x="1" y="1" width="918" height="348" rx="18" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>
"""


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(generate_hero_svg(), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
