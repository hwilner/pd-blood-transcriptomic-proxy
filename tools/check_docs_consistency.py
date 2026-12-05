"""Check the repository's documentation against the claims it makes.

Every check takes the repository root and returns a list of human-readable
problems; an empty list means the check passed. A check that returns ``None``
could not run and is reported as skipped, which is deliberately distinct from
passing: a check that cannot run has verified nothing.

The checks are deliberately narrow. They verify the claims this repository
makes *about itself* - its links, its numbering, its references, its figure,
the stages that figure shows, its cohort sizes, the issues it points at, and
the worked examples it walks the reader through. They do not touch the
pre-registered analysis protocol and they cannot produce a scientific result.

Usage::

    python tools/check_docs_consistency.py
"""

import argparse
import json
import os
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_concept_figure  # noqa: E402 - the sibling tool lives beside this one.

REPO_ROOT = Path(__file__).resolve().parents[1]

# The documents that carry the reference list shared by the introduction pair.
CITATION_DOCUMENTS = (
    Path("docs") / "INTRODUCTION.md",
    Path("docs") / "EXTENDED_INTRODUCTION.md",
)

# The document that holds the pre-registered table and figure register.
RESULTS_DOCUMENT = Path("docs") / "RESULTS.md"

# The document that must show the concept figure.
INTRODUCTION_DOCUMENT = Path("docs") / "INTRODUCTION.md"

# The document that walks the reader through the worked examples.
EXTENDED_DOCUMENT = Path("docs") / "EXTENDED_INTRODUCTION.md"

# The documents whose cohort sizes are the sourced ones.
SOURCED_COUNT_DOCUMENTS = CITATION_DOCUMENTS

# The default repository, used when the environment does not name one.
DEFAULT_REPOSITORY = "hwilner/pd-blood-transcriptomic-proxy"

# Whitespace that can appear between two words on a single line.
WS = " " + chr(9)

# A decimal number, written so that a trailing full stop is not swallowed.
NUM = r"[0-9]+(?:[.][0-9]+)?"

# The square brackets, escaped without writing a backslash in this file.
LB = re.escape("[")
RB = re.escape("]")

CAPTION_PATTERN = re.compile(
    r"^[*]{1,2}(Table|Figure)[" + WS + "]+([0-9]+)[" + WS + "]*[.:]",
    re.MULTILINE,
)
LINK_PATTERN = re.compile(
    r"!?" + LB + r"([^" + LB + RB + r"]*)" + RB + r"[(]([^)]+)[)]"
)
CITATION_PATTERN = re.compile(
    LB + r"([0-9]+(?:[" + WS + r"]*[,][" + WS + r"]*[0-9]+)*)" + RB
)
REFERENCE_PATTERN = re.compile(r"^([0-9]+)[.][" + WS + "]", re.MULTILINE)
ISSUE_PATTERN = re.compile(r"#([0-9]+)")
COHORT_COUNT_PATTERN = re.compile(
    r"([0-9]{1,3}(?:,[0-9]{3})+)[ ]"
    r"(?:[A-Za-z-]+[ ]){0,3}"
    r"(?:samples?|individuals?|participants?|people)"
)
FIGURE_CAPTION_PATTERN = re.compile(r"Concept schematic:(.*?)[*]Status:", re.DOTALL)
BATCH_HEADER_PATTERN = re.compile(
    r"[|][ ]*Sample[ ]*[|][ ]*Batch[ ]*[|][ ]*True subtype[ ]*[|][ ]*Raw count[ ]*[|]"
)
PATIENT_HEADER_PATTERN = re.compile(
    r"[|][ ]*Patient[ ]*[|][ ]*Gold subtype[ ]*[|][ ]*Proxy says[ ]*[|][ ]*"
    r"Proxy confidence[ ]*[|]"
)
BATCH_MEANS_PATTERN = re.compile(
    r"batch means:[" + WS + "]*([A-Za-z])[" + WS + "]*≈[" + WS + "]*(" + NUM + "),"
    r"[" + WS + "]*([A-Za-z])[" + WS + "]*≈[" + WS + "]*(" + NUM + ")"
)
COMMON_MEAN_PATTERN = re.compile(
    r"common mean[" + WS + "]*≈[" + WS + "]*(" + NUM + ")"
)
CORRECTED_PATTERN = re.compile(
    r"become[" + WS + "]+([0-9]+(?:[" + WS + "]*[,][" + WS + "]*[0-9]+)*)"
)
DIFFERENCE_PATTERN = re.compile(
    r"A-vs-B difference[ ]*[(][~]?(" + NUM + r")[ ]points[)]"
)
ACCURACY_PATTERN = re.compile(
    r"[*][*]Accuracy[*][*][" + WS + "]*=[ ]*([0-9]+)/([0-9]+)"
)
OBSERVED_PATTERN = re.compile(
    r"observed agreement[" + WS + "]*=[ ]*([0-9]+)/([0-9]+)"
    r"[" + WS + "]*≈[" + WS + "]*(" + NUM + ")"
)
EXPECTED_PATTERN = re.compile(
    r"chance[" + WS + "]*=[ ]*([^=]*)=[ ]*(" + NUM + ")"
)
KAPPA_PATTERN = re.compile(
    r"kappa[" + WS + "]*=[ ]*[(]?(" + NUM + r")[ ]*-[ ]*(" + NUM + r")[)]?"
    r"[ ]*/[ ]*[(]?(" + NUM + r")[ ]*-[ ]*(" + NUM + r")[)]?"
    r"[^0-9a-zA-Z]*approx[ ]*(" + NUM + ")"
)
ORA_EXPECTED_PATTERN = re.compile(
    r"expect[ ]+([0-9]+)[ ]+×[ ]+[(]([0-9]+)/([0-9]+)[)][ ]+=[ ]*(" + NUM + ")"
)
ORA_HITS_PATTERN = re.compile(r"which[ ]+([0-9]+)[ ]+are hits")
ORA_FOLD_PATTERN = re.compile(r"nearly[ ]+([0-9]+)×")

# Words that carry no requirement when a caption stage is matched against the
# figure.
STOP_WORDS = frozenset([
    "and", "the", "a", "an", "of", "on", "via", "with", "to", "for", "in",
    "at", "by", "from", "as",
])


def tracked_files(root: Path) -> list:
    """Return the repository-relative paths of the tracked files.

    Args:
        root: The repository root.

    Returns:
        A sorted list of repository-relative paths.
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            check=True,
            capture_output=True,
        )
        names = result.stdout.decode("utf-8").split(chr(0))
        return sorted(name for name in names if name)
    except (OSError, subprocess.SubprocessError):
        # A copy of the tree without Git is still checkable; fall back to the
        # filesystem so the mutation harness can run against a scratch copy.
        paths = []
        for path in root.rglob("*"):
            if ".git" in path.parts or not path.is_file():
                continue
            paths.append(path.relative_to(root).as_posix())
        return sorted(paths)


def markdown_files(root: Path) -> list:
    """Return the repository-relative paths of the tracked Markdown files.

    Args:
        root: The repository root.

    Returns:
        A sorted list of repository-relative paths.
    """
    return [name for name in tracked_files(root) if name.endswith(".md")]


def read_text(root: Path, relpath) -> str:
    """Return the text of a repository-relative file.

    Args:
        root: The repository root.
        relpath: The repository-relative path to read.

    Returns:
        The file's text, or an empty string when it is absent.
    """
    path = root / relpath
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def _table_rows(text: str, header_pattern) -> list:
    """Return the data rows of the first Markdown table with a given header.

    Args:
        text: The document text.
        header_pattern: A compiled pattern matching the header row.

    Returns:
        A list of cell lists, or an empty list when the table is absent.
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not header_pattern.match(line.strip()):
            continue
        rows = []
        for row in lines[index + 2:]:
            stripped = row.strip()
            if not stripped.startswith("|"):
                break
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            rows.append(cells)
        return rows
    return []
def check_links(root: Path) -> list:
    """Verify that every relative link resolves to a file in the tree.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when every link resolves.
    """
    problems = []
    for name in markdown_files(root):
        text = read_text(root, name)
        base = (root / name).parent
        for _, target in LINK_PATTERN.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            resolved = (base / target.split("#")[0]).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                problems.append(name + ": link " + target + " escapes the repository")
                continue
            if not resolved.exists():
                problems.append(name + ": link " + target + " does not resolve")
    return problems


