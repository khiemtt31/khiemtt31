#!/usr/bin/env python3
"""Minimal clickable Tic-Tac-Toe engine rendering individual tile links in README.md."""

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
TILES_DIR = ROOT / "assets" / "xo"
README_PATH = ROOT / "README.md"

REPO_SLUG = "khiemtt31/khiemtt31"
CDN_BASE = f"https://cdn.jsdelivr.net/gh/{REPO_SLUG}@main/assets/xo"
COORDS = ["A1", "B1", "C1", "A2", "B2", "C2", "A3", "B3", "C3"]
WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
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

    for idx in empty:
        trial = board[:]
        trial[idx] = "O"
        if check_winner(trial)[0] == "O":
            return idx

    for idx in empty:
        trial = board[:]
        trial[idx] = "X"
        if check_winner(trial)[0] == "X":
            return idx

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
    """Reset the board while preserving cumulative scores."""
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
        return True, f"Board reset! Head back to https://github.com/{REPO_SLUG} to play."

    match = re.fullmatch(r"xo:move:([ABC][123])", clean_title)
    if not match:
        return False, "Unrecognized Tic-Tac-Toe command. Click a square on the profile board to play."

    coord = match.group(1)
    idx = COORDS.index(coord)

    # Start a fresh round seamlessly if the previous round already concluded
    if state["status"] != "YOUR_TURN":
        state["board"] = [""] * 9
        state["status"] = "YOUR_TURN"
        state["winner"] = None
        state["win_line"] = None

    board: list[str] = state["board"]
    if board[idx] != "":
        return False, f"Square **{coord}** is already taken. Refresh https://github.com/{REPO_SLUG} and pick an open square."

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
        return True, f"GG @{actor}! You placed **X** at **{coord}** and won!"

    if all(cell != "" for cell in board):
        state["status"] = "DRAW"
        state["winner"] = "DRAW"
        state["win_line"] = None
        state["games_played"] = state.get("games_played", 0) + 1
        state["draws"] = state.get("draws", 0) + 1
        return True, f"Placed **X** at **{coord}**, @{actor} — round ended in a draw."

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
            return True, f"You played **{coord}** -> Bot played **{bot_coord}** and won this round."
        if all(cell != "" for cell in board):
            state["status"] = "DRAW"
            state["winner"] = "DRAW"
            state["win_line"] = None
            state["games_played"] = state.get("games_played", 0) + 1
            state["draws"] = state.get("draws", 0) + 1
            return True, f"You played **{coord}** -> Bot played **{bot_coord}** — draw game."
        return True, f"Placed **X** at **{coord}** -> Bot countered **O** at **{bot_coord}**. Refresh the profile in a few seconds."

    return True, f"Placed **X** at **{coord}**."


def _tile_svg(inner: str, stroke: str = "#64748b", fill: str = "#64748b", fill_op: str = "0.08", stroke_op: str = "0.34") -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">\n'
        f'  <rect x="3" y="3" width="58" height="58" rx="10" fill="{fill}" fill-opacity="{fill_op}" '
        f'stroke="{stroke}" stroke-opacity="{stroke_op}" stroke-width="1.5"/>\n'
        f"  {inner}\n"
        "</svg>\n"
    )


def ensure_tile_assets() -> None:
    """Create theme-adaptive individual tile SVGs in assets/xo/."""
    TILES_DIR.mkdir(parents=True, exist_ok=True)
    for coord in COORDS:
        label = (
            f'<text x="32" y="36" text-anchor="middle" fill="#64748b" fill-opacity="0.72" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="600">{coord}</text>'
        )
        (TILES_DIR / f"empty-{coord}.svg").write_text(_tile_svg(label), encoding="utf-8")

    x_paths = (
        '<g stroke="#0ea5e9" stroke-width="4.8" stroke-linecap="round">'
        '<line x1="20" y1="20" x2="44" y2="44"/>'
        '<line x1="44" y1="20" x2="20" y2="44"/>'
        "</g>"
    )
    o_path = '<circle cx="32" cy="32" r="13.5" fill="none" stroke="#f97316" stroke-width="4.8"/>'

    (TILES_DIR / "x.svg").write_text(_tile_svg(x_paths, stroke="#0ea5e9", fill="#0ea5e9", fill_op="0.1", stroke_op="0.45"), encoding="utf-8")
    (TILES_DIR / "x-win.svg").write_text(_tile_svg(x_paths, stroke="#22c55e", fill="#22c55e", fill_op="0.18", stroke_op="0.85"), encoding="utf-8")
    (TILES_DIR / "o.svg").write_text(_tile_svg(o_path, stroke="#f97316", fill="#f97316", fill_op="0.1", stroke_op="0.45"), encoding="utf-8")
    (TILES_DIR / "o-win.svg").write_text(_tile_svg(o_path, stroke="#f59e0b", fill="#f59e0b", fill_op="0.18", stroke_op="0.85"), encoding="utf-8")


