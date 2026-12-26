#!/usr/bin/env python3
"""Validate local Markdown links and lab progress consistency in Web-Security-Notes.

Uses only the Python standard library. Run from anywhere:
    python scripts/validate_repo.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

FENCED_BLOCK_RE = re.compile(r"```[\s\S]*?```")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
EXTERNAL_SCHEME_RE = re.compile(r"^(?:https?:|mailto:|tel:|data:)", re.IGNORECASE)
NUMBERED_ROW_RE = re.compile(r"^\|\s*\d+\s*\|(.+)\|\s*$")
ROOT_TABLE_ROW_RE = re.compile(
    r"^\|\s*\[[^\]]+\]\(([^)]+)\)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|"
)


def iter_markdown_files() -> list[Path]:
    return sorted(
        p for p in ROOT.rglob("*.md") if ".git" not in p.parts
    )


def strip_optional_title(target: str) -> str:
    target = target.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")]
    return target.split()[0] if target else target


def validate_links(md_files: list[Path]) -> tuple[int, int, list[str]]:
    total = 0
    valid = 0
    broken: list[str] = []

    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8", errors="replace")
        stripped = FENCED_BLOCK_RE.sub("", text)
        rel_src = md_path.relative_to(ROOT).as_posix()

        for match in LINK_RE.finditer(stripped):
            raw = strip_optional_title(match.group(1))
            if not raw or raw.startswith("#") or EXTERNAL_SCHEME_RE.match(raw):
                continue

            path_part = raw.split("#", 1)[0]
            if not path_part:
                continue

            decoded = unquote(path_part)
            resolved = (md_path.parent / decoded).resolve()
            total += 1

            if resolved.exists():
                valid += 1
            else:
                broken.append(f"{rel_src} -> {raw}")

    return total, valid, broken


def classify_status(cell: str) -> str | None:
    upper = cell.upper()
    if "IMPLEMENTATION PENDING" in upper:
        return "pending"
    if "POSTPONED" in upper:
        return "postponed"
    if "SKIPPED" in upper:
        return "skipped"
    if "COMPLETED" in upper or "SOLVED" in upper:
        return "completed"
    return None


def count_tracker(tracker_path: Path) -> tuple[dict[str, int], list[str]]:
    counts = {"completed": 0, "postponed": 0, "skipped": 0, "pending": 0, "total": 0}
    duplicates: list[str] = []
    seen_names: set[str] = set()
    lines = tracker_path.read_text(encoding="utf-8", errors="replace").splitlines()

    # Parse numbered rows strictly within the `## Labs` section when present
    # so secondary detail tables (e.g., `## Skipped labs`) are not double-counted.
    labs_section_lines: list[str] = []
    in_labs = False
    has_labs_heading = any(line.strip() == "## Labs" for line in lines)
    if has_labs_heading:
        for line in lines:
            if line.strip() == "## Labs":
                in_labs = True
                continue
            if in_labs and line.startswith("## "):
                break
            if in_labs:
                labs_section_lines.append(line)
    else:
        labs_section_lines = lines

    table_rows = [NUMBERED_ROW_RE.match(line) for line in labs_section_lines]
    table_rows = [m for m in table_rows if m]

    if table_rows:
        for m in table_rows:
            cols = [c.strip() for c in m.group(1).split("|")]
            if not cols:
                continue
            name = cols[0]
            if name in seen_names:
                duplicates.append(name)
            seen_names.add(name)

            status = None
            for col in cols[1:]:
                status = classify_status(col)
                if status:
                    break
            if status:
                counts[status] += 1
            counts["total"] += 1
    else:
        section: str | None = None
        for line in lines:
            if line.startswith("## Completed"):
                section = "completed"
                continue
            if line.startswith("## Postponed"):
                section = "postponed"
                continue
            if line.startswith("## Skipped"):
                section = "skipped"
                continue
            if line.startswith("## "):
                section = None
                continue
            if section and line.startswith("- "):
                name = line[2:].strip()
                if name in seen_names:
                    duplicates.append(name)
                seen_names.add(name)
                counts[section] += 1
                counts["total"] += 1

    return counts, duplicates


def validate_progress_tables() -> list[str]:
    issues: list[str] = []
    root_readme = ROOT / "README.md"
    if not root_readme.exists():
        return ["Root README.md is missing."]

    lines = root_readme.read_text(encoding="utf-8", errors="replace").splitlines()
    sum_counts = {"completed": 0, "postponed": 0, "skipped": 0, "pending": 0, "total": 0}
    matched_rows = 0

    for line in lines:
        m = ROOT_TABLE_ROW_RE.match(line)
        if not m:
            continue
        matched_rows += 1
        rel_link = unquote(m.group(1))
        expected = {
            "completed": int(m.group(2)),
            "postponed": int(m.group(3)),
            "skipped": int(m.group(4)),
            "pending": int(m.group(5)),
            "total": int(m.group(6)),
        }
        for key in sum_counts:
            sum_counts[key] += expected[key]

        row_sum = (
            expected["completed"]
            + expected["postponed"]
            + expected["skipped"]
            + expected["pending"]
        )
        if row_sum != expected["total"]:
            issues.append(
                f"Root README row math mismatch for {rel_link}: "
                f"components sum to {row_sum}, total is {expected['total']}"
            )

        tracker_path = (ROOT / rel_link).resolve()
        if not tracker_path.exists():
            issues.append(f"Tracker listed in root README does not exist: {rel_link}")
            continue

        actual, duplicates = count_tracker(tracker_path)
        for dup in duplicates:
            issues.append(f"Duplicate lab entry in {rel_link}: {dup}")
        if actual != expected:
            issues.append(
                f"Progress mismatch for {rel_link}: "
                f"root README={expected}, tracker={actual}"
            )

    if matched_rows == 0:
        issues.append("No progress table rows found in root README.md.")

    # Verify the bold Total row in root README.md
    total_row_re = re.compile(
        r"^\|\s*\*\*Total\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|"
    )
    total_matches = [total_row_re.match(line) for line in lines]
    total_matches = [m for m in total_matches if m]
    if total_matches:
        tm = total_matches[0]
        listed_total = {
            "completed": int(tm.group(1)),
            "postponed": int(tm.group(2)),
            "skipped": int(tm.group(3)),
            "pending": int(tm.group(4)),
            "total": int(tm.group(5)),
        }
        if listed_total != sum_counts:
            issues.append(
                f"Root README Total row mismatch: listed={listed_total}, sum={sum_counts}"
            )
    else:
        issues.append("No bold Total row found in root README.md progress table.")

    return issues


def main() -> int:
    md_files = iter_markdown_files()
    total_links, valid_links, broken_links = validate_links(md_files)
    progress_issues = validate_progress_tables()

    print(f"Markdown files scanned: {len(md_files)}")
    print(f"Local links checked:    {total_links}")
    print(f"Valid local links:      {valid_links}")
    print(f"Broken local links:     {len(broken_links)}")
    for item in broken_links:
        print(f"  [BROKEN LINK] {item}")

    print(f"Progress issues:        {len(progress_issues)}")
    for issue in progress_issues:
        print(f"  [PROGRESS]    {issue}")

    if broken_links or progress_issues:
        return 1

    print("Validation PASSED: no broken links or progress mismatches.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
