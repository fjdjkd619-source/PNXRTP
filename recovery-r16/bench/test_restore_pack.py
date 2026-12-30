import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from restore_pack import restore, safe_path, sha


class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bundle = self.root / "bundle"
        (self.bundle / "pack-overlay").mkdir(parents=True)
        self.source = self.root / "source.zip"
        self.output = self.root / "output"
        with zipfile.ZipFile(self.source, "w") as archive:
            archive.writestr("root/pack.yml", b"old\r\n")
            archive.writestr("root/unchanged.schem", b"\x00\xffbinary")
        (self.bundle / "pack-overlay/pack.yml").write_bytes(b"fixed\r\n")
        self.manifest = {
            "source_archive_sha256": sha(self.source.read_bytes()),
            "source_prefix": "root/",
            "files": {
                "pack.yml": {"before": sha(b"old\r\n"), "after": sha(b"fixed\r\n")},
                "unchanged.schem": {"before": sha(b"\x00\xffbinary"), "after": sha(b"\x00\xffbinary")},
            },
        }
        self.save_manifest()

    def save_manifest(self):
        (self.bundle / "pack-manifest.json").write_text(json.dumps(self.manifest))

    def test_exact_bytes_and_binary_passthrough(self):
        self.assertEqual(restore(self.source, self.output, self.bundle), 2)
        self.assertEqual((self.output / "pack.yml").read_bytes(), b"fixed\r\n")
        self.assertEqual((self.output / "unchanged.schem").read_bytes(), b"\x00\xffbinary")

    def test_bad_archive_hash_no_output(self):
        self.source.write_bytes(self.source.read_bytes() + b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            restore(self.source, self.output, self.bundle)
        self.assertFalse(self.output.exists())

    def test_source_checkout(self):
        checkout = self.root / "checkout"
        checkout.mkdir()
        (checkout / "pack.yml").write_bytes(b"old\r\n")
        (checkout / "unchanged.schem").write_bytes(b"\x00\xffbinary")
        (checkout / "extra-doc.md").write_text("Not part of deployed pack")
        self.assertEqual(restore(checkout, self.output, self.bundle), 2)
        self.assertFalse((self.output / "extra-doc.md").exists())

    def test_source_checkout_mismatch(self):
        checkout = self.root / "checkout"
        checkout.mkdir()
        (checkout / "pack.yml").write_bytes(b"wrong")
        (checkout / "unchanged.schem").write_bytes(b"\x00\xffbinary")
        with self.assertRaisesRegex(ValueError, "Source mismatch"):
            restore(checkout, self.output, self.bundle)
        self.assertFalse(self.output.exists())

    def test_corrupt_overlay_no_output(self):
        (self.bundle / "pack-overlay/pack.yml").write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError, "Overlay"):
            restore(self.source, self.output, self.bundle)
        self.assertFalse(self.output.exists())

    def test_existing_output_not_overwritten(self):
        self.output.mkdir()
        with self.assertRaisesRegex(ValueError, "exists"):
            restore(self.source, self.output, self.bundle)

    def test_source_inventory(self):
        self.manifest["files"].pop("unchanged.schem")
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "inventory"):
            restore(self.source, self.output, self.bundle)

    def test_unsafe_paths(self):
        for name in ["/absolute", "../escape", "foo/../../escape", "foo\\escape", ""]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_path(name)


if __name__ == "__main__":
    unittest.main()
