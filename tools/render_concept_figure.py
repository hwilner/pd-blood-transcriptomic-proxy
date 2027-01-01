"""Render the concept figure and verify the tracked copies.

The figure has a single source of truth: the node and edge table below. This
module derives from it both the rendered SVG and the canonical Mermaid source,
so the picture in the documentation and the editable Mermaid cannot drift apart.
The renderer uses only the standard library and emits a deterministic byte
stream, which is what makes the `--check` mode meaningful: the tracked
figure must be byte-identical to a fresh rendering.

The stages of the pipeline are the ones the pre-registered Figure 1 caption in
`docs/RESULTS.md` names, and the pathway branch is the interpretation
step that the same document pre-registers in Table 7. The caption is the
arbiter: `tools/check_docs_consistency.py` verifies that every stage it
names appears in the rendered figure.

Usage::

    python tools/render_concept_figure.py            # write the tracked figure
    python tools/render_concept_figure.py --check    # verify the tracked copies
"""

import argparse
import sys
from pathlib import Path

NL = chr(10)

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURE_RELPATH = Path("docs") / "figures" / "01-concept-schematic.svg"

# The figure is the rendered form of the pipeline the pre-registered Figure 1
# caption in `docs/RESULTS.md` describes: blood RNA-seq is cleaned up,
# batch corrected, classified against gold-standard labels, validated on a
# held-out cohort, and finally carried into the multimodal progression
# benchmark, with the pathway analysis branching off the classifier.
NODES = {
    "A": ("input", ("AMP-PD blood RNA-seq",)),
    "Q": ("model", ("QC + normalization",)),
    "B": ("model", ("Batch correction", "inside training folds")),
    "C": ("model", ("Subtype classifier", "trained on gold-standard labels")),
    "V": ("decision", ("Cohort-held-out", "validation", "κ ≥ 0.6")),
    "G": ("output", ("Progression-proxy", "validation vs the multimodal", "benchmark")),
    "P": ("output", ("Pathway enrichment", "immune, lysosomal")),
}

EDGES = (
    ("A", "Q"),
    ("Q", "B"),
    ("B", "C"),
    ("C", "V"),
    ("V", "G"),
    ("C", "P"),
)

# The main chain runs left to right in these columns.
MAIN_COLUMNS = (("A",), ("Q",), ("B",), ("C",), ("V",), ("G",))

# A branch node hangs below its parent and has no outgoing edge. The mapping
# is child to parent.
BRANCHES = {"P": "C"}

# Documents that embed the canonical Mermaid source. The figure and the
# Mermaid must describe the same pipeline, so the check compares both against
# the table above rather than against each other.
MERMAID_EMBEDDER_RELPATHS = (
    Path("docs") / "figures" / "concept_figure.md",
    Path("docs") / "EXTENDED_INTRODUCTION.md",
)

FONT_SIZE = 13
TITLE_SIZE = 16
LINE_HEIGHT = 20
CHAR_WIDTH_RATIO = 0.60  # Conservative width of one character per font size.
PAD_X = 14
PAD_Y = 16
COLUMN_GAP = 46
BRANCH_OFFSET = 150
DIAMOND_HALF_HEIGHT = 74
MARGIN = 26

# Presentation attributes rather than a stylesheet, so the figure renders the
# same way in a browser, in a Markdown preview, and in a PDF conversion.
STYLES = {
    "input": ("#eef2f7", "#5b6b7f"),
    "model": ("#e7f0f8", "#3f6ea5"),
    "decision": ("#fdf3e0", "#b07d2b"),
    "output": ("#eaf4ec", "#3f7d52"),
}
TEXT_COLOR = "#1f2933"
EDGE_COLOR = "#5b6b7f"
FONT_FAMILY = "Helvetica, Arial, sans-serif"


def canonical_mermaid() -> str:
    """Return the canonical Mermaid source derived from the node table.

    Every node is declared once and then referenced by its bare identifier, so
    the block stays readable and the declarations cannot contradict the edges.

    Returns:
        The Mermaid block, without the surrounding code fence.
    """
    lines = ["flowchart LR"]
    for node_id in NODES:
        lines.append("    " + _mermaid_node(node_id))
    for source, target in EDGES:
        lines.append("    " + source + " --> " + target)
    return NL.join(lines)


def _mermaid_node(node_id: str) -> str:
    """Return the Mermaid node declaration for `node_id`.

    Args:
        node_id: Identifier of a node in the `NODES` table.

    Returns:
        The quoted node declaration, using the decision shape for the
        validation gate.
    """
    kind, lines = NODES[node_id]
    label = "<br/>".join(lines)
    if kind == "decision":
        return node_id + "{" + chr(34) + label + chr(34) + "}"
    return node_id + "[" + chr(34) + label + chr(34) + "]"


