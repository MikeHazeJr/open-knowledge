"""Offline, repository-specific checks for the Open Knowledge roadmap and links."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
GOALS = ROOT / "docs" / "goals"


class Problem(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Problem(message)


def check_goals():
    index = (GOALS / "INDEX.md").read_text(encoding="utf-8")
    rows = [line.strip("|").split("|") for line in index.splitlines() if line.startswith("| G")]
    seen, complete = set(), set()
    files = set()
    for row in rows:
        require(len(row) == 6, "Malformed goal index row")
        key, title, status, dependencies, evidence, summary = (v.strip() for v in row)
        stage = status.partition(":")[0]
        link = re.fullmatch(r"\[[^\]]+\]\((G\d+[a-z]?-[\w-]+\.md)\)", title)
        require(link and link[1].startswith(key + "-") and key not in seen, f"{key}: invalid goal link or ID")
        seen.add(key)
        path = GOALS / link[1]
        files.add(path)
        require(path.is_file(), f"{key}: missing goal")
        goal = path.read_text(encoding="utf-8")
        header = goal.partition("\n## ")[0].splitlines()
        require(stage in {"baseline", "active", "done", "blocked", "not started"}, f"{key}: unknown status")
        require("Status: " + stage in header, f"{key}: mismatched goal status")
        require("Depends on: " + dependencies in header, f"{key}: mismatched dependencies")
        deps = set(re.findall(r"\bG\d+[a-z]?\b", dependencies))
        require(dependencies == "none" or deps, f"{key}: invalid dependency")
        if stage in {"done", "active"}:
            require(deps <= complete, f"{key}: incomplete dependency")
        if stage == "baseline":
            require(key == "G0", f"{key}: only the original roadmap is baseline")
            complete.add(key)
        elif stage == "done":
            require(summary and re.search(r"^Completed: \d{4}-\d{2}-\d{2}$", goal, re.M), f"{key}: missing closure")
            criteria = goal.partition("## Acceptance criteria\n")[2].partition("\n## ")[0]
            require("- [x]" in criteria and "- [ ]" not in criteria, f"{key}: incomplete criteria")
            verdicts = re.findall(r"^### Audit \d+, [\d-]+, commit ([a-f0-9]{40}): (.+)$", goal, re.M)
            require(verdicts and verdicts[-1][1] == "APPROVE", f"{key}: no independent approval")
            require(verdicts[-1][0][:7] in evidence, f"{key}: approval revision differs from index")
            require(goal.partition("## Summary\n")[2].strip(), f"{key}: missing summary")
            complete.add(key)
    require(files == set(GOALS.glob("G*.md")), "Index and goal files differ")
    require({"G0", "G1", "G1a", "G1b", "G1c", "G1d"} <= seen, "Missing M1 goal")
    roadmap = (ROOT / "MILESTONES.md").read_text(encoding="utf-8")
    parent = (GOALS / "G1-foundation.md").read_text(encoding="utf-8")
    for number, letter in enumerate("abcd", 1):
        mark = "x" if "G1" + letter in complete else " "
        require(f"- [{mark}] **G1{letter} is done**" in parent, f"G1{letter}: parent and child differ")
        require(f"- [{mark}] M1.{number} " in roadmap, f"M1.{number}: roadmap and goal differ")
        require(mark == "x" or "G1" not in complete, "Parent approved ahead of its children")
    return len(seen)


def anchors(text):
    """The project's Markdown uses simple headings and explicit curriculum anchors."""
    result = set(re.findall(r'<a (?:name|id)="([^"]+)"', text))
    for heading in re.findall(r"^#{1,6} (.+)$", text, re.M):
        result.add(re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-"))
    return result


def check_links():
    paths = [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"), *GOALS.glob("*.md")]
    pages = {p: p.read_text(encoding="utf-8") for p in paths}
    ids = {p: anchors(source) for p, source in pages.items()}
    count = 0
    for page, source in pages.items():
        # Check project-relative Markdown links only. External citations are editorial work.
        for link in re.findall(r"\]\(([^)\s]+)\)", source):
            parsed = urlsplit(link)
            if parsed.scheme == "https" and parsed.netloc:
                continue
            here = page.relative_to(ROOT)
            target = (page.parent / unquote(parsed.path)).resolve() if parsed.path else page
            require(not parsed.scheme and not parsed.netloc and target.is_relative_to(ROOT) and target.exists(),
                    f"{here}: invalid local link {link}")
            if parsed.fragment:
                require(unquote(parsed.fragment) in ids.get(target, set()), f"{here}: broken anchor {link}")
            count += 1
    return count


if __name__ == "__main__":
    try:
        print(f"OK · {check_goals()} goal records · {check_links()} local links")
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Project check failed: {exc}") from None
