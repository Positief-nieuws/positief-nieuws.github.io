"""Approval is only recorded for the exact prepared preview."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import publish_edition as publication


class PublicationApprovalTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.dossier = self.root / "dossier.json"
        self.original = {"approved": False, "approved_by": "", "evidence": "unchanged"}
        self.dossier.write_text(json.dumps(self.original))
        self.record = self.root / "preview.json"
        self.record.write_text(json.dumps({"diff": "original"}))
        for name, value in {
            "dossier_path": self.dossier,
            "preview_record": self.record,
            "check_files": ("2026-12-03", []),
            "snapshot": {"diff": "original"},
            "git": "",
        }.items():
            mock = patch.object(publication, name, return_value=value).start()
            self.addCleanup(patch.stopall) if name == "dossier_path" else None
            setattr(self, name + "_mock", mock)

    def test_explicit_approval_records_only_two_fields(self):
        publication.verify("Redacteur")
        self.assertEqual(json.loads(self.dossier.read_text()),
                         {**self.original, "approved": True, "approved_by": "Redacteur"})
        self.assertEqual(self.snapshot_mock.call_count, 2)
        self.git_mock.assert_any_call("add", "--", str(self.dossier))

    def test_changed_preview_never_records_approval(self):
        self.snapshot_mock.return_value = {"diff": "changed"}
        with self.assertRaisesRegex(ValueError, "wijken af"):
            publication.verify("Redacteur")
        self.assertEqual(json.loads(self.dossier.read_text()), self.original)

    def test_existing_verify_does_not_invent_approval(self):
        with self.assertRaisesRegex(ValueError, "Expliciete goedkeuring"):
            publication.verify()
        self.assertEqual(json.loads(self.dossier.read_text()), self.original)

    def test_blank_approver_rejected(self):
        with self.assertRaisesRegex(ValueError, "Naam"):
            publication.verify(" ")
        self.assertEqual(json.loads(self.dossier.read_text()), self.original)

    def test_changed_snapshot_after_approval_blocks_success(self):
        self.snapshot_mock.side_effect = [{"diff": "original"}, {"diff": "changed"}]
        with self.assertRaisesRegex(ValueError, "Publiceer niet"):
            publication.verify("Redacteur")