def _text_width(lines: tuple) -> float:
    """Return the estimated rendered width of the widest line.

    Args:
        lines: The text lines of a node label.

    Returns:
        The estimated width in user units.
    """
    return max(len(line) for line in lines) * FONT_SIZE * CHAR_WIDTH_RATIO


def _node_size(node_id: str) -> tuple:
    """Return the drawn size of a node.

    Args:
        node_id: Identifier of a node in the `NODES` table.

    Returns:
        A `(width, height)` pair in user units.
    """
    kind, lines = NODES[node_id]
    width = _text_width(lines) + 2 * PAD_X
    height = len(lines) * LINE_HEIGHT + 2 * PAD_Y
    if kind == "decision":
        # A rhombus is drawn around the text, so the inscribed width available
        # at the first and last text line is narrower than the full width.
        inset = 1.0 - (LINE_HEIGHT / 2.0) / DIAMOND_HALF_HEIGHT
        width = 2.0 * (max(_text_width(lines) / (2.0 * inset), 60.0) + 14.0)
    return width, height


def _fmt(value: float) -> str:
    """Format a coordinate without trailing zeros, so output stays stable.

    Args:
        value: The coordinate in user units.

    Returns:
        The formatted coordinate.
    """
    text = ("%.2f" % value).rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _column_index() -> dict:
    """Return the column each node is drawn in.

    A branch node shares the column of its parent, so the two are aligned on
    the vertical axis.

    Returns:
        A mapping from node identifier to column index.
    """
    index = {}
    for position, column in enumerate(MAIN_COLUMNS):
        for node_id in column:
            index[node_id] = position
    for child, parent in BRANCHES.items():
        index[child] = index[parent]
    return index


def _layout() -> dict:
    """Compute the position and size of every node and the canvas.

    Returns:
        A mapping with the canvas size and the per-node geometry.
    """
    sizes = {node_id: _node_size(node_id) for node_id in NODES}
    index = _column_index()

    column_widths = []
    for position in range(len(MAIN_COLUMNS)):
        width = 0.0
        for node_id, node_position in index.items():
            if node_position == position:
                width = max(width, sizes[node_id][0])
        column_widths.append(width)

    total_width = (
        sum(column_widths) + COLUMN_GAP * (len(MAIN_COLUMNS) - 1) + 2 * MARGIN
    )

    main_height = 0.0
    for column in MAIN_COLUMNS:
        for node_id in column:
            kind, _ = NODES[node_id]
            height = sizes[node_id][1]
            if kind == "decision":
                height = 2 * DIAMOND_HALF_HEIGHT
            main_height = max(main_height, height)
    main_centre = TITLE_SIZE + 26 + main_height / 2.0

    boxes = {}
    x = MARGIN
    for position, column_width in enumerate(column_widths):
        centre_x = x + column_width / 2.0
        for node_id, node_position in index.items():
            if node_position != position:
                continue
            width, height = sizes[node_id]
            kind, _ = NODES[node_id]
            if kind == "decision":
                height = 2 * DIAMOND_HALF_HEIGHT
            if node_id in BRANCHES:
                centre_y = main_centre + BRANCH_OFFSET
            else:
                centre_y = main_centre
            boxes[node_id] = {
                "cx": centre_x,
                "cy": centre_y,
                "width": width,
                "height": height,
            }
        x += column_width + COLUMN_GAP

    bottom = 0.0
    for box in boxes.values():
        bottom = max(bottom, box["cy"] + box["height"] / 2.0)
    canvas_height = bottom + MARGIN

    return {"boxes": boxes, "width": total_width, "height": canvas_height}


def _edge_points(source: str, target: str, layout: dict) -> list:
    """Return the polyline routing one edge between two nodes.

    Args:
        source: Identifier of the upstream node.
        target: Identifier of the downstream node.
        layout: The computed layout.

    Returns:
        A list of `(x, y)` points; the last point is the arrow tip.
    """
    boxes = layout["boxes"]
    src = boxes[source]
    dst = boxes[target]
    kind = NODES[target][0]

    if kind == "decision":
        # Aim at the midpoint of the sloped diamond edge facing the source.
        left = (dst["cx"] - dst["width"] / 2.0, dst["cy"])
        top = (dst["cx"], dst["cy"] - DIAMOND_HALF_HEIGHT)
        anchor = ((left[0] + top[0]) / 2.0, (left[1] + top[1]) / 2.0)
        return [(src["cx"] + src["width"] / 2.0, src["cy"]), anchor]

    if target in BRANCHES:
        # A branch hangs below its parent, so the edge drops straight down.
        if abs(src["cx"] - dst["cx"]) > 1:
            raise ValueError(
                "branch edge " + source + " to " + target + " is not aligned"
            )
        return [
            (src["cx"], src["cy"] + src["height"] / 2.0),
            (dst["cx"], dst["cy"] - dst["height"] / 2.0),
        ]

    start = (src["cx"] + src["width"] / 2.0, src["cy"])
    end = (dst["cx"] - dst["width"] / 2.0, dst["cy"])
    if abs(start[1] - end[1]) > 1:
        raise ValueError(
            "edge " + source + " to " + target + " does not join two rows"
        )
    return [start, end]


