from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from boardfarm.os_release import update_image_details


class OsReleaseTests(unittest.TestCase):
    def test_updates_fields_without_replacing_symlink_or_other_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "usr" / "lib" / "os-release"
            target.parent.mkdir(parents=True)
            target.write_text('ID=boardfarm\nIMAGE_ID="old"\nIMAGE_VERSION="old"\nVARIANT_ID="old"\nNAME="Boardfarm"')
            link = root / "etc" / "os-release"
            link.parent.mkdir()
            link.symlink_to("../usr/lib/os-release")

            update_image_details(link, "boardfarm-image", "0.0.2-dev.1+g123.dirty", "development")
            self.assertIn('VARIANT_ID="development"\n', target.read_text())
            update_image_details(link, "boardfarm-image", "0.0.2-dev.2+g456", "production")

            self.assertTrue(link.is_symlink())
            self.assertEqual(
                target.read_text(),
                'ID=boardfarm\nNAME="Boardfarm"\n'
                'IMAGE_ID="boardfarm-image"\nIMAGE_VERSION="0.0.2-dev.2+g456"\n'
                'VARIANT_ID="production"\n',
            )

    def test_rejects_invalid_values_and_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "os-release"
            path.write_text("ID=boardfarm\n")
            for image_id, version, variant in (
                ("bad name", "1.0.0", "production"),
                ("boardfarm", '1.0.0";', "production"),
                ("boardfarm", "1.0.0", "bad variant"),
                ("boardfarm", "1.0.0", "staging"),
                ("boardfarm", "1.0.0", None),
            ):
                with self.assertRaises(ValueError):
                    update_image_details(path, image_id, version, variant)
            self.assertEqual(path.read_text(), "ID=boardfarm\n")
            with self.assertRaises(FileNotFoundError):
                update_image_details(Path(directory) / "missing", "boardfarm", "1.0.0", "production")


if __name__ == "__main__":
    unittest.main()
