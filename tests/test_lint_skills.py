"""Unit tests for scripts/lint_skills.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import lint_skills  # noqa: E402


class LintSkillsTests(unittest.TestCase):
    def test_repo_passes(self):
        errors = lint_skills.lint_repo(ROOT)
        self.assertEqual(errors, [])

    def test_catches_frontmatter_link_and_line_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            sdir = t / "skills" / "feature"
            sdir.mkdir(parents=True)
            lines = ["---", "name: wrong", "description: ok", "---"] + ["x"] * 80 + ["[broken](missing.md)"]
            (sdir / "SKILL.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
            (t / "README.md").write_text("# Skills\n", encoding="utf-8")

            errors = lint_skills.lint_repo(t)
            joined = "\n".join(errors)
            self.assertIn("frontmatter name='wrong'", joined)
            self.assertIn("exceeds core cap", joined)
            self.assertIn("broken relative link", joined)
            self.assertIn("README.md missing skill table links", joined)

    def test_catches_unquoted_colon_multiline_budget_escape_and_license_without_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # 1. Invalid unquoted ': ' YAML
            s1 = t / "skills" / "bad-yaml"
            s1.mkdir(parents=True)
            (s1 / "SKILL.md").write_text(
                "---\nname: bad-yaml\ndescription: Foo: bar baz\n---\n# Body\n", encoding="utf-8"
            )
            # 2. Plain multi-line scalar exceeding 340 B + LICENSE without SOURCE + ../ link escape
            s2 = t / "skills" / "multi"
            s2.mkdir(parents=True)
            long_cont = "a" * 340
            (s2 / "SKILL.md").write_text(
                f"---\nname: multi\ndescription: Short line\n  {long_cont}\n---\n[escape](../../../etc/passwd)\n",
                encoding="utf-8",
            )
            (s2 / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (t / "README.md").write_text(
                "[a](skills/bad-yaml/SKILL.md) [b](skills/multi/SKILL.md)\n", encoding="utf-8"
            )

            errors = "\n".join(lint_skills.lint_repo(t))
            self.assertIn("invalid YAML", errors)
            self.assertIn("max 340 B", errors)
            self.assertIn("without SOURCE", errors)
            self.assertIn("escapes repo root", errors)


if __name__ == "__main__":
    unittest.main()
