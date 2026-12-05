"""asp_course.py -- shared helpers for the Answer Set Programming course.

The notebooks import this module as ``ac``. Everything here is small and
written to be read.

Sections
--------
1. housekeeping (figure saving, plot style)
2. a small ``clingo`` command-line shim, so ``!clingo file.lp`` works
   after ``pip install clingo`` (the PyPI package is invoked as
   ``python -m clingo``)
3. drawing helpers for graphs, cartoon maps, family trees, timetables,
   N-queens boards and Sudoku grids
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import sys
import tempfile
import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

# ---------------------------------------------------------------------------
# 1. housekeeping
# ---------------------------------------------------------------------------
_DOCS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "figures")

# A small, colour-blind-friendly palette used for graph / map colouring.
PALETTE = {
    "red":    "#c44e52",
    "green":  "#55a868",
    "blue":   "#4c72b0",
    "yellow": "#dd8452",
    "purple": "#8172b3",
    "orange": "#cc8963",
}


def set_docs_dir(path):
    """Where ``save_fig`` writes its files."""
    global _DOCS_DIR
    _DOCS_DIR = path
    os.makedirs(_DOCS_DIR, exist_ok=True)


def set_plot_style():
    plt.rcParams.update({
        "figure.dpi": 100, "savefig.dpi": 120, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": False, "font.size": 10,
        "axes.titlesize": 11, "figure.autolayout": False,
    })


def save_fig(fig, name, dpi=110):
    os.makedirs(_DOCS_DIR, exist_ok=True)
    path = os.path.join(_DOCS_DIR, name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    return path


# ---------------------------------------------------------------------------
# 2. clingo CLI shim
# ---------------------------------------------------------------------------
def ensure_clingo_cli():
    """Put a ``clingo`` executable on ``PATH``.

    ``pip install clingo`` installs the solver as ``python -m clingo``, not
    as a ``clingo`` binary. This shim makes the command the notebooks use
    (``!clingo file.lp``) work in Colab, locally, and in CI.

    A real ``clingo`` binary already on ``PATH`` (from apt, conda, or a
    system install) is left alone. Our own previous shim, if present, is
    rewritten so it stays self-contained and does not import this module.
    """
    existing = shutil.which("clingo")
    bindir = os.path.join(tempfile.gettempdir(), "asp-course-bin")
    our_shim = os.path.join(bindir, "clingo")
    if existing and os.path.abspath(existing) != os.path.abspath(our_shim):
        return existing

    os.makedirs(bindir, exist_ok=True)
    # Self-contained: a subprocess started by ``!clingo`` will not have
    # this course module on ``sys.path``, so the shim must not import it.
    script = textwrap.dedent(f"""\
        #!{sys.executable}
        import re, subprocess, sys
        TRACEBACK = re.compile(
            r"\\nTraceback \\(most recent call last\\):.*?"
            r"(?=\\n\\*\\*\\* ERROR:|\\nUNKNOWN|\\nSATISFIABLE|\\nUNSATISFIABLE|\\Z)",
            re.S,
        )
        def tidy(text):
            text = text.replace("pyclingo version", "clingo version")
            text = text.replace("*** ERROR: (pyclingo):", "*** ERROR: (clingo):")
            return TRACEBACK.sub("\\n", text)
        proc = subprocess.run(
            [sys.executable, "-m", "clingo", *sys.argv[1:]],
            capture_output=True, text=True,
        )
        sys.stdout.write(tidy(proc.stdout))
        sys.stderr.write(tidy(proc.stderr))
        raise SystemExit(proc.returncode)
    """)
    with open(our_shim, "w", encoding="utf-8") as fh:
        fh.write(script)
    os.chmod(our_shim, os.stat(our_shim).st_mode | stat.S_IEXEC)
    os.environ["PATH"] = bindir + os.pathsep + os.environ.get("PATH", "")
    return our_shim


# ---------------------------------------------------------------------------
# 3. drawing helpers
# ---------------------------------------------------------------------------
def _colour(name, fallback="#888888"):
    if name is None:
        return "#d9d9d9"
    return PALETTE.get(str(name).lower(), fallback)


def _circle_layout(nodes, radius=1.0):
    nodes = list(nodes)
    n = max(len(nodes), 1)
    pos = {}
    for i, node in enumerate(nodes):
        angle = 2 * np.pi * i / n - np.pi / 2
        pos[node] = (radius * np.cos(angle), radius * np.sin(angle))
    return pos


def draw_graph(nodes, edges, colouring=None, title=None, ax=None,
               figsize=(4.2, 4.2), node_size=0.22, save=None):
    """Draw an undirected graph. ``colouring`` maps a node to a colour name."""
    nodes = list(nodes)
    colouring = colouring or {}
    pos = _circle_layout(nodes)
    owned = ax is None
    if owned:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure
    ax.set_aspect("equal")
    ax.axis("off")
    for a, b in edges:
        if a not in pos or b not in pos:
            continue
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        ax.plot([x1, x2], [y1, y2], color="#444444", lw=1.6, zorder=1)
    for node in nodes:
        x, y = pos[node]
        face = _colour(colouring.get(node))
        circ = Circle((x, y), node_size, facecolor=face, edgecolor="#222222",
                      lw=1.3, zorder=2)
        ax.add_patch(circ)
        ax.text(x, y, str(node), ha="center", va="center", zorder=3,
                color="white" if node in colouring else "#222222",
                fontsize=11, fontweight="bold")
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    pad = 0.45
    ax.set_xlim(min(xs) - pad, max(xs) + pad)
    ax.set_ylim(min(ys) - pad, max(ys) + pad)
    if title:
        ax.set_title(title)
    if owned:
        fig.tight_layout()
    if save:
        save_fig(fig, save)
    return fig, ax


def draw_map(regions, adjacencies, colouring=None, title=None,
             figsize=(5.0, 3.8), save=None):
    """A tiny cartoon map whose shared borders follow ``adjacencies``.

    ``regions`` is a dict ``{name: (x, y, w, h)}`` in axes coordinates.
    """
    colouring = colouring or {}
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect("equal")
    ax.axis("off")
    for name, (x, y, w, h) in regions.items():
        face = _colour(colouring.get(name), fallback="#f2f2f2")
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                              facecolor=face, edgecolor="#222222", lw=1.4)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, str(name), ha="center", va="center",
                fontsize=12, fontweight="bold",
                color="white" if name in colouring else "#222222")
    xs = [x + w for x, y, w, h in regions.values()] + [x for x, y, w, h in regions.values()]
    ys = [y + h for x, y, w, h in regions.values()] + [y for x, y, w, h in regions.values()]
    pad = 0.3
    ax.set_xlim(min(xs) - pad, max(xs) + pad)
    ax.set_ylim(min(ys) - pad, max(ys) + pad)
    if title:
        ax.set_title(title)
    fig.tight_layout()
    if save:
        save_fig(fig, save)
    return fig, ax


# Default four-region map matching the running example
# (1 touches 2 and 3; 2 touches 1 and 3; 3 touches 1, 2 and 4; 4 touches 3).
DEFAULT_MAP = {
    1: (0.0, 1.1, 1.6, 1.3),
    2: (1.6, 1.4, 1.5, 1.0),
    3: (0.5, 0.0, 2.0, 1.1),
    4: (2.5, 0.0, 1.2, 1.4),
}


def draw_family(people, parents, title=None, figsize=(6.2, 3.4), save=None):
    """Draw a small family tree. ``parents`` is a list of ``(parent, child)``."""
    # Generations: a person is one level below their parents.
    level = {p: 0 for p in people}
    changed = True
    while changed:
        changed = False
        for par, child in parents:
            lvl = level.get(par, 0) + 1
            if level.get(child, 0) < lvl:
                level[child] = lvl
                changed = True
    people = list(people)
    by_level = {}
    for p in people:
        by_level.setdefault(level[p], []).append(p)
    pos = {}
    for lvl, group in by_level.items():
        for i, p in enumerate(group):
            x = i - (len(group) - 1) / 2
            y = -lvl
            pos[p] = (x, y)
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect("equal")
    ax.axis("off")
    for par, child in parents:
        if par in pos and child in pos:
            x1, y1 = pos[par]
            x2, y2 = pos[child]
            ax.plot([x1, x2], [y1 - 0.18, y2 + 0.18], color="#555555", lw=1.3, zorder=1)
    for p in people:
        x, y = pos[p]
        box = FancyBboxPatch((x - 0.38, y - 0.18), 0.76, 0.36,
                             boxstyle="round,pad=0.02,rounding_size=0.08",
                             facecolor="#e8f0f8", edgecolor="#2a4d6e", lw=1.2, zorder=2)
        ax.add_patch(box)
        ax.text(x, y, p, ha="center", va="center", fontsize=10, zorder=3)
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 0.8, max(xs) + 0.8)
    ax.set_ylim(min(ys) - 0.6, max(ys) + 0.6)
    if title:
        ax.set_title(title)
    fig.tight_layout()
    if save:
        save_fig(fig, save)
    return fig, ax


def draw_timetable(assign, slots=None, rooms=None, title=None,
                   figsize=(6.4, 2.8), save=None):
    """Draw a compact timetable. ``assign`` is ``{(course, slot): room}``
    or a list of ``(course, slot)`` / ``(course, slot, room)``."""
    entries = []
    if isinstance(assign, dict):
        for key, room in assign.items():
            if isinstance(key, tuple) and len(key) == 2:
                entries.append((key[0], key[1], room))
            else:
                entries.append((key, room, ""))
    else:
        for item in assign:
            if len(item) == 2:
                entries.append((item[0], item[1], ""))
            else:
                entries.append((item[0], item[1], item[2]))
    if not slots:
        slots = sorted({s for _, s, _ in entries})
    courses = []
    for c, _, _ in entries:
        if c not in courses:
            courses.append(c)
    grid = {(c, s): r for c, s, r in entries}
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, len(slots) + 1)
    ax.set_ylim(0, len(courses) + 1)
    ax.axis("off")
    ax.add_patch(Rectangle((0, len(courses)), 1, 1, facecolor="#eef2f6", edgecolor="#444"))
    ax.text(0.5, len(courses) + 0.5, "course", ha="center", va="center", fontsize=8)
    for i, s in enumerate(slots):
        ax.add_patch(Rectangle((i + 1, len(courses)), 1, 1, facecolor="#eef2f6", edgecolor="#444"))
        ax.text(i + 1.5, len(courses) + 0.5, str(s), ha="center", va="center", fontsize=9, fontweight="bold")
    colours = list(PALETTE.values())
    for r, course in enumerate(courses):
        y = len(courses) - 1 - r
        ax.add_patch(Rectangle((0, y), 1, 1, facecolor="#eef2f6", edgecolor="#444"))
        ax.text(0.5, y + 0.5, str(course), ha="center", va="center", fontsize=9)
        for i, s in enumerate(slots):
            room = grid.get((course, s))
            face = colours[r % len(colours)] if room is not None or (course, s) in {(c, sl) for c, sl, _ in entries} else "white"
            # A cell is filled if this course is assigned that slot.
            filled = (course, s) in {(c, sl) for c, sl, _ in entries}
            face = colours[r % len(colours)] if filled else "white"
            ax.add_patch(Rectangle((i + 1, y), 1, 1, facecolor=face, edgecolor="#444", alpha=0.85 if filled else 1))
            if filled:
                label = str(grid[(course, s)]) if grid.get((course, s)) else "✓"
                ax.text(i + 1.5, y + 0.5, label, ha="center", va="center",
                        fontsize=9, color="white", fontweight="bold")
    if title:
        ax.set_title(title)
    fig.tight_layout()
    if save:
        save_fig(fig, save)
    return fig, ax


def draw_queens(n, queens, title=None, figsize=None, ax=None, save=None):
    """Draw an N-queens board. ``queens`` is a list of ``(row, col)`` in 1..n."""
    figsize = figsize or (max(3.2, 0.55 * n + 1.2), max(3.2, 0.55 * n + 1.2))
    owned = ax is None
    if owned:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure
    ax.set_xlim(0, n)
    ax.set_ylim(0, n)
    ax.set_aspect("equal")
    ax.axis("off")
    light, dark = "#f0d9b5", "#b58863"
    for r in range(n):
        for c in range(n):
            face = light if (r + c) % 2 == 0 else dark
            ax.add_patch(Rectangle((c, n - 1 - r), 1, 1, facecolor=face, edgecolor="#333", lw=0.6))
    for r, c in queens:
        ax.text(c - 0.5, n - r + 0.5, "Q", ha="center", va="center",
                fontsize=min(16, 140 / n), color="#1a1a1a", fontweight="bold")
    ax.plot([0, n, n, 0, 0], [0, 0, n, n, 0], color="#222", lw=1.4)
    if title:
        ax.set_title(title)
    if owned:
        fig.tight_layout()
    if save:
        save_fig(fig, save)
    return fig, ax


def draw_sudoku(grid, given=None, title=None, figsize=(4.6, 4.6), ax=None, save=None):
    """Draw a 9x9 Sudoku. ``grid`` is a 9x9 list (0 = empty). ``given`` marks clues."""
    given = given or set()
    owned = ax is None
    if owned:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    for r in range(9):
        for c in range(9):
            ax.add_patch(Rectangle((c, 8 - r), 1, 1, facecolor="white", edgecolor="#888", lw=0.5))
            val = grid[r][c]
            if val:
                weight = "bold" if (r, c) in given or (r + 1, c + 1) in given else "normal"
                color = "#1a1a1a" if weight == "bold" else "#1f4e8c"
                ax.text(c + 0.5, 8 - r + 0.5, str(val), ha="center", va="center",
                        fontsize=12, fontweight=weight, color=color)
    for i in range(10):
        lw = 2.0 if i % 3 == 0 else 0.5
        ax.plot([i, i], [0, 9], color="#222", lw=lw)
        ax.plot([0, 9], [i, i], color="#222", lw=lw)
    if title:
        ax.set_title(title)
    if owned:
        fig.tight_layout()
    if save:
        save_fig(fig, save)
    return fig, ax


def parse_assign(model_text, predicate="assign"):
    """Pull ``(first, second)`` pairs out of a clingo answer line.

    Understands ``assign(1,red) assign(2,green)`` and the same atoms
    coming from ``str(clingo.Model)``.
    """
    pat = re.compile(rf"\b{re.escape(predicate)}\(([^,\s]+)\s*,\s*([^)\s]+)\)")
    pairs = []
    for a, b in pat.findall(model_text):
        def _cast(x):
            x = x.strip().strip('"')
            return int(x) if re.fullmatch(r"-?\d+", x) else x
        pairs.append((_cast(a), _cast(b)))
    return pairs


def colouring_from_model(model_text, predicate="assign"):
    """Return a ``{node: colour}`` dict from a clingo answer line."""
    return {n: c for n, c in parse_assign(model_text, predicate)}
