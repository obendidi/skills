#!/usr/bin/env python3
"""Lint obendidi/skills: frontmatter YAML, size budgets, links, README parity, and hygiene."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml  # type: ignore[import-untyped]
except ImportError:
    yaml = None

CORE_WORKFLOW_SKILLS = {"ambition", "quick", "feature", "lab", "review", "council", "pr"}
MAX_CORE_LINES = 75
MAX_LINE_CHARS = 700
MAX_DESC_BYTES = 340

SECRET_PATTERNS = [
    re.compile(r"sk-(?:ant-[A-Za-z0-9_-]{16,}|proj-[A-Za-z0-9_-]{16,}|[A-Za-z0-9]{20,})"),
    re.compile(r"(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})"),
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[0-9A-Za-z-]{10,}"),
    re.compile(r"hf_[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
CO_AUTHOR_RE = re.compile(r"(?im)^co-authored-by:\s")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, str | None]:
    """Return (meta, body, error). Uses PyYAML if installed, plus strict stdlib YAML checks."""
    if not text.startswith("---\n"):
        return {}, "", "missing YAML frontmatter opening '---'"
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, "", "missing YAML frontmatter closing '---'"
    raw_fm = text[4:end]
    body = text[end + 5 :]

    if yaml is not None:
        try:
            loaded = yaml.safe_load(raw_fm)
        except Exception as exc:
            return {}, body, f"invalid YAML frontmatter: {exc}"
        if not isinstance(loaded, dict):
            return {}, body, "YAML frontmatter must be a mapping"
        meta = {str(k): ("" if v is None else str(v).strip()) for k, v in loaded.items()}
        return meta, body, None

    # Stdlib fallback: supports block scalars, plain multi-line scalars, and rejects unquoted ': '.
    meta = {}
    lines = raw_fm.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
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

        is_quoted = (len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"))
        if val and not is_quoted and ": " in val:
            return {}, body, f"invalid YAML in '{key}': unquoted ': ' inside scalar value"

        parts = [val] if val else []
        i += 1
        while i < len(lines) and lines[i].startswith("  "):
            sub = lines[i].strip()
            # Stop if this is a nested mapping (e.g. metadata:\n  author: ...)
            if not val and re.match(r"^[A-Za-z0-9_-]+:\s", sub):
                parts = []
                while i < len(lines) and (lines[i].startswith("  ") or lines[i].strip() == ""):
                    i += 1
                break
            if sub and not is_quoted and ": " in sub:
                return {}, body, f"invalid YAML in '{key}': unquoted ': ' inside continuation line"
            if sub:
                parts.append(sub)
            i += 1

        joined = " ".join(parts).strip()
        if len(joined) >= 2 and joined[0] == joined[-1] and joined[0] in ('"', "'"):
            joined = joined[1:-1]
        meta[key] = joined
    return meta, body, None


def check_links(md_path: Path, repo_root: Path, errors: list[str]) -> None:
    text = md_path.read_text(encoding="utf-8", errors="replace")
    stripped = re.sub(r"```.*?```", "", text, flags=re.S)
    resolved_root = repo_root.resolve()
    for target in MD_LINK_RE.findall(stripped):
        target = target.strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        rel = target.split("#", 1)[0]
        if not rel:
            continue
        resolved = (md_path.parent / rel).resolve()
        if not resolved.is_relative_to(resolved_root):
            errors.append(f"{md_path.relative_to(repo_root)}: relative link escapes repo root -> {target}")
        elif not resolved.exists():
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
        meta, _, fm_err = parse_frontmatter(text)
        if fm_err:
            errors.append(f"skills/{name}/SKILL.md: {fm_err}")
        else:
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
        has_license = (skill_dir / "LICENSE").is_file() or (skill_dir / "LICENSE.txt").is_file()
        has_fm_license = bool(meta.get("license"))
        if source_file.is_file():
            src_txt = source_file.read_text(encoding="utf-8")
            for required_key in ("repo:", "path:", "commit:"):
                if required_key not in src_txt:
                    errors.append(f"skills/{name}/SOURCE: missing '{required_key}'")
            if not has_license:
                errors.append(f"skills/{name}: third-party SOURCE present without LICENSE")
        elif has_license or has_fm_license:
            errors.append(f"skills/{name}: third-party LICENSE/license metadata present without SOURCE")

        for md in skill_dir.rglob("*.md"):
            check_links(md, repo_root, errors)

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

    # Secret scan across repo files (skip symlinks, binaries, linter + its tests).
    for path in sorted(repo_root.rglob("*")):
        if ".git" in path.parts or "__pycache__" in path.parts or path.is_symlink() or not path.is_file():
            continue
        if path.suffix in (".pyc", ".png", ".jpg", ".webp", ".mp4"):
            continue
        if path.name in ("lint_skills.py", "test_lint_skills.py"):
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(txt):
                errors.append(f"{path.relative_to(repo_root)}: matched secret pattern {pat.pattern}")

    # Git hygiene: no tracked bytecode, and no Co-Authored-By trailers on unmerged commits.
    if (repo_root / ".git").exists():
        res = subprocess.run(["git", "-C", str(repo_root), "ls-files"], capture_output=True, text=True, check=False)
        if res.returncode == 0:
            for rel in res.stdout.splitlines():
                if "__pycache__" in rel or rel.endswith(".pyc"):
                    errors.append(f"Tracked bytecode file in git: {rel}")
        log_res = subprocess.run(
            ["git", "-C", str(repo_root), "log", "origin/main..HEAD", "--format=%H %B"],
            capture_output=True,
            text=True,
            check=False,
        )
        if log_res.returncode == 0 and CO_AUTHOR_RE.search(log_res.stdout):
            errors.append("Commit message in origin/main..HEAD contains forbidden Co-Authored-By trailer")

    # In-memory syntax check for bundled Python scripts (never writes __pycache__).
    local_llm = repo_root / "skills" / "local-llm" / "scripts" / "local-llm"
    if local_llm.is_file():
        try:
            compile(local_llm.read_bytes(), str(local_llm), "exec")
        except SyntaxError as exc:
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
