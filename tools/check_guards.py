"""Prove that every documentation check in this repository can fail.

A check that cannot fail is worse than no check, because it looks like
coverage. This harness copies the tracked tree into a scratch directory, breaks
one thing at a time, and asserts that the corresponding check reports the
break. A mutation that applies nothing is itself a failure: the harness
reports how many mutations it actually applied.

Usage::

    python tools/check_guards.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_docs_consistency as checks  # noqa: E402 - the sibling tool lives beside this one.

REPO_ROOT = Path(__file__).resolve().parents[1]


def _replace(root: Path, relpath: str, old: str, new: str) -> bool:
    """Replace a string in a file of the scratch tree.

    Args:
        root: The scratch repository root.
        relpath: The repository-relative path of the file to edit.
        old: The text to replace.
        new: The replacement text.

    Returns:
        ``True`` when the replacement was applied.
    """
    path = root / relpath
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if old not in text:
        return False
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return True


def _break_link(root: Path) -> bool:
    """Point a relative link at a file that does not exist.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "(docs/METHODS.md)",
        "(docs/METHODS-ABSENT.md)",
    )


def _duplicate_table_label(root: Path) -> bool:
    """Give the README status table the number the pre-registered table has.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "**Repository status as of 2026-11-09.**",
        "**Table 1. Repository status as of 2026-11-09.**",
    )


def _collide_figure_label(root: Path) -> bool:
    """Give the concept figure a number the pre-registered register reserves.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/INTRODUCTION.md",
        "*Concept figure: a blood RNA signature",
        "**Figure 1. A blood RNA signature",
    )


def _diverge_reference_list(root: Path) -> bool:
    """Change one entry of the shared reference list in one document only.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "2021;20(5):385–397.",
        "2021;20(5):385–398.",
    )


def _undefined_citation(root: Path) -> bool:
    """Cite a reference number that the reference list does not define.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/INTRODUCTION.md",
        "validated in an independent PDBP cohort [7].",
        "validated in an independent PDBP cohort [7] [42].",
    )


def _corrupt_figure(root: Path) -> bool:
    """Change one character of the tracked figure.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    path = root / "docs" / "figures" / "01-concept-schematic.svg"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if "Cohort-held-out" not in text:
        return False
    path.write_text(text.replace("Cohort-held-out", "Cohort-held-oute", 1), encoding="utf-8")
    return True


def _diverge_mermaid(root: Path) -> bool:
    """Change the Mermaid source so it no longer matches the canonical pipeline.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/figures/concept_figure.md",
        "Batch correction<br/>inside training folds",
        "Batch correction<br/>inside the training folds",
    )


def _rename_pre_registered_stage(root: Path) -> bool:
    """Rename a stage in the pre-registered caption that the figure cannot show.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/RESULTS.md",
        "cohort-held-out validation",
        "leave-one-subject-out validation",
    )


def _add_analysis_package(root: Path) -> bool:
    """Create the ``src/`` directory the documentation says is not committed.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    package = root / "src"
    if package.exists():
        return False
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    return True


def _alter_batch_mean(root: Path) -> bool:
    """Change a stated batch mean so it no longer matches the table.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "X ≈ 132",
        "X ≈ 135",
    )


def _alter_corrected_count(root: Path) -> bool:
    """Change a stated corrected count so it no longer matches the table.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "153, 183, 158, 147, 177, 172",
        "155, 183, 158, 147, 177, 172",
    )


def _alter_accuracy(root: Path) -> bool:
    """Change the stated accuracy of the kappa example.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "**Accuracy** = 4/6",
        "**Accuracy** = 5/6",
    )


def _alter_kappa(root: Path) -> bool:
    """Change the stated kappa of the example.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "0.33",
        "0.55",
    )


def _alter_enrichment_expectation(root: Path) -> bool:
    """Change the stated expectation of the over-representation example.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "= 0.8 lysosome hits",
        "= 1.2 lysosome hits",
    )


def _unsourced_cohort_size(root: Path) -> bool:
    """Quote a cohort size that no introduction document supports.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "4,871 longitudinal samples",
        "8,500 longitudinal samples",
    )


def _unsourced_cohort_size_in_results(root: Path) -> bool:
    """Quote an unsourced cohort size in a pre-registered results table.

    The validation log and the verification record are exempt from the
    cohort-size check because they are dated historical records, so this
    mutation proves that the exemption is narrow: the scientific tables above
    them are still checked.

    Args:
        root: The scratch repository root.

    Returns:
        ``True`` when the mutation was applied.
    """
    return _replace(
        root,
        "docs/RESULTS.md",
        "| PPMI | — | — | — | — | — |",
        "| PPMI | 8,500 samples | — | — | — | — |",
    )


# Each entry names the check that must catch the mutation.
MUTATIONS = (
    ("broken-relative-link", "links", _break_link),
    ("duplicate-table-label", "numbering", _duplicate_table_label),
    ("figure-label-outside-register", "numbering", _collide_figure_label),
    ("diverged-reference-list", "references", _diverge_reference_list),
    ("undefined-citation", "references", _undefined_citation),
    ("corrupted-tracked-figure", "figure", _corrupt_figure),
    ("diverged-mermaid-source", "figure", _diverge_mermaid),
    ("renamed-pre-registered-stage", "pre-registered-stages", _rename_pre_registered_stage),
    ("unexpected-analysis-package", "code-claim", _add_analysis_package),
    ("altered-batch-mean", "batch-example", _alter_batch_mean),
    ("altered-corrected-count", "batch-example", _alter_corrected_count),
    ("altered-accuracy", "kappa-example", _alter_accuracy),
    ("altered-kappa", "kappa-example", _alter_kappa),
    ("altered-enrichment-expectation", "ora-example", _alter_enrichment_expectation),
    ("unsourced-cohort-size", "sample-counts", _unsourced_cohort_size),
    ("unsourced-cohort-size-in-results", "sample-counts", _unsourced_cohort_size_in_results),
)


def _copy_tree(destination: Path) -> None:
    """Copy the tracked tree into a scratch directory.

    Args:
        destination: The directory to copy into.
    """
    shutil.copytree(
        REPO_ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "__pycache__"),
    )


def main(argv: list) -> int:
    """Break one thing at a time and check that the right check notices.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        ``0`` when every mutation was caught, ``1`` otherwise.
    """
    if argv:
        print("this harness takes no arguments", file=sys.stderr)
        return 2

    failures = []
    applied = 0
    for name, check_name, mutate in MUTATIONS:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "tree"
            _copy_tree(root)
            if not mutate(root):
                failures.append(name + ": the mutation applied nothing")
                continue
            applied += 1
            problems = checks.run_checks(root, [check_name])[0][1]
            if problems is None:
                failures.append(name + ": the check " + check_name + " could not run")
                continue
            if not problems:
                failures.append(name + ": the check " + check_name + " did not notice")
                continue
            print("CAUGHT " + name + " by " + check_name + ": " + problems[0])

    if applied != len(MUTATIONS):
        failures.append(
            "only " + str(applied) + " of " + str(len(MUTATIONS))
            + " mutations were applied"
        )

    if failures:
        print(chr(10) + "FAIL: the checks are not able to fail", file=sys.stderr)
        for failure in failures:
            print("  - " + failure, file=sys.stderr)
        return 1

    print(chr(10) + "PASS: all " + str(applied) + " mutations were applied and caught")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))