def _issue_link(title: str, body: str) -> str:
    params = urllib.parse.urlencode({"title": title, "body": body})
    return f"https://github.com/{REPO_SLUG}/issues/new?{params}"


def render_readme_game_block(state: dict[str, Any]) -> str:
    """Build clickable 3x3 board tiles where every square links directly to its action."""
    v = state.get("move_count", 0)
    board: list[str] = state["board"]
    win_line = set(state.get("win_line") or [])
    game_over = state["status"] != "YOUR_TURN"

    row_blocks: list[str] = []
    for r in range(3):
        tiles_html: list[str] = []
        for c in range(3):
            idx = r * 3 + c
            coord = COORDS[idx]
            mark = board[idx]
            if mark == "X":
                img_name = "x-win.svg" if idx in win_line else "x.svg"
                tiles_html.append(
                    f'<a href="#user-content-tic-tac-toe"><img src="{CDN_BASE}/{img_name}?v={v}" width="58" height="58" alt="X at {coord}" /></a>'
                )
            elif mark == "O":
                img_name = "o-win.svg" if idx in win_line else "o.svg"
                tiles_html.append(
                    f'<a href="#user-content-tic-tac-toe"><img src="{CDN_BASE}/{img_name}?v={v}" width="58" height="58" alt="O at {coord}" /></a>'
                )
            else:
                url = _issue_link(
                    f"xo:move:{coord}",
                    f'Click "Create" (Submit new issue) to play X at {coord}. The board updates automatically in ~10 seconds.',
                )
                tiles_html.append(
                    f'<a href="{url}"><img src="{CDN_BASE}/empty-{coord}.svg?v={v}" width="58" height="58" alt="Play {coord}" /></a>'
                )
        row_blocks.append("  " + " ".join(tiles_html))

    status_map = {
        "YOUR_TURN": "Your turn (<code>X</code>)",
        "PLAYER_WIN": "<strong>You win!</strong>",
        "BOT_WIN": "<strong>Bot wins</strong>",
        "DRAW": "<strong>Draw</strong>",
    }
    turn_text = status_map.get(state["status"], "Your turn (<code>X</code>)")
    reset_url = _issue_link(
        "xo:reset",
        'Click "Create" (Submit new issue) to clear the board for a new round.',
    )

    last_player = state.get("last_player")
    last_move = state.get("last_move")
    last_note = f" · Last move: @{html.escape(str(last_player))} ({html.escape(str(last_move))})" if last_player and last_move else ""
    action_label = "Play again" if game_over else "New game"

    board_markup = "<br />\n".join(row_blocks)
    return "\n".join([
        GAME_START_MARKER,
        '<div align="center">',
        board_markup,
        f'  <p>{turn_text} &nbsp;·&nbsp; You {state["player_wins"]} – {state["bot_wins"]} Bot ({state["draws"]} draws){last_note} &nbsp;·&nbsp; <a href="{reset_url}">{action_label}</a></p>',
        "  <p><sub>Click any empty square on the board and submit the pre-filled issue to make your move.</sub></p>",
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
        readme_path.write_text(pattern.sub(new_block, content, count=1), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Clickable Tic-Tac-Toe engine")
    parser.add_argument("--render-only", action="store_true", help="Regenerate tile assets and README block")
    parser.add_argument("--issue-title", default="", help="GitHub Issue title command (xo:move:A1 or xo:reset)")
    parser.add_argument("--actor", default="visitor", help="GitHub username triggering the move")
    parser.add_argument("--message-file", default="", help="Optional path to write reply comment text")
    args = parser.parse_args()

    state = load_state()
    reply = "Tiles and README board rendered."
    if not args.render_only:
        changed, reply = apply_issue_action(state, args.issue_title, args.actor)
        if changed:
            save_state(state)

    ensure_tile_assets()
    update_readme_game_section(state)

    if args.message_file:
        Path(args.message_file).write_text(reply + "\n", encoding="utf-8")
    print(reply)
    return 0


if __name__ == "__main__":
    sys.exit(main())
