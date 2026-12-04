#!/usr/bin/env python3
"""Lint obendidi/skills: frontmatter, size budgets, links, README parity, and hygiene."""

from __future__ import annotations

import py_compile
import re
import subprocess
import sys
from pathlib import Path

CORE_WORKFLOW_SKILLS = {"ambition", "quick", "feature", "lab", "review", "council", "pr"}
MAX_CORE_LINES = 75
MAX_LINE_CHARS = 700
MAX_DESC_BYTES = 500

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)co-authored-by:\s"),
]

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    raw_fm = text[4:end]
    body = text[end + 5 :]
    meta: dict[str, str] = {}
    lines = raw_fm.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">-", "|", ">", "|-"):
            block: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or lines[i].strip() == ""):
                block.append(lines[i].strip())
                i += 1
            meta[key] = " ".join(x for x in block if x)
            continue
        meta[key] = val.strip('"').strip("'")
        i += 1
    return meta, body


def check_links(md_path: Path, repo_root: Path, errors: list[str]) -> None:
    text = md_path.read_text(encoding="utf-8", errors="replace")
    # Strip fenced code blocks so example snippets don't produce false link failures.
    stripped = re.sub(r"```.*?```", "", text, flags=re.S)
    for target in MD_LINK_RE.findall(stripped):
        target = target.strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        rel = target.split("#", 1)[0]
        if not rel:
            continue
        resolved = (md_path.parent / rel).resolve()
        if not resolved.exists():
            errors.append(f"{md_path.relative_to(repo_root)}: broken relative link -> {target}")


def lint_repo(repo_root: Path) -> list[str]:
    errors: list[str] = []
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        return [f"Missing skills/ directory in {repo_root}"]

    found_skills: set[str] = set()
    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        name = skill_dir.name
        found_skills.add(name)
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"skills/{name}: missing SKILL.md")
            continue

        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        parsed = parse_frontmatter(text)
        if parsed is None:
            errors.append(f"skills/{name}/SKILL.md: missing or invalid YAML frontmatter")
        else:
            meta, _ = parsed
            if meta.get("name") != name:
                errors.append(f"skills/{name}/SKILL.md: frontmatter name={meta.get('name')!r} != dir {name!r}")
            desc = meta.get("description", "")
            if not desc:
                errors.append(f"skills/{name}/SKILL.md: empty description")
            elif len(desc.encode("utf-8")) > MAX_DESC_BYTES:
                errors.append(
                    f"skills/{name}/SKILL.md: description is {len(desc.encode('utf-8'))} B (max {MAX_DESC_BYTES} B)"
                )

        if name in CORE_WORKFLOW_SKILLS and len(lines) > MAX_CORE_LINES:
            errors.append(f"skills/{name}/SKILL.md: {len(lines)} lines exceeds core cap ({MAX_CORE_LINES})")

        for idx, ln in enumerate(lines, 1):
            if len(ln) > MAX_LINE_CHARS:
                errors.append(
                    f"skills/{name}/SKILL.md:{idx}: line length {len(ln)} exceeds {MAX_LINE_CHARS} chars (stuffed paragraph)"
                )

        source_file = skill_dir / "SOURCE"
        if source_file.is_file():
            src_txt = source_file.read_text(encoding="utf-8")
            for required_key in ("repo:", "path:", "commit:"):
                if required_key not in src_txt:
                    errors.append(f"skills/{name}/SOURCE: missing '{required_key}'")
            if not ((skill_dir / "LICENSE").is_file() or (skill_dir / "LICENSE.txt").is_file()):
                errors.append(f"skills/{name}: third-party SOURCE present without LICENSE")

        for md in skill_dir.rglob("*.md"):
            check_links(md, repo_root, errors)

    # README parity check: every skill dir must be linked in README.md and vice versa.
    readme = repo_root / "README.md"
    if readme.is_file():
        check_links(readme, repo_root, errors)
        readme_text = readme.read_text(encoding="utf-8")
        readme_skills = set(re.findall(r"\(skills/([A-Za-z0-9_-]+)/SKILL\.md\)", readme_text))
        missing = sorted(found_skills - readme_skills)
        extra = sorted(readme_skills - found_skills)
        if missing:
            errors.append(f"README.md missing skill table links for: {', '.join(missing)}")
        if extra:
            errors.append(f"README.md links non-existent skills: {', '.join(extra)}")

    # Secret & attribution footer scan across tracked/text files.
    for path in sorted(repo_root.rglob("*")):
        if ".git" in path.parts or "__pycache__" in path.parts or not path.is_file():
            continue
        if path.suffix in (".pyc", ".png", ".jpg", ".webp", ".mp4"):
            continue
        if path.name == "lint_skills.py":
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(txt):
                errors.append(f"{path.relative_to(repo_root)}: matched forbidden pattern {pat.pattern}")

    # Check git tracked files for __pycache__ / *.pyc if inside a git repo.
    if (repo_root / ".git").exists():
        res = subprocess.run(
            ["git", "-C", str(repo_root), "ls-files"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            for rel in res.stdout.splitlines():
                if "__pycache__" in rel or rel.endswith(".pyc"):
                    errors.append(f"Tracked bytecode file in git: {rel}")

    # Syntax check bundled Python scripts.
    local_llm = repo_root / "skills" / "local-llm" / "scripts" / "local-llm"
    if local_llm.is_file():
        try:
            py_compile.compile(str(local_llm), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"skills/local-llm/scripts/local-llm syntax error: {exc}")

    return errors


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors = lint_repo(root)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(f"OK: {root.name} lint passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