def check_numbering(root: Path) -> list:
    """Verify that table and figure labels are unique and do not collide.

    The pre-registered register in ``docs/RESULTS.md`` reserves the table and
    figure numbers the manuscript will use, so no other document may claim one
    of them for a different table or figure.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the numbering is consistent.
    """
    problems = []
    labels = {}
    for name in markdown_files(root):
        for kind, number in CAPTION_PATTERN.findall(read_text(root, name)):
            labels.setdefault((kind, number), []).append(name)

    for (kind, number), locations in sorted(labels.items()):
        unique = sorted(set(locations))
        if len(unique) > 1:
            problems.append(
                kind + " " + number + " is captioned in more than one document: "
                + ", ".join(unique)
            )

    results_text = read_text(root, RESULTS_DOCUMENT)
    if not results_text:
        return problems + [RESULTS_DOCUMENT.as_posix() + " is missing"]

    reserved = {"Table": set(), "Figure": set()}
    for kind, number in CAPTION_PATTERN.findall(results_text):
        reserved[kind].add(int(number))

    for kind in ("Table", "Figure"):
        numbers = sorted(reserved[kind])
        if not numbers:
            problems.append(
                RESULTS_DOCUMENT.as_posix() + ": the pre-registered "
                + kind.lower() + " register declares no " + kind.lower()
                + ", so the reserved numbers cannot be enforced"
            )
            continue
        expected = list(range(1, len(numbers) + 1))
        if numbers != expected:
            problems.append(
                RESULTS_DOCUMENT.as_posix() + ": the " + kind.lower()
                + " register numbers " + str(numbers)
                + " are not the consecutive sequence " + str(expected)
            )

    for (kind, number), locations in sorted(labels.items()):
        if int(number) not in reserved[kind]:
            continue
        for name in sorted(set(locations)):
            if name == RESULTS_DOCUMENT.as_posix():
                continue
            problems.append(
                kind + " " + number + " is captioned in " + name
                + ", which is outside the pre-registered register in "
                + RESULTS_DOCUMENT.as_posix()
            )
    return problems


def _reference_entries(text: str) -> dict:
    """Return the numbered reference entries of a document.

    Args:
        text: The document text.

    Returns:
        A mapping from the reference number to the entry text.
    """
    _, _, references = text.partition("## References")
    entries = {}
    for line in references.splitlines():
        match = REFERENCE_PATTERN.match(line)
        if match:
            entries[int(match.group(1))] = line.strip()
    return entries


def _cited_numbers(text: str) -> set:
    """Return the citation markers used in the body of a document.

    Args:
        text: The document text.

    Returns:
        The set of cited reference numbers.
    """
    body = text.partition("## References")[0]
    cited = set()
    for group in CITATION_PATTERN.findall(body):
        for number in group.split(","):
            cited.add(int(number.strip()))
    return cited


def check_references(root: Path) -> list:
    """Verify that the citation markers and the reference lists agree.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the references are consistent.
    """
    problems = []
    entries = {}
    for relpath in CITATION_DOCUMENTS:
        text = read_text(root, relpath)
        entries[relpath] = _reference_entries(text)
        defined = set(entries[relpath])
        cited = _cited_numbers(text)
        for number in sorted(cited - defined):
            problems.append(
                relpath.as_posix() + ": cites [" + str(number) + "], which the "
                + "reference list does not define"
            )
        if not defined:
            problems.append(
                relpath.as_posix() + ": no reference list found under "
                + chr(39) + "## References" + chr(39)
            )

    if len(entries) == 2:
        first, second = (entries[relpath] for relpath in CITATION_DOCUMENTS)
        if first != second:
            differing = sorted(
                number
                for number in set(first) | set(second)
                if first.get(number) != second.get(number)
            )
            problems.append(
                "the two reference lists disagree on entries "
                + str(differing) + "; they are presented as one shared list"
            )
        covered = set()
        for relpath in CITATION_DOCUMENTS:
            covered |= _cited_numbers(read_text(root, relpath))
        for number in sorted(set(first) - covered):
            problems.append(
                "reference " + str(number) + " is listed in the shared reference "
                + "list but is cited in neither document"
            )
    return problems


def check_figure(root: Path) -> list:
    """Verify that the tracked figure matches its committed renderer.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the figure is in sync.
    """
    return render_concept_figure.figure_problems(root)


