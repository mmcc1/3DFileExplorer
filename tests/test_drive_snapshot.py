import unittest

from datetime import datetime

from dataclasses import FrozenInstanceError

from models.drive_type import DriveType

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.filesystem_warning import FilesystemWarning


class DriveSnapshotTests(unittest.TestCase):

    def setUp(self):

        self.enumerated_at = datetime.now()

        self.drive = DriveMetadata(
            letter="C",
            drive_type=DriveType.FIXED
        )

        self.warning = FilesystemWarning(
            path="D:\\",
            operation="drive_type",
            message="Drive classification failed."
        )


    def test_enumeration_timestamp(self):

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at
        )

        self.assertEqual(
            snapshot.enumerated_at,
            self.enumerated_at
        )


    def test_empty_snapshot(self):

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at
        )

        self.assertTrue(
            snapshot.is_empty
        )

        self.assertEqual(
            snapshot.drive_count,
            0
        )


    def test_drive_count(self):

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at,
            drives=(self.drive,)
        )

        self.assertEqual(
            snapshot.drive_count,
            1
        )

        self.assertFalse(
            snapshot.is_empty
        )


    def test_warning_count(self):

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at,
            warnings=(self.warning,)
        )

        self.assertEqual(
            snapshot.warning_count,
            1
        )

        self.assertTrue(
            snapshot.has_warnings
        )


    def test_no_warnings(self):

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at
        )

        self.assertFalse(
            snapshot.has_warnings
        )

        self.assertEqual(
            snapshot.warning_count,
            0
        )


    def test_drive_collection_converted_to_tuple(self):

        drives = [
            self.drive
        ]

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at,
            drives=drives
        )

        self.assertIsInstance(
            snapshot.drives,
            tuple
        )

        drives.clear()

        self.assertEqual(
            snapshot.drive_count,
            1
        )


    def test_warning_collection_converted_to_tuple(self):

        warnings = [
            self.warning
        ]

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at,
            warnings=warnings
        )

        self.assertIsInstance(
            snapshot.warnings,
            tuple
        )

        warnings.clear()

        self.assertEqual(
            snapshot.warning_count,
            1
        )


    def test_invalid_timestamp(self):

        with self.assertRaises(ValueError):

            DriveSnapshot(
                enumerated_at="invalid"
            )


    def test_invalid_drive_metadata(self):

        with self.assertRaises(TypeError):

            DriveSnapshot(
                enumerated_at=self.enumerated_at,
                drives=(object(),)
            )


    def test_invalid_warning(self):

        with self.assertRaises(TypeError):

            DriveSnapshot(
                enumerated_at=self.enumerated_at,
                warnings=(object(),)
            )


    def test_duplicate_drive_letter(self):

        duplicate = DriveMetadata(
            letter="c",
            drive_type=DriveType.UNKNOWN
        )

        with self.assertRaises(ValueError):

            DriveSnapshot(
                enumerated_at=self.enumerated_at,
                drives=(
                    self.drive,
                    duplicate
                )
            )


    def test_snapshot_is_immutable(self):

        snapshot = DriveSnapshot(
            enumerated_at=self.enumerated_at
        )

        with self.assertRaises(FrozenInstanceError):

            snapshot.drives = (
                self.drive,
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )