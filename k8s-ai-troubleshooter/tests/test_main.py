import unittest
from pathlib import Path
from unittest.mock import patch

from k8s_troubleshooter.main import build_evidence_bundle, read_evidence


class EvidenceBundleTests(unittest.TestCase):
    def test_builds_bundle_and_respects_total_limit(self):
        bundle = build_evidence_bundle(
            [("first.log", "1234"), ("second.log", "abcdef")],
            max_chars=7,
        )

        self.assertIn("### Evidence file: first.log\n1234", bundle)
        self.assertIn("### Evidence file: second.log\nabc", bundle)
        self.assertIn("[TRUNCATED:", bundle)

    def test_read_evidence_rejects_non_utf8(self):
        decode_error = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")
        with patch.object(Path, "is_file", return_value=True), patch.object(
            Path, "read_text", side_effect=decode_error
        ):
            with self.assertRaisesRegex(ValueError, "must be UTF-8"):
                read_evidence(["binary.log"], max_chars=100)


if __name__ == "__main__":
    unittest.main()