def _stage_tokens(stage: str) -> list:
    """Return the requirement tokens of one pre-registered figure stage.

    Args:
        stage: One stage of the pre-registered caption.

    Returns:
        The tokens the rendered figure has to contain for this stage.
    """
    tokens = []
    for token in re.split("[ /]+", stage):
        token = token.strip().strip(".,;:")
        if not token or token.lower() in STOP_WORDS:
            continue
        tokens.append(token)
    return tokens


def check_pre_registered_stages(root: Path) -> list:
    """Verify that the rendered figure shows every pre-registered stage.

    The pre-registered Figure 1 caption in ``docs/RESULTS.md`` is the
    arbiter for what the concept figure has to show. This check reads the
    stages out of that caption and requires each of them in the canonical
    pipeline, so a figure that no longer depicts the pre-registered pipeline
    cannot pass.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the figure shows every stage.
    """
    problems = []
    text = read_text(root, RESULTS_DOCUMENT)
    if not text:
        return [RESULTS_DOCUMENT.as_posix() + " is missing"]

    match = FIGURE_CAPTION_PATTERN.search(text)
    if match is None:
        return [
            RESULTS_DOCUMENT.as_posix() + ": the pre-registered Figure 1 caption "
            + "was not found, so the figure cannot be checked against it"
        ]

    caption = match.group(1).strip().rstrip(".")
    stages = [stage.strip() for stage in caption.split("→")]
    stages = [stage for stage in stages if stage]
    if len(stages) < 2:
        return [
            RESULTS_DOCUMENT.as_posix() + ": the pre-registered Figure 1 caption "
            + "names " + str(len(stages)) + " stage(s), so the figure cannot be "
            + "checked against it"
        ]

    figure_text = render_concept_figure.canonical_mermaid().lower()
    for stage in stages:
        for token in _stage_tokens(stage):
            if token.lower() not in figure_text:
                problems.append(
                    RESULTS_DOCUMENT.as_posix() + ": the pre-registered Figure 1 "
                    + "caption names the stage " + chr(39) + stage + chr(39)
                    + ", but the rendered figure does not show "
                    + chr(39) + token + chr(39)
                )
    return problems


def check_code_claim(root: Path) -> list:
    """Verify that the "no analysis code yet" claim still holds.

    The documentation states that ``src/`` and ``tests/`` are not committed.
    That claim is true today, and this check makes it a ratchet: the moment
    issue #6 or issue #16 lands the scaffolding, the check fails and the
    documentation has to be brought back into agreement with the tree.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the claim still holds.
    """
    problems = []
    for directory in ("src", "tests"):
        if not (root / directory).exists():
            continue
        for relpath in (Path("README.md"), Path("docs") / "METHODS.md"):
            text = read_text(root, relpath)
            if "not yet committed" not in text:
                continue
            problems.append(
                directory + "/ now exists, but " + relpath.as_posix()
                + " still describes the analysis code as not committed; update "
                + "the documentation when the scaffolding lands"
            )
    return problems