def render_svg() -> str:
    """Return the rendered SVG figure.

    Returns:
        The SVG document as text.
    """
    layout = _layout()
    boxes = layout["boxes"]
    quote = chr(34)
    parts = [
        "<?xml version=" + quote + "1.0" + quote + " encoding=" + quote + "UTF-8"
        + quote + "?>",
        (
            "<svg xmlns=" + quote + "http://www.w3.org/2000/svg" + quote
            + " viewBox=" + quote + "0 0 " + _fmt(layout["width"])
            + " " + _fmt(layout["height"]) + quote
            + " width=" + quote + _fmt(layout["width"]) + quote
            + " height=" + quote + _fmt(layout["height"]) + quote
            + " role=" + quote + "img" + quote
            + " aria-labelledby=" + quote + "figure-title figure-desc" + quote
            + ">"
        ),
        "  <title id=" + quote + "figure-title" + quote
        + ">Blood-transcriptomic proxy concept pipeline</title>",
        (
            "  <desc id=" + quote + "figure-desc" + quote + ">"
            "AMP-PD blood RNA-seq is quality-controlled, normalized and "
            "batch-corrected; a classifier trained on gold-standard "
            "multimodal subtype labels predicts subtype membership from "
            "blood alone; the proxy is accepted only when it agrees with "
            "the gold standard on a held-out cohort, and it then has to "
            "reproduce the multimodal progression stratification, while "
            "pathway enrichment explains which biology the blood signal "
            "reflects.</desc>"
        ),
        "  <defs>",
        (
            "    <marker id=" + quote + "arrowhead" + quote
            + " markerWidth=" + quote + "12" + quote
            + " markerHeight=" + quote + "10" + quote
            + " refX=" + quote + "10" + quote
            + " refY=" + quote + "5" + quote
            + " orient=" + quote + "auto" + quote
            + " markerUnits=" + quote + "userSpaceOnUse" + quote + ">"
        ),
        (
            "      <path d=" + quote + "M 0 0 L 12 5 L 0 10 z" + quote
            + " fill=" + quote + EDGE_COLOR + quote + "/>"
        ),
        "    </marker>",
        "  </defs>",
        (
            "  <rect x=" + quote + "0" + quote + " y=" + quote + "0" + quote
            + " width=" + quote + _fmt(layout["width"]) + quote
            + " height=" + quote + _fmt(layout["height"]) + quote
            + " fill=" + quote + "#ffffff" + quote + "/>"
        ),
        (
            "  <text x=" + quote + _fmt(MARGIN) + quote + " y=" + quote
            + _fmt(TITLE_SIZE + 8) + quote
            + " font-family=" + quote + FONT_FAMILY + quote
            + " font-size=" + quote + str(TITLE_SIZE) + quote
            + " font-weight=" + quote + "bold" + quote
            + " fill=" + quote + TEXT_COLOR + quote + ">"
            "Concept pipeline: from blood RNA-seq to a validated "
            "subtype proxy</text>"
        ),
    ]

    for source, target in EDGES:
        points = _edge_points(source, target, layout)
        path = " ".join(
            ("M" if position == 0 else "L") + " " + _fmt(x) + " " + _fmt(y)
            for position, (x, y) in enumerate(points)
        )
        parts.append(
            "  <path d=" + quote + path + quote + " fill=" + quote + "none"
            + " stroke=" + quote + EDGE_COLOR + quote
            + " stroke-width=" + quote + "2" + quote
            + " marker-end=" + quote + "url(#arrowhead)" + quote + "/>"
        )

    for node_id, (kind, lines) in NODES.items():
        box = boxes[node_id]
        fill, stroke = STYLES[kind]
        if kind == "decision":
            half_w = box["width"] / 2.0
            half_h = DIAMOND_HALF_HEIGHT
            points = " ".join(
                _fmt(x) + "," + _fmt(y)
                for x, y in (
                    (box["cx"], box["cy"] - half_h),
                    (box["cx"] + half_w, box["cy"]),
                    (box["cx"], box["cy"] + half_h),
                    (box["cx"] - half_w, box["cy"]),
                )
            )
            parts.append(
                "  <polygon points=" + quote + points + quote
                + " fill=" + quote + fill + quote
                + " stroke=" + quote + stroke + quote
                + " stroke-width=" + quote + "2" + quote + "/>"
            )
        else:
            parts.append(
                "  <rect x=" + quote + _fmt(box["cx"] - box["width"] / 2.0)
                + quote + " y=" + quote + _fmt(box["cy"] - box["height"] / 2.0)
                + quote + " width=" + quote + _fmt(box["width"]) + quote
                + " height=" + quote + _fmt(box["height"]) + quote
                + " rx=" + quote + "8" + quote
                + " fill=" + quote + fill + quote
                + " stroke=" + quote + stroke + quote
                + " stroke-width=" + quote + "2" + quote + "/>"
            )
        first_baseline = (
            box["cy"] - (len(lines) - 1) * LINE_HEIGHT / 2.0 + FONT_SIZE / 3.0
        )
        for position, line in enumerate(lines):
            parts.append(
                "  <text x=" + quote + _fmt(box["cx"]) + quote + " y=" + quote
                + _fmt(first_baseline + position * LINE_HEIGHT) + quote
                + " font-family=" + quote + FONT_FAMILY + quote
                + " font-size=" + quote + str(FONT_SIZE) + quote
                + " fill=" + quote + TEXT_COLOR + quote
                + " text-anchor=" + quote + "middle" + quote + ">"
                + _escape(line) + "</text>"
            )

    parts.append("</svg>")
    return NL.join(parts) + NL


