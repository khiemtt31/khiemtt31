#!/usr/bin/env python3
"""Turn-based Cyber XO (Tic-Tac-Toe) game engine and SVG renderer for GitHub README."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "game_state.json"
SVG_PATH = ROOT / "assets" / "game-board.svg"
README_PATH = ROOT / "README.md"

REPO_SLUG = "khiemtt31/khiemtt31"
COORDS = ["A1", "B1", "C1", "A2", "B2", "C2", "A3", "B3", "C3"]
WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # cols
    (0, 4, 8), (2, 4, 6),             # diagonals
]

GAME_START_MARKER = "<!-- GAME:START -->"
GAME_END_MARKER = "<!-- GAME:END -->"


def default_state() -> dict[str, Any]:
    """Return a clean initial game state."""
    return {
        "board": [""] * 9,
        "status": "YOUR_TURN",
        "winner": None,
        "win_line": None,
        "move_count": 0,
        "games_played": 0,
        "player_wins": 0,
        "bot_wins": 0,
        "draws": 0,
        "last_player": None,
        "last_move": None,
    }


def load_state(path: Path = STATE_PATH) -> dict[str, Any]:
    """Load persisted game state or initialize defaults."""
    if not path.exists():
        return default_state()
    data = json.loads(path.read_text(encoding="utf-8"))
    base = default_state()
    base.update(data)
    return base


def save_state(state: dict[str, Any], path: Path = STATE_PATH) -> None:
    """Persist game state as formatted JSON."""
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def check_winner(board: list[str]) -> tuple[str | None, list[int] | None]:
    """Return (winner_mark, winning_indices) or (None, None)."""
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    return None, None


def choose_bot_move(board: list[str], seed: int) -> int | None:
    """Pick a tactical O move: win immediately, block X, or vary strategic placement."""
    empty = [i for i, cell in enumerate(board) if cell == ""]
    if not empty:
        return None

    # 1. Take immediate winning move
    for idx in empty:
        trial = board[:]
        trial[idx] = "O"
        if check_winner(trial)[0] == "O":
            return idx

    # 2. Block challenger's immediate winning move
    for idx in empty:
        trial = board[:]
        trial[idx] = "X"
        if check_winner(trial)[0] == "X":
            return idx

    # 3. Rotate strategic preferences slightly across rounds so gameplay stays fresh
    strategic_pool = [4, 0, 2, 6, 8, 1, 3, 5, 7]
    if seed % 3 == 1 and board[4] == "" and 0 in empty:
        strategic_pool = [0, 4, 8, 2, 6, 1, 3, 5, 7]
    elif seed % 3 == 2 and 2 in empty:
        strategic_pool = [2, 4, 6, 0, 8, 1, 3, 5, 7]

    for idx in strategic_pool:
        if idx in empty:
            return idx
    return empty[0]


def reset_round(state: dict[str, Any], actor: str | None = None) -> dict[str, Any]:
    """Reset the board while preserving cumulative arcade scores."""
    state["board"] = [""] * 9
    state["status"] = "YOUR_TURN"
    state["winner"] = None
    state["win_line"] = None
    state["move_count"] = state.get("move_count", 0) + 1
    if actor:
        state["last_player"] = actor
    state["last_move"] = "RESET"
    return state


def apply_issue_action(state: dict[str, Any], title: str, actor: str) -> tuple[bool, str]:
    """Parse and apply an issue title command ('xo:move:A1' or 'xo:reset')."""
    clean_title = title.strip()
    if clean_title == "xo:reset":
        reset_round(state, actor=actor)
        return True, f"Started a fresh Cyber XO round! Head back to https://github.com/{REPO_SLUG} to make the opening move."

    match = re.fullmatch(r"xo:move:([ABC][123])", clean_title)
    if not match:
        return False, "Unrecognized Cyber XO command. Use the board links on the profile README to play."

    coord = match.group(1)
    idx = COORDS.index(coord)

    # If the previous round already finished, auto-start a fresh round with this move!
    if state["status"] != "YOUR_TURN":
        state["board"] = [""] * 9
        state["status"] = "YOUR_TURN"
        state["winner"] = None
        state["win_line"] = None

    board: list[str] = state["board"]
    if board[idx] != "":
        return False, f"Cell **{coord}** is already occupied. Refresh https://github.com/{REPO_SLUG} and pick an open cell."

    # Apply challenger move
    board[idx] = "X"
    state["move_count"] = state.get("move_count", 0) + 1
    state["last_player"] = actor
    state["last_move"] = coord

    winner, win_line = check_winner(board)
    if winner == "X":
        state["status"] = "PLAYER_WIN"
        state["winner"] = "X"
        state["win_line"] = win_line
        state["games_played"] = state.get("games_played", 0) + 1
        state["player_wins"] = state.get("player_wins", 0) + 1
        return True, f"GG @{actor}! You placed **X** at **{coord}** and defeated the bot!"

    if all(cell != "" for cell in board):
        state["status"] = "DRAW"
        state["winner"] = "DRAW"
        state["win_line"] = None
        state["games_played"] = state.get("games_played", 0) + 1
        state["draws"] = state.get("draws", 0) + 1
        return True, f"Nice move at **{coord}**, @{actor}! The round ended in a draw."

    # Bot counter-move
    bot_idx = choose_bot_move(board, state.get("games_played", 0) + state["move_count"])
    if bot_idx is not None:
        board[bot_idx] = "O"
        bot_coord = COORDS[bot_idx]
        winner, win_line = check_winner(board)
        if winner == "O":
            state["status"] = "BOT_WIN"
            state["winner"] = "O"
            state["win_line"] = win_line
            state["games_played"] = state.get("games_played", 0) + 1
            state["bot_wins"] = state.get("bot_wins", 0) + 1
            return True, f"Moved **X** to **{coord}** -> Bot answered **O** at **{bot_coord}** and won this round!"
        if all(cell != "" for cell in board):
            state["status"] = "DRAW"
            state["winner"] = "DRAW"
            state["win_line"] = None
            state["games_played"] = state.get("games_played", 0) + 1
            state["draws"] = state.get("draws", 0) + 1
            return True, f"Moved **X** to **{coord}** -> Bot answered **O** at **{bot_coord}**. Draw game!"
        return True, f"Placed **X** at **{coord}** -> Bot countered **O** at **{bot_coord}**. Refresh the profile page in a few seconds!"

    return True, f"Placed **X** at **{coord}**."


def render_board_svg(state: dict[str, Any]) -> str:
    """Render the Cyber XO arcade board SVG."""
    board: list[str] = state["board"]
    status: str = state["status"]
    win_line: list[int] | None = state.get("win_line")

    cell_size = 64
    gap = 10
    grid_x0 = 48
    grid_y0 = 32

    cells_svg: list[str] = []
    centers: list[tuple[float, float]] = []

    for idx, mark in enumerate(board):
        col = idx % 3
        row = idx // 3
        x = grid_x0 + col * (cell_size + gap)
        y = grid_y0 + row * (cell_size + gap)
        cx = x + cell_size / 2
        cy = y + cell_size / 2
        centers.append((cx, cy))

        is_win_cell = bool(win_line and idx in win_line)
        stroke_col = "#fbbf24" if is_win_cell else ("#38bdf8" if mark == "X" else ("#34d399" if mark == "O" else "#1f2937"))
        fill_col = "#131c2e" if is_win_cell else "#0f172a"

        cells_svg.append(
            f'  <rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" rx="10" '
            f'fill="{fill_col}" stroke="{stroke_col}" stroke-width="1.5"/>'
        )
        if mark == "X":
            d = 17
            cells_svg.append(
                f'  <g stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round">'
                f'<line x1="{cx - d:.1f}" y1="{cy - d:.1f}" x2="{cx + d:.1f}" y2="{cy + d:.1f}"/>'
                f'<line x1="{cx + d:.1f}" y1="{cy - d:.1f}" x2="{cx - d:.1f}" y2="{cy + d:.1f}"/>'
                f"</g>"
            )
        elif mark == "O":
            cells_svg.append(
                f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="18.5" fill="none" stroke="#34d399" stroke-width="4.5"/>'
            )
        else:
            cells_svg.append(
                f'  <text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" fill="#475569" '
                f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700">{COORDS[idx]}</text>'
            )

    win_line_svg = ""
    if win_line and len(win_line) == 3:
        x1, y1 = centers[win_line[0]]
        x2, y2 = centers[win_line[2]]
        win_line_svg = (
            f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#fbbf24" stroke-width="4" stroke-linecap="round" opacity="0.9">'
            f'<animate attributeName="opacity" values="0.95;0.45;0.95" dur="1.4s" repeatCount="indefinite"/>'
            f"</line>"
        )

    status_map = {
        "YOUR_TURN": ("YOUR TURN — PICK AN OPEN CELL", "#38bdf8", "#0c2338"),
        "PLAYER_WIN": ("CHALLENGER VICTORY — WELL PLAYED!", "#34d399", "#0b2922"),
        "BOT_WIN": ("AI BOT WINS THIS ROUND", "#fbbf24", "#2b2109"),
        "DRAW": ("STALEMATE — PERFECT DEFENSE", "#a78bfa", "#1e1635"),
    }
    status_label, status_color, status_bg = status_map.get(status, status_map["YOUR_TURN"])

    last_player = state.get("last_player")
    last_move = state.get("last_move")
    if last_player and last_move:
        safe_player = html.escape(f"@{last_player}")
        safe_move = html.escape(str(last_move))
        activity_text = f"Last move: {safe_player} ({safe_move})"
    else:
        activity_text = "Waiting for first challenger — click any cell below"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 276" width="920" height="276" role="img" aria-label="Cyber XO Interactive GitHub Mini-Game">
  <defs>
    <linearGradient id="arcadeBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <clipPath id="arcadeClip">
      <rect x="1" y="1" width="918" height="274" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#arcadeClip)">
    <rect width="920" height="276" fill="url(#arcadeBg)"/>

    <!-- Left 3x3 Neon Board -->
    <rect x="30" y="18" width="248" height="240" rx="14" fill="#080c15" stroke="#1e293b" stroke-width="1.2"/>
{chr(10).join(cells_svg)}
{win_line_svg}

    <!-- Right Arcade HUD -->
    <g transform="translate(308, 30)">
      <circle cx="8" cy="8" r="4.5" fill="{status_color}">
        <animate attributeName="opacity" values="1;0.3;1" dur="1.7s" repeatCount="indefinite"/>
      </circle>
      <text x="22" y="12" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="16" font-weight="800" letter-spacing="0.6">CYBER XO · MINI ARCADE</text>
      <text x="580" y="12" text-anchor="end" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">Powered by GitHub Actions</text>

      <!-- Status Pill -->
      <rect x="0" y="28" width="580" height="34" rx="9" fill="{status_bg}" stroke="{status_color}" stroke-opacity="0.45" stroke-width="1"/>
      <text x="16" y="49" fill="{status_color}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" font-weight="700">{status_label}</text>

      <!-- Scoreboard Cards -->
      <g transform="translate(0, 78)">
        <rect x="0" y="0" width="182" height="68" rx="10" fill="#0d1422" stroke="#1e293b" stroke-width="1.1"/>
        <text x="16" y="23" fill="#38bdf8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="700">CHALLENGER (X)</text>
        <text x="16" y="52" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="24" font-weight="800">{state["player_wins"]}</text>

        <rect x="199" y="0" width="182" height="68" rx="10" fill="#0d1422" stroke="#1e293b" stroke-width="1.1"/>
        <text x="215" y="23" fill="#a78bfa" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="700">DRAWS</text>
        <text x="215" y="52" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="24" font-weight="800">{state["draws"]}</text>

        <rect x="398" y="0" width="182" height="68" rx="10" fill="#0d1422" stroke="#1e293b" stroke-width="1.1"/>
        <text x="414" y="23" fill="#34d399" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="700">AI BOT (O)</text>
        <text x="414" y="52" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="24" font-weight="800">{state["bot_wins"]}</text>
      </g>

      <!-- Activity & Instructions -->
      <text x="0" y="178" fill="#cbd5e1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.8">{activity_text}</text>
      <text x="0" y="204" fill="#64748b" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12">How to play: click a cell below -&gt; submit the pre-filled Issue -&gt; refresh in ~10s.</text>
    </g>
  </g>

  <rect x="1" y="1" width="918" height="274" rx="16" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>
"""