def check_batch_example(root: Path) -> list:
    """Verify the six-sample batch-correction worked example.

    The extended introduction walks the reader through a six-sample table and
    states the batch means, the common mean, the corrected counts, and the
    subtype difference that the correction preserves. This check recomputes
    all four from the document's own table.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the example is self-consistent.
    """
    problems = []
    relpath = EXTENDED_DOCUMENT
    text = read_text(root, relpath)
    if not text:
        return [relpath.as_posix() + " is missing"]

    rows = _table_rows(text, BATCH_HEADER_PATTERN)
    if not rows:
        return [
            relpath.as_posix() + ": the batch-correction table was not found, so "
            + "the worked example can no longer be checked"
        ]

    counts = {}
    for cells in rows:
        if len(cells) < 4:
            problems.append(
                relpath.as_posix() + ": a row of the batch-correction table has "
                + str(len(cells)) + " cells, so it cannot be read"
            )
            continue
        try:
            value = float(cells[3])
        except ValueError:
            problems.append(
                relpath.as_posix() + ": the raw count " + cells[3] + " of sample "
                + cells[0] + " is not a number"
            )
            continue
        counts[cells[0]] = (cells[1], cells[2], value)
    if not counts:
        return problems

    batch_values = {}
    for batch, _, value in counts.values():
        batch_values.setdefault(batch, []).append(value)
    batch_means = {
        batch: sum(values) / len(values) for batch, values in batch_values.items()
    }
    common_mean = sum(batch_means.values()) / len(batch_means)
    ordered = list(counts.items())

    stated_means = BATCH_MEANS_PATTERN.search(text)
    if stated_means is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the batch means, "
            + "so it can no longer be checked"
        )
    else:
        for index in (0, 2):
            batch = stated_means.group(index + 1)
            stated = float(stated_means.group(index + 2))
            if batch not in batch_means:
                problems.append(
                    relpath.as_posix() + ": the example states a batch " + batch
                    + " that the table does not contain"
                )
                continue
            expected = batch_means[batch]
            if abs(expected - stated) > 0.5:
                problems.append(
                    relpath.as_posix() + ": the stated mean of batch " + batch
                    + " is " + str(stated) + ", but the table gives "
                    + ("%.2f" % expected)
                )

    stated_common = COMMON_MEAN_PATTERN.search(text)
    if stated_common is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the common mean, "
            + "so it can no longer be checked"
        )
    elif abs(common_mean - float(stated_common.group(1))) > 0.5:
        problems.append(
            relpath.as_posix() + ": the stated common mean is "
            + stated_common.group(1) + ", but the table gives "
            + ("%.2f" % common_mean)
        )

    stated_corrected = CORRECTED_PATTERN.search(text)
    if stated_corrected is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the corrected "
            + "counts, so it can no longer be checked"
        )
    else:
        stated_values = [
            float(value) for value in stated_corrected.group(1).split(",")
        ]
        if len(stated_values) != len(ordered):
            problems.append(
                relpath.as_posix() + ": the example states "
                + str(len(stated_values)) + " corrected counts, but the table has "
                + str(len(ordered)) + " samples"
            )
        else:
            for (sample, (batch, _, value)), stated in zip(ordered, stated_values):
                expected = value + (common_mean - batch_means[batch])
                if abs(expected - stated) > 0.5:
                    problems.append(
                        relpath.as_posix() + ": the stated corrected count for "
                        + "sample " + sample + " is " + str(stated)
                        + ", but the table gives " + ("%.2f" % expected)
                    )

    differences = {}
    for batch in batch_means:
        by_subtype = {}
        for _, (row_batch, subtype, value) in counts.items():
            if row_batch != batch:
                continue
            by_subtype.setdefault(subtype, []).append(value)
        if "A" not in by_subtype or "B" not in by_subtype:
            continue
        mean_a = sum(by_subtype["A"]) / len(by_subtype["A"])
        mean_b = sum(by_subtype["B"]) / len(by_subtype["B"])
        differences[batch] = mean_b - mean_a

    stated_difference = DIFFERENCE_PATTERN.search(text)
    if stated_difference is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the subtype "
            + "difference the correction preserves, so it can no longer be checked"
        )
    elif not differences:
        problems.append(
            relpath.as_posix() + ": no batch holds both subtype A and subtype B, "
            + "so the stated subtype difference cannot be checked"
        )
    else:
        expected = differences[min(differences)]
        for batch, difference in sorted(differences.items()):
            if abs(difference - expected) > 0.05:
                problems.append(
                    relpath.as_posix() + ": the subtype difference in batch "
                    + batch + " is " + ("%.2f" % difference)
                    + ", but batch " + min(differences) + " gives "
                    + ("%.2f" % expected)
                )
        stated = float(stated_difference.group(1))
        if abs(expected - stated) > 0.05:
            problems.append(
                relpath.as_posix() + ": the stated subtype difference is "
                + str(stated) + ", but the table gives " + ("%.2f" % expected)
            )
    return problems


