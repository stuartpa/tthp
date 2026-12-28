import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VersionTests(unittest.TestCase):
    def test_manifest_skill_and_changelogs_agree(self):
        manifest = {}
        for line in (ROOT / "plugin.yaml").read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                key, value = line.split(": ", 1)
                manifest[key] = value
        version = manifest["version"]
        skill_dir = ROOT / manifest["skill_dir"]
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        packaged = (skill_dir / "references" / "changelog.md").read_text(encoding="utf-8")
        root = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertRegex(skill, rf"(?m)^Plugin version: {re.escape(version)}$")
        self.assertIn("## Version", skill)
        self.assertIn("references/changelog.md", skill)
        self.assertRegex(root, rf"(?m)^## {re.escape(version)} - \d{{4}}-\d{{2}}-\d{{2}}$")
        self.assertEqual(packaged, root)


if __name__ == "__main__":
    unittest.main()
