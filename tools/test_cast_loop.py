"""Keep software actors, actual AI relays and unresolved readback distinct."""
import copy
import hashlib
import io
import json
from pathlib import Path
import unittest
import zipfile

from check_cast_loop import check, validate_record
from verify_open_cast_return import canonical_digest, manifest, read_archive

ROOT = Path(__file__).resolve().parents[1]


class CastLoopTests(unittest.TestCase):
    def setUp(self):
        folder = ROOT / 'docs/testing/records/2026-12-21-open-cast-gates-01'
        self.record = json.loads((folder/'receipt.json').read_text())
        self.verification = json.loads((folder/'verification.json').read_text())

    def test_current_record_is_consistent(self):
        self.assertGreaterEqual(check()['cycles'], 1)

    def test_software_seats_do_not_erase_outer_ai_relay(self):
        changed = copy.deepcopy(self.record)
        changed['status_layers']['outer_ai_relay'] = 'NOT_RUN'
        with self.assertRaises(ValueError): validate_record(changed, self.verification)

    def test_unresolved_output_cannot_be_marked_verified(self):
        changed = copy.deepcopy(self.record)
        changed['finding']['disposition'] = 'resolved'
        with self.assertRaises(ValueError): validate_record(changed, self.verification)

    def test_native_replay_does_not_fill_pilot(self):
        changed = copy.deepcopy(self.record)
        changed['status_layers']['controlled_pilot'] = 'completed'
        with self.assertRaises(ValueError): validate_record(changed, self.verification)

    def test_first_reviewer_mismatches_are_retained(self):
        changed = copy.deepcopy(self.record)
        changed['review_corrections'] = changed['review_corrections'][-1:]
        with self.assertRaises(ValueError): validate_record(changed, self.verification)

    def test_runtime_artifact_digest_uses_canonical_json_text(self):
        text = 'A source says “open”.\n'
        expected = 'sha256:' + hashlib.sha256(json.dumps(text, ensure_ascii=False,
            sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.assertEqual(canonical_digest(text), expected)
        self.assertNotEqual(canonical_digest(text), 'sha256:' + hashlib.sha256(text.encode()).hexdigest())

    def test_manifest_rejects_changed_and_unlisted_bytes(self):
        content = b'preserved first output'
        files = {'first.txt': content, 'manifest.json': json.dumps({'first.txt':hashlib.sha256(content).hexdigest()}).encode()}
        self.assertEqual(manifest(files, 'manifest.json'), 1)
        with self.assertRaises(ValueError): manifest({**files, 'first.txt':b'changed'}, 'manifest.json')
        with self.assertRaises(ValueError): manifest({**files, 'unlisted.txt':b'new'}, 'manifest.json')

    def test_archive_does_not_accept_unsafe_member_paths(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive: archive.writestr('../outside.txt', 'no extraction')
        with self.assertRaises(ValueError): read_archive(stream.getvalue())


if __name__ == '__main__':
    unittest.main()