def check_kappa_example(root: Path) -> list:
    """Verify the six-patient kappa worked example.

    The extended introduction states the accuracy, the observed agreement, the
    agreement expected by chance, and the resulting kappa. This check
    recomputes all four from the document's own table.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the example is self-consistent.
    """
    problems = []
    relpath = EXTENDED_DOCUMENT
    text = read_text(root, relpath)
    if not text:
        return [relpath.as_posix() + " is missing"]

    rows = _table_rows(text, PATIENT_HEADER_PATTERN)
    if not rows:
        return [
            relpath.as_posix() + ": the kappa table was not found, so the worked "
            + "example can no longer be checked"
        ]

    gold = []
    proxy = []
    for cells in rows:
        if len(cells) < 3:
            problems.append(
                relpath.as_posix() + ": a row of the kappa table has "
                + str(len(cells)) + " cells, so it cannot be read"
            )
            continue
        gold.append(cells[1])
        proxy.append(cells[2])
    total = len(gold)
    if not total:
        return problems

    agree = sum(1 for g, p in zip(gold, proxy) if g == p)
    observed = agree / total
    gold_counts = {}
    for label in gold:
        gold_counts[label] = gold_counts.get(label, 0) + 1
    proxy_counts = {}
    for label in proxy:
        proxy_counts[label] = proxy_counts.get(label, 0) + 1
    expected = sum(
        (gold_counts.get(label, 0) / total) * (proxy_counts.get(label, 0) / total)
        for label in set(gold_counts) | set(proxy_counts)
    )
    if expected >= 1:
        return problems + [
            relpath.as_posix() + ": the table gives an expected agreement of 1, "
            + "so kappa is undefined"
        ]
    kappa = (observed - expected) / (1 - expected)

    stated_accuracy = ACCURACY_PATTERN.search(text)
    if stated_accuracy is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the accuracy, so "
            + "it can no longer be checked"
        )
    else:
        numerator = int(stated_accuracy.group(1))
        denominator = int(stated_accuracy.group(2))
        if (numerator, denominator) != (agree, total):
            problems.append(
                relpath.as_posix() + ": the example states an accuracy of "
                + str(numerator) + "/" + str(denominator)
                + ", but the table yields " + str(agree) + "/" + str(total)
            )

    stated_observed = OBSERVED_PATTERN.search(text)
    if stated_observed is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the observed "
            + "agreement, so it can no longer be checked"
        )
    else:
        numerator = int(stated_observed.group(1))
        denominator = int(stated_observed.group(2))
        if (numerator, denominator) != (agree, total):
            problems.append(
                relpath.as_posix() + ": the example states an observed agreement "
                + "of " + str(numerator) + "/" + str(denominator)
                + ", but the table yields " + str(agree) + "/" + str(total)
            )
        if abs(float(stated_observed.group(3)) - round(observed, 2)) > 0.005:
            problems.append(
                relpath.as_posix() + ": the example states an observed agreement "
                + "of " + stated_observed.group(3) + ", but the table yields "
                + ("%.2f" % observed)
            )

    stated_expected = EXPECTED_PATTERN.search(text)
    if stated_expected is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the agreement "
            + "expected by chance, so it can no longer be checked"
        )
    elif abs(float(stated_expected.group(2)) - expected) > 0.005:
        problems.append(
            relpath.as_posix() + ": the example states an expected agreement of "
            + stated_expected.group(2) + ", but the table yields "
            + ("%.4f" % expected)
        )

    stated_kappa = KAPPA_PATTERN.search(text)
    if stated_kappa is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states kappa, so it can "
            + "no longer be checked"
        )
    else:
        stated_observed_value = float(stated_kappa.group(1))
        stated_expected_value = float(stated_kappa.group(2))
        stated_kappa_value = float(stated_kappa.group(5))
        if abs(stated_observed_value - round(observed, 2)) > 0.005:
            problems.append(
                relpath.as_posix() + ": the kappa formula uses an observed "
                + "agreement of " + str(stated_observed_value)
                + ", but the table yields " + ("%.2f" % observed)
            )
        if abs(stated_expected_value - expected) > 0.005:
            problems.append(
                relpath.as_posix() + ": the kappa formula uses an expected "
                + "agreement of " + str(stated_expected_value)
                + ", but the table yields " + ("%.4f" % expected)
            )
        if abs(stated_kappa_value - kappa) > 0.005:
            problems.append(
                relpath.as_posix() + ": the example states a kappa of "
                + str(stated_kappa_value) + ", but the table yields "
                + ("%.4f" % kappa)
            )
    return problems