def _issue_link(title: str, body: str) -> str:
    params = urllib.parse.urlencode({"title": title, "body": body})
    return f"https://github.com/{REPO_SLUG}/issues/new?{params}"


def render_readme_game_block(state: dict[str, Any]) -> str:
    """Build the README HTML/Markdown block between GAME markers."""
    v = state.get("move_count", 0)
    board: list[str] = state["board"]
    game_over = state["status"] != "YOUR_TURN"

    rows_html: list[str] = []
    for r in range(3):
        cells_html: list[str] = []
        for c in range(3):
            idx = r * 3 + c
            coord = COORDS[idx]
            mark = board[idx]
            if mark == "X":
                cells_html.append("<code>❌</code>")
            elif mark == "O":
                cells_html.append("<code>⭕</code>")
            else:
                url = _issue_link(
                    f"xo:move:{coord}",
                    f'Click "Create" (Submit new issue) to drop X at {coord}. GitHub Actions updates the board automatically.',
                )
                cells_html.append(f'<a href="{url}"><code>{coord}</code></a>')
        rows_html.append(" · ".join(cells_html))

    reset_url = _issue_link(
        "xo:reset",
        'Click "Create" (Submit new issue) to reset the Cyber XO board for a new round.',
    )
    status_hint = (
        f'<a href="{reset_url}"><strong>🔄 Play Again (Start New Round)</strong></a>'
        if game_over
        else f'Pick an open cell above or <a href="{reset_url}">Reset Board</a>'
    )

    keypad_lines = " &nbsp;|&nbsp; ".join(rows_html)
    return "\n".join([
        GAME_START_MARKER,
        '<div align="center">',
        f'  <img src="./assets/game-board.svg?v={v}" alt="Cyber XO Interactive Mini-Game" width="100%" />',
        f"  <p>{keypad_lines}</p>",
        f"  <p><sub>{status_hint}</sub></p>",
        "</div>",
        GAME_END_MARKER,
    ])


