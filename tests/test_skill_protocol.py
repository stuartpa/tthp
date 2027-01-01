import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skills" / "tthp" / "SKILL.md"


class HostCapabilityProtocolTests(unittest.TestCase):
    def test_search_only_host_replays_with_an_incompleteness_warning(self):
        skill = SKILL.read_text(encoding="utf-8").lower()
        self.assertIn("documents/tthp", skill)
        self.assertIn("may be incomplete: n events found by search", skill)
        self.assertIn("search for all `.json` files", skill)
        self.assertIn("missing from the search results", skill)
        self.assertNotIn("listing folders, never by searching", skill)

    def test_search_only_write_requires_readback_and_is_not_silent(self):
        skill = SKILL.read_text(encoding="utf-8").lower()
        self.assertIn("read the new file back by its returned id", skill)
        self.assertIn("include the directly read event in the replay", skill)
        self.assertIn("not saved", skill)
        self.assertIn("show the event json", skill)

    def test_attached_zip_is_a_read_only_supplied_set(self):
        skill = SKILL.read_text(encoding="utf-8").lower()
        self.assertIn("attached zip", skill)
        self.assertIn("complete set", skill)
        self.assertIn("do not use the zip as a fresh read before a live write", skill)

    def test_snapshot_first_cloud_reads_and_degraded_writes(self):
        skill = SKILL.read_text(encoding="utf-8").lower()
        for phrase in ("exact filename first", "by file id, then by url",
                       "after every verified event", "latest snapshot filename",
                       "head event filename", "refuse every write",
                       "documents/documents/copilot/created", "--unread"):
            self.assertIn(phrase, skill)

    def test_snapshot_backfill_and_verification_protocol(self):
        skill = SKILL.read_text(encoding="utf-8").lower()
        for phrase in ("offer to save a checkpoint", "without the owner's approval",
                       "one per accepted batch", "changes the requested filename",
                       "read it back by its returned id", "canonical integrity and state digest",
                       "--missing", "unsupported newer event schema as unread"):
            self.assertIn(phrase, skill)


if __name__ == "__main__":
    unittest.main()