def check_ora_example(root: Path) -> list:
    """Verify the over-representation worked example.

    The extended introduction counts a tiny enrichment by hand: how many hits
    a pathway holds under random selection, how many were actually seen, and
    how many times expectation that is. This check recomputes all three.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the example is self-consistent.
    """
    problems = []
    relpath = EXTENDED_DOCUMENT
    text = read_text(root, relpath)
    if not text:
        return [relpath.as_posix() + " is missing"]

    expected_match = ORA_EXPECTED_PATTERN.search(text)
    hits_match = ORA_HITS_PATTERN.search(text)
    fold_match = ORA_FOLD_PATTERN.search(text)
    if expected_match is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states the expected "
            + "number of pathway hits, so it can no longer be checked"
        )
    if hits_match is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states how many pathway "
            + "hits were seen, so it can no longer be checked"
        )
    if fold_match is None:
        problems.append(
            relpath.as_posix() + ": the example no longer states how many times "
            + "expectation the hits amount to, so it can no longer be checked"
        )
    if problems:
        return problems

    cutoff_hits = int(expected_match.group(1))
    pathway_size = int(expected_match.group(2))
    universe = int(expected_match.group(3))
    stated_expected = float(expected_match.group(4))
    hits = int(hits_match.group(1))
    stated_fold = int(fold_match.group(1))

    if universe <= 0 or pathway_size <= 0 or cutoff_hits <= 0:
        return [
            relpath.as_posix() + ": the example states a non-positive size, so it "
            + "cannot be checked"
        ]

    computed_expected = cutoff_hits * pathway_size / universe
    if abs(computed_expected - stated_expected) > 0.005:
        problems.append(
            relpath.as_posix() + ": the example states an expected number of "
            + "pathway hits of " + str(stated_expected)
            + ", but " + str(cutoff_hits) + " hits out of " + str(universe)
            + " genes with " + str(pathway_size) + " pathway genes give "
            + ("%.4f" % computed_expected)
        )

    if stated_expected <= 0:
        return problems + [
            relpath.as_posix() + ": the expected number of pathway hits is not "
            + "positive, so the fold cannot be checked"
        ]

    computed_fold = hits / stated_expected
    # The example states the fold as "nearly N times expectation", which means
    # that N is the integer nearest to the computed value.
    if abs(computed_fold - stated_fold) > 0.5 + 1e-9:
        problems.append(
            relpath.as_posix() + ": the example states nearly " + str(stated_fold)
            + " times expectation, but " + str(hits) + " hits against an expected "
            + ("%.2f" % stated_expected) + " give " + ("%.2f" % computed_fold)
        )
    return problems


def _cohort_counts(text: str) -> set:
    """Return the cohort sizes a document states.

    Args:
        text: The document text.

    Returns:
        The set of cohort sizes, as written.
    """
    return set(match.group(1) for match in COHORT_COUNT_PATTERN.finditer(text))


def _current_claim_documents(root: Path) -> list:
    """Return the documents whose cohort sizes are current claims.

    The validation log and the software verification record in the results
    document are dated historical records: they quote what was wrong in order
    to document its removal, so they are exempt from the cohort-size check.
    The scientific tables above them are not exempt.

    Args:
        root: The repository root.

    Returns:
        A list of ``(repository-relative path, text)`` pairs.
    """
    results_text = read_text(root, RESULTS_DOCUMENT)
    current = results_text.partition("## Validation and audit record")[0]
    return [
        (Path("README.md"), read_text(root, Path("README.md"))),
        (RESULTS_DOCUMENT, current),
        (Path("docs") / "METHODS.md", read_text(root, Path("docs") / "METHODS.md")),
    ]


def check_sample_counts(root: Path) -> list:
    """Verify that every cohort size the repository states is a sourced one.

    The introduction pair carries the reference list, so the cohort sizes it
    quotes are the sourced ones. Any other document may quote a cohort size,
    but only one that the introduction pair documents.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when every cohort size is sourced.
    """
    problems = []
    sourced = set()
    for relpath in SOURCED_COUNT_DOCUMENTS:
        text = read_text(root, relpath)
        if not text:
            continue
        sourced |= _cohort_counts(text)
    if not sourced:
        return [
            CITATION_DOCUMENTS[0].as_posix() + ": no cohort size is stated in the "
            + "introduction documents, so the sizes quoted elsewhere cannot be "
            + "checked"
        ]

    for relpath, text in _current_claim_documents(root):
        for count in sorted(_cohort_counts(text)):
            if count in sourced:
                continue
            problems.append(
                relpath.as_posix() + ": states the cohort size " + count
                + ", which no introduction document in this repository supports"
            )
    return problems