def update_readme_game_section(state: dict[str, Any], readme_path: Path = README_PATH) -> None:
    """Replace the GAME marker block in README.md while preserving surrounding content."""
    if not readme_path.exists():
        return
    content = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(GAME_START_MARKER) + r".*?" + re.escape(GAME_END_MARKER),
        flags=re.DOTALL,
    )
    new_block = render_readme_game_block(state)
    if pattern.search(content):
        updated = pattern.sub(new_block, content, count=1)
        readme_path.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cyber XO README game engine")
    parser.add_argument("--render-only", action="store_true", help="Regenerate SVG and README block from current state")
    parser.add_argument("--issue-title", default="", help="GitHub Issue title command (xo:move:A1 or xo:reset)")
    parser.add_argument("--actor", default="visitor", help="GitHub username triggering the move")
    parser.add_argument("--message-file", default="", help="Optional path to write reply comment text")
    args = parser.parse_args()

    state = load_state()
    reply = "Board rendered."
    if not args.render_only:
        changed, reply = apply_issue_action(state, args.issue_title, args.actor)
        if changed:
            save_state(state)

    SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    SVG_PATH.write_text(render_board_svg(state), encoding="utf-8")
    update_readme_game_section(state)

    if args.message_file:
        Path(args.message_file).write_text(reply + "\n", encoding="utf-8")
    print(reply)
    return 0


if __name__ == "__main__":
    sys.exit(main())
