# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The Kalaha board as it is: a long wooden board, every hole numbered with
its stones (and how many), the two kalahas, and the last move shown as it
went - the hole it was taken from, a small number in every hole a stone went
into (1, 2, 3 ... in the order of sowing), the last one ringed in gold. One
plain SVG - 800 x 500 lying, 480 x 960 standing - no scripts, no filters."""
import math
import random
from xml.sax.saxutils import escape

BG = "#141a12"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
STONES = ["#7fd1c7", "#f2a65a", "#e56b6f", "#b5a9f5", "#9bd36f", "#f7e27a"]


def _defs():
    grads = "".join(
        f'<radialGradient id="s{k}" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#ffffff" stop-opacity="0.95"/>'
        f'<stop offset="0.35" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity="0.8"/></radialGradient>'
        for k, c in enumerate(STONES))
    return ('<defs>' + grads +
            '<linearGradient id="wood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b9824d"/>'
            '<stop offset="0.5" stop-color="#a06a3a"/><stop offset="1" stop-color="#7f5129"/></linearGradient>'
            '<radialGradient id="pit" cx="50%" cy="40%" r="65%"><stop offset="0" stop-color="#4b2e16"/>'
            '<stop offset="1" stop-color="#2a1709"/></radialGradient></defs>')


def _stones(cx, cy, rx, ry, n, seed):
    """n stones heaped in an oval - the same heap for the same hole and count."""
    rng = random.Random(seed * 101 + n)
    r = min(rx, ry) * (0.26 if n < 8 else 0.2)
    out = []
    for k in range(min(n, 18)):
        a = rng.random() * 2 * math.pi
        d = math.sqrt(rng.random()) * 0.62
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        out.append(f'<circle cx="{x:.1f}" cy="{y + r * 0.2:.1f}" r="{r:.1f}" fill="#000" fill-opacity="0.35"/>'
                   f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#s{rng.randrange(len(STONES))})"/>')
    return "".join(out)


def _spots(portrait, x0, y0, w, h):
    """The centre and size of every pit (0..13) on the board."""
    spots = {}
    if not portrait:
        cw = w / 8
        for i in range(6):
            spots[i] = (x0 + cw * (i + 1.5), y0 + h * 0.73, cw * 0.4, h * 0.2)          # yours, bottom, left to right
            spots[7 + i] = (x0 + cw * (6.5 - i), y0 + h * 0.27, cw * 0.4, h * 0.2)      # Emkay's, top, right to left
        spots[6] = (x0 + cw * 7.5, y0 + h / 2, cw * 0.38, h * 0.42)
        spots[13] = (x0 + cw * 0.5, y0 + h / 2, cw * 0.38, h * 0.42)
    else:
        ch = h / 8
        for i in range(6):
            spots[i] = (x0 + w * 0.73, y0 + ch * (6.5 - i), w * 0.2, ch * 0.4)          # yours, right, bottom to top
            spots[7 + i] = (x0 + w * 0.27, y0 + ch * (1.5 + i), w * 0.2, ch * 0.4)      # Emkay's, left, top to bottom
        spots[6] = (x0 + w / 2, y0 + ch * 0.5, w * 0.42, ch * 0.38)
        spots[13] = (x0 + w / 2, y0 + ch * 7.5, w * 0.42, ch * 0.38)
    return spots


def board(g, words, x0, y0, w, h, portrait):
    pits = g["pits"]
    spots = _spots(portrait, x0, y0, w, h)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="{min(w, h) * 0.18:.0f}" fill="url(#wood)" '
           f'stroke="#5a3718" stroke-width="4"/>']
    last = g.get("last") or {}
    path = last.get("path") or []
    order = {j: k + 1 for k, j in enumerate(path)}
    for i, (cx, cy, rx, ry) in spots.items():
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#pit)"/>')
        if last and i == last.get("hole"):
            out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx + 5:.1f}" ry="{ry + 5:.1f}" fill="none" '
                       f'stroke="#f3e6d3" stroke-width="2.5" stroke-dasharray="7 5"/>')
        out.append(_stones(cx, cy, rx, ry, pits[i], i))
        if path and i == path[-1]:
            out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx + 6:.1f}" ry="{ry + 6:.1f}" fill="none" '
                       f'stroke="{GOLD}" stroke-width="4"/>')
        # the count, and the hole's number
        store = i in (6, 13)
        count_y = cy + (ry + 18 if not store else 0)
        if store:
            out.append(f'<text x="{cx:.1f}" y="{cy + 14:.1f}" text-anchor="middle" font-size="40" font-weight="bold" '
                       f'fill="#ffffff" fill-opacity="0.92" {FONT}>{pits[i]}</text>')
        else:
            number = i + 1 if i < 6 else i
            if not portrait:
                nx, ny = cx, (cy + ry + 22 if i < 6 else cy - ry - 10)
            else:
                nx, ny = (cx + rx + 22 if i < 6 else cx - rx - 22), cy + 6
            out.append(f'<text x="{nx:.1f}" y="{ny:.1f}" text-anchor="middle" font-size="17" font-weight="bold" '
                       f'fill="#f3e6d3" {FONT}>{number}</text>')
            # how many stones, in a badge at the hole's lower left
            bx, by = cx - rx * 0.72, cy + ry * 0.72
            out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="12" fill="#1c1208" stroke="#f3e6d3" stroke-width="1.5"/>'
                       f'<text x="{bx:.1f}" y="{by + 5:.1f}" text-anchor="middle" font-size="14" font-weight="bold" '
                       f'fill="#ffffff" {FONT}>{pits[i]}</text>')
        if i in order:
            bx = cx + rx * 0.72
            by = cy - ry * 0.72
            out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="10" fill="{GOLD if i == path[-1] else "#f3e6d3"}"/>'
                       f'<text x="{bx:.1f}" y="{by + 4.5:.1f}" text-anchor="middle" font-size="12" font-weight="bold" '
                       f'fill="#2a1709" {FONT}>{order[i]}</text>')
    return "".join(out)


def _status(g, words, x, y, w):
    p = words.get("panel", {})
    if g.get("over"):
        text, colour = p.get(g["over"], ""), GOLD if g["over"] == "won" else "#f3e6d3"
    else:
        text, colour = (p.get("your_turn", ""), "#c9e7b5") if g.get("turn") == "you" else ("…", "#c9e7b5")
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="26" font-weight="bold" fill="{colour}" '
            f'{FONT}>{escape(text)}</text>')


def _names(words, xe, ye, xy, yy, anchor_e="start", anchor_y="end"):
    p = words.get("panel", {})
    return (f'<text x="{xe}" y="{ye}" text-anchor="{anchor_e}" font-size="20" font-weight="bold" fill="#c9e7b5" {FONT}>'
            f'{escape(p.get("emkay", "Emkay"))}</text>'
            f'<text x="{xy}" y="{yy}" text-anchor="{anchor_y}" font-size="20" font-weight="bold" fill="#c9e7b5" {FONT}>'
            f'{escape(p.get("you", "You"))}</text>')


def compose(g, words, title="KALAHA", portrait=False):
    head = (f'<text x="{{x}}" y="{{y}}" text-anchor="middle" font-size="34" font-weight="bold" letter-spacing="5" '
            f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', _defs(),
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=56),
                 board(g, words, 40, 90, W - 80, 780, True),
                 _names(words, 40, 892, W - 40, 82, "start", "end"),
                 _status(g, words, 0, 930, W), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', _defs(),
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=54),
                 board(g, words, 20, 92, W - 40, 330, False),
                 _names(words, 24, 82, W - 24, 452, "start", "end"),
                 _status(g, words, 0, 480, W), "</svg>"]
    return "".join(parts)
