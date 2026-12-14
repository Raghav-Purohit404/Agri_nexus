"""Structural book quality checks run before each chapter commit."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs" / "book"
sys.path.insert(0, str(ROOT))


def lint(paths: list[Path]) -> list[str]:
    problems = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        relative = path.relative_to(ROOT).as_posix()
        if not text.strip():
            problems.append(f"{relative}: empty file")
        marker_text = re.sub(r"(?m)^\|.*\|$", "", text)  # historical table rows preserve exact commit subjects
        if re.search(r"\b(?:TODO|TBD|PLACEHOLDER)\b", marker_text, re.I) and "/labs/" not in relative and "/smoke/" not in relative:
            problems.append(f"{relative}: unresolved placeholder marker")
        blocks = re.findall(r"```([^\n]*)\n(.*?)```", text, flags=re.S)
        for header, body in blocks:
            if not re.search(r"(?:path=|file=)", header):
                problems.append(f"{relative}: code block lacks a source/illustrative path header")
            if len(body.splitlines()) > 60:
                problems.append(f"{relative}: code block exceeds 60 lines")
            if "HALO" in header and "ILLUSTRATIVE" not in header.upper():
                problems.append(f"{relative}: HALO code must be labelled illustrative")
        for marker in re.findall(r"<!-- snippet:([^:]+):(\d+)-(\d+):sha256=([0-9a-f]{64}) -->", text):
            from tools.book_snippet import extract

            try:
                _, digest = extract(marker[0], int(marker[1]), int(marker[2]))
            except (ValueError, OSError) as error:
                problems.append(f"{relative}: invalid snippet {marker[0]}: {error}")
            else:
                if digest != marker[3]:
                    problems.append(f"{relative}: stale snippet source hash for {marker[0]}")
        for src in re.findall(r"<img[^>]+src=[\"']([^\"']+)", text):
            figure_path = BOOK / src if src.startswith("fig/") else path.parent / src
            if not figure_path.resolve().exists():
                problems.append(f"{relative}: missing figure {src}")
        if path.parent == BOOK / "chapters":
            headings = [m.group(1).strip().lower() for m in re.finditer(r"^#{2,3} (.+)$", text, re.M)]
            expected = ("what you will learn", "prerequisites", "chapter in brief", "common mistakes", "key takeaways", "study questions")
            for section in expected:
                if not any(section in heading for heading in headings):
                    problems.append(f"{relative}: missing required section '{section}'")
            section_matches = list(re.finditer(r"^#{2,3} .+$", text, re.M))
            for index, match in enumerate(section_matches):
                end = section_matches[index + 1].start() if index + 1 < len(section_matches) else len(text)
                section_text = text[match.end():end]
                if "hint" not in match.group(0).lower() and "study questions" not in match.group(0).lower() and len(re.findall(r"\b[\w’'-]+\b", section_text)) < 150:
                    problems.append(f"{relative}: subsection below 150 words: {match.group(0)[4:]}")
            chapter_match = re.match(r"(\d+)_", path.stem)
            labs_by_chapter = {6, 7, 8, 9, 10, 11, 18, 19, 20, 21, 22, 25}
            has_catalogue_lab = bool(chapter_match and int(chapter_match.group(1)) in labs_by_chapter)
            if has_catalogue_lab and not re.search(r"\b(?:Lab|Labs)\s+\d", text):
                problems.append(f"{relative}: catalogue lab link missing")
            if re.search(r"\[[^]]+\]\((?:chapter|vol(?:ume)?\s*\d)", text, re.I):
                problems.append(f"{relative}: unresolved chapter cross-reference placeholder")
    chapter_texts = [(p, p.read_text(encoding="utf-8")) for p in paths if p.parent == BOOK / "chapters"]
    seen: dict[str, Path] = {}
    for path, text in chapter_texts:
        for paragraph in re.split(r"\n\s*\n", text):
            normalized = re.sub(r"\W+", " ", paragraph.lower()).strip()
            if len(normalized.split()) >= 45:
                if normalized in seen:
                    problems.append(f"{path.relative_to(ROOT).as_posix()}: repeated paragraph also in {seen[normalized].name}")
                seen[normalized] = path
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    paths = [ROOT / item for item in args.paths] if args.paths else sorted((BOOK / "chapters").glob("*.md"))
    problems = lint(paths)
    if problems:
        print("\n".join(problems))
        return 1
    print(f"Book lint passed for {len(paths)} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