def _escape(text: str) -> str:
    """Escape the characters that are special in XML text.

    Args:
        text: The text to escape.

    Returns:
        The escaped text.
    """
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _mermaid_blocks(text: str) -> list:
    """Return every fenced Mermaid block found in a document.

    Args:
        text: The document text.

    Returns:
        The list of block contents, without the fences.
    """
    fence = chr(96) * 3
    blocks = []
    lines = text.splitlines()
    position = 0
    while position < len(lines):
        if lines[position].strip() == fence + "mermaid":
            body = []
            position += 1
            while position < len(lines) and lines[position].strip() != fence:
                body.append(lines[position].rstrip())
                position += 1
            blocks.append(NL.join(body))
        position += 1
    return blocks


def figure_problems(root: Path = None) -> list:
    """Return the ways in which the tracked figure and its source disagree.

    Args:
        root: The repository root to inspect. Defaults to the repository that
            contains this script.

    Returns:
        A list of human-readable problems; empty when everything matches.
    """
    root = Path(root) if root is not None else REPO_ROOT
    figure_path = root / FIGURE_RELPATH
    problems = []

    if not figure_path.exists():
        problems.append("missing tracked figure: " + FIGURE_RELPATH.as_posix())
    else:
        tracked = figure_path.read_bytes()
        rendered = render_svg().encode("utf-8")
        if tracked != rendered:
            problems.append(
                "tracked figure differs from a fresh rendering; "
                + "run `python tools/render_concept_figure.py`"
            )

    expected = canonical_mermaid()
    for relpath in MERMAID_EMBEDDER_RELPATHS:
        path = root / relpath
        if not path.exists():
            problems.append("missing document: " + relpath.as_posix())
            continue
        blocks = _mermaid_blocks(path.read_text(encoding="utf-8"))
        matches = [block for block in blocks if block.strip() == expected.strip()]
        if len(matches) != 1:
            problems.append(
                relpath.as_posix() + ": expected the canonical pipeline Mermaid "
                + "block exactly once, found " + str(len(matches))
                + " in " + str(len(blocks)) + " block(s)"
            )
    return problems


def check(root: Path = None) -> int:
    """Verify the tracked figure and the embedded Mermaid sources.

    Args:
        root: The repository root to inspect. Defaults to the repository that
            contains this script.

    Returns:
        `0` when every tracked copy matches, `1` otherwise.
    """
    problems = figure_problems(root)
    if problems:
        print("FAIL: the tracked concept figure is not in sync with its source")
        for problem in problems:
            print("  - " + problem)
        return 1

    print(
        "PASS: the tracked concept figure matches a fresh rendering and both "
        + "Mermaid sources match the canonical pipeline"
    )
    return 0


def main(argv: list) -> int:
    """Run the renderer or the consistency check.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        The process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the tracked figure and Mermaid sources instead of writing",
    )
    args = parser.parse_args(argv)

    if args.check:
        return check()

    figure_path = REPO_ROOT / FIGURE_RELPATH
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    figure_path.write_text(render_svg(), encoding="utf-8")
    print("wrote " + FIGURE_RELPATH.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))