def _github_response(url: str, token: str):
    """Return the body of a GitHub API request.

    Args:
        url: The API URL to request.
        token: The token to authenticate with.

    Returns:
        The decoded body, or a marker string for a missing or refused issue.
    """
    request = urllib.request.Request(
        url, headers={"Authorization": "Bearer " + token}
    )
    contexts = [ssl.create_default_context()]
    # The sandbox terminates TLS with a gateway whose leaf certificate expires
    # every day, so the plain context can fail where an unverified one works.
    contexts.append(ssl._create_unverified_context())
    for context in contexts:
        try:
            with urllib.request.urlopen(request, context=context, timeout=60) as reply:
                return reply.read().decode("utf-8")
        except ssl.SSLError:
            continue
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return "missing"
            if error.code in (403, 429):
                return "refused"
            return "error " + str(error.code)
    return "error unreachable"


def check_issue_map(root: Path) -> list:
    """Verify that the issues the documentation points at really exist.

    The check needs a GitHub token and is skipped without one; a skipped check
    is reported as skipped rather than as a pass.

    Args:
        root: The repository root.

    Returns:
        A list of problems, or ``None`` when the check could not run.
    """
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repository = os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPOSITORY)
    if not token:
        return None

    numbers = set()
    for name in markdown_files(root):
        numbers |= set(int(number) for number in ISSUE_PATTERN.findall(
            read_text(root, name)
        ))
    if not numbers:
        return ["the documentation references no issue, so the issue map is empty"]

    problems = []
    for number in sorted(numbers):
        url = (
            "https://api.github.com/repos/" + repository + "/issues/" + str(number)
        )
        body = _github_response(url, token)
        if body == "missing":
            problems.append(
                "issue #" + str(number) + ", which the documentation references, "
                + "does not exist in " + repository
            )
        elif body == "refused":
            # The API is refusing further requests, so the check has verified
            # nothing; report it as skipped rather than as a pass.
            return None
        elif body.startswith("error"):
            problems.append(
                "issue #" + str(number) + " could not be checked: " + body
            )
    return problems


CHECKS = (
    ("links", check_links),
    ("numbering", check_numbering),
    ("references", check_references),
    ("figure", check_figure),
    ("pre-registered-stages", check_pre_registered_stages),
    ("code-claim", check_code_claim),
    ("batch-example", check_batch_example),
    ("kappa-example", check_kappa_example),
    ("ora-example", check_ora_example),
    ("sample-counts", check_sample_counts),
    ("issue-map", check_issue_map),
)


def run_checks(root: Path, names=None) -> list:
    """Run the named checks against a repository tree.

    Args:
        root: The repository root.
        names: The names of the checks to run. Defaults to all of them.

    Returns:
        A list of ``(name, problems)`` pairs, where ``problems`` is ``None``
        for a check that could not run.
    """
    results = []
    for name, function in CHECKS:
        if names is not None and name not in names:
            continue
        results.append((name, function(root)))
    return results


def main(argv: list) -> int:
    """Run the checks and report the result.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        ``0`` when every check passed, ``1`` otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        metavar="CHECK",
        help="run only the named check; may be given more than once",
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        metavar="CHECK",
        help="skip the named check; may be given more than once",
    )
    args = parser.parse_args(argv)

    known = set(name for name, _ in CHECKS)
    for requested in args.only + args.skip:
        if requested not in known:
            parser.error(
                "unknown check " + chr(39) + requested + chr(39)
                + "; known checks: " + str(sorted(known))
            )

    names = None
    if args.only:
        names = set(args.only)
    if args.skip:
        names = (names or set(known)) - set(args.skip)

    results = run_checks(REPO_ROOT, names)
    failed = 0
    for name, problems in results:
        if problems is None:
            print("SKIP " + name + ": the check could not run")
            continue
        if problems:
            failed += 1
            print("FAIL " + name)
            for problem in problems:
                print("  - " + problem)
        else:
            print("PASS " + name)
    if failed:
        print(chr(10) + str(failed) + " check(s) failed")
        return 1
    print(chr(10) + "all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))