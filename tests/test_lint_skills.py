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
            sdir = t / "skills" / "quick"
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


if __name__ == "__main__":
    unittest.main()
