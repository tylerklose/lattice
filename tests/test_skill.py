from __future__ import annotations

import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/lattice/SKILL.md"


class LatticeSkillTests(unittest.TestCase):
    def test_frontmatter_follows_the_agent_skills_format(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        match = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
        self.assertIsNotNone(match)
        name, description = match.group(1), match.group(2)
        self.assertEqual("lattice", name)
        self.assertEqual(SKILL.parent.name, name)
        self.assertLessEqual(len(description), 1024)

    def test_upload_zip_holds_exactly_the_skill_file(self) -> None:
        # The zip is what people upload in the Claude app, so it must never drift from the skill.
        with zipfile.ZipFile(ROOT / "skills/lattice.zip") as archive:
            self.assertEqual(["lattice/SKILL.md"], archive.namelist())
            self.assertEqual(SKILL.read_bytes(), archive.read("lattice/SKILL.md"))


if __name__ == "__main__":
    unittest.main()
