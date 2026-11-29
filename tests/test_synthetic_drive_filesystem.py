import unittest

from datetime import datetime

from filesystem.synthetic_drive_filesystem import (
    SyntheticDriveFilesystem
)

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.drive_type import DriveType


class SyntheticDriveFilesystemTests(unittest.TestCase):

    def setUp(self):

        self.filesystem = SyntheticDriveFilesystem()


    def test_empty_snapshot(self):

        snapshot = self.filesystem.create_snapshot(
            0
        )

        self.assertIsInstance(

            snapshot,

            DriveSnapshot
        )

        self.assertTrue(
            snapshot.is_empty
        )

        self.assertEqual(

            snapshot.drives,

            ()
        )


    def test_single_drive_snapshot(self):

        snapshot = self.filesystem.create_snapshot(
            1
        )

        self.assertEqual(

            snapshot.drive_count,

            1
        )

        self.assertEqual(

            snapshot.drives[0].letter,

            "C"
        )


    def test_six_drive_snapshot(self):

        snapshot = self.filesystem.create_snapshot(
            6
        )

        letters = tuple(

            drive.letter

            for drive in snapshot.drives
        )

        self.assertEqual(

            letters,

            ("C", "D", "E", "F", "G", "H")
        )


    def test_maximum_drive_snapshot(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        self.assertEqual(

            snapshot.drive_count,

            26
        )

        letters = "".join(

            drive.letter

            for drive in snapshot.drives
        )

        self.assertEqual(

            letters,

            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )


    def test_all_supported_drive_counts(self):

        for count in range(27):

            with self.subTest(count=count):

                snapshot = (
                    self.filesystem.create_snapshot(
                        count
                    )
                )

                self.assertEqual(

                    snapshot.drive_count,

                    count
                )


    def test_invalid_drive_counts(self):

        values = (

            -1,

            27,

            1.5,

            True,

            None,

            "6"
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.filesystem.create_snapshot(
                        value
                    )


    def test_invalid_drive_indices(self):

        values = (

            -1,

            26,

            1.5,

            True,

            None,

            "0"
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.filesystem.create_drive(
                        value
                    )


    def test_snapshot_timestamp(self):

        before = datetime.now()

        snapshot = self.filesystem.create_snapshot(
            6
        )

        after = datetime.now()

        self.assertGreaterEqual(

            snapshot.enumerated_at,

            before
        )

        self.assertLessEqual(

            snapshot.enumerated_at,

            after
        )


    def test_snapshot_has_no_warnings(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        self.assertFalse(
            snapshot.has_warnings
        )

        self.assertEqual(

            snapshot.warning_count,

            0
        )


    def test_drive_metadata_types(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        for drive in snapshot.drives:

            self.assertIsInstance(

                drive,

                DriveMetadata
            )


    def test_drive_letters_are_unique(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        letters = {

            drive.letter

            for drive in snapshot.drives
        }

        self.assertEqual(

            len(letters),

            26
        )


    def test_drive_paths_are_unique(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        paths = {

            drive.absolute_path

            for drive in snapshot.drives
        }

        self.assertEqual(

            len(paths),

            26
        )


    def test_drive_display_names_are_unique(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        names = {

            drive.display_name

            for drive in snapshot.drives
        }

        self.assertEqual(

            len(names),

            26
        )


    def test_windows_drive(self):

        drive = self.filesystem.create_drive(
            0
        )

        self.assertEqual(

            drive.drive_type,

            DriveType.FIXED
        )

        self.assertEqual(

            drive.display_name,

            "Windows (C:)"
        )

        self.assertEqual(

            drive.volume_information.filesystem_name,

            "NTFS"
        )

        self.assertAlmostEqual(

            drive.storage_information
            .caller_utilisation_percentage,

            52.0
        )


    def test_projects_drive(self):

        drive = self.filesystem.create_drive(
            1
        )

        self.assertEqual(

            drive.display_name,

            "Projects (D:)"
        )

        self.assertEqual(

            drive.drive_type,

            DriveType.FIXED
        )

        self.assertAlmostEqual(

            drive.storage_information
            .caller_utilisation_percentage,

            85.0
        )


    def test_archive_drive(self):

        drive = self.filesystem.create_drive(
            2
        )

        self.assertEqual(

            drive.display_name,

            "Archive (E:)"
        )

        self.assertEqual(

            drive.drive_type,

            DriveType.FIXED
        )

        self.assertAlmostEqual(

            drive.storage_information
            .caller_utilisation_percentage,

            97.0
        )


    def test_removable_drive(self):

        drive = self.filesystem.create_drive(
            3
        )

        self.assertEqual(

            drive.drive_type,

            DriveType.REMOVABLE
        )

        self.assertEqual(

            drive.volume_information.filesystem_name,

            "exFAT"
        )

        self.assertAlmostEqual(

            drive.storage_information
            .caller_utilisation_percentage,

            35.0
        )


    def test_optical_drive(self):

        drive = self.filesystem.create_drive(
            4
        )

        self.assertEqual(

            drive.drive_type,

            DriveType.OPTICAL
        )

        self.assertEqual(

            drive.display_name,

            "G:"
        )

        self.assertIsNone(
            drive.volume_information
        )

        self.assertIsNone(
            drive.storage_information
        )


    def test_network_drive(self):

        drive = self.filesystem.create_drive(
            5
        )

        self.assertEqual(

            drive.drive_type,

            DriveType.NETWORK
        )

        self.assertEqual(

            drive.display_name,

            "Shared Storage (H:)"
        )

        self.assertAlmostEqual(

            drive.storage_information
            .caller_utilisation_percentage,

            75.0
        )


    def test_network_drive_quota_information(self):

        drive = self.filesystem.create_drive(
            5
        )

        information = drive.storage_information

        gib = self.filesystem.GIB

        self.assertEqual(

            information.caller_capacity_bytes,

            200 * gib
        )

        self.assertEqual(

            information.caller_used_bytes,

            150 * gib
        )

        self.assertEqual(

            information.caller_free_bytes,

            50 * gib
        )

        self.assertEqual(

            information.volume_free_bytes,

            400 * gib
        )


    def test_unrestricted_storage_information(self):

        for index in range(4):

            with self.subTest(index=index):

                drive = self.filesystem.create_drive(
                    index
                )

                information = drive.storage_information

                self.assertEqual(

                    information.caller_free_bytes,

                    information.volume_free_bytes
                )


    def test_repeated_scenarios(self):

        for index in range(6):

            with self.subTest(index=index):

                first = self.filesystem.create_drive(
                    index
                )

                second = self.filesystem.create_drive(
                    index + 6
                )

                self.assertNotEqual(

                    first.letter,

                    second.letter
                )

                self.assertEqual(

                    first.drive_type,

                    second.drive_type
                )

                self.assertEqual(

                    first.storage_information,

                    second.storage_information
                )


    def test_unique_volume_serial_numbers(self):

        snapshot = self.filesystem.create_snapshot(
            26
        )

        serial_numbers = [

            drive.volume_information.serial_number

            for drive in snapshot.drives

            if drive.has_volume_information
        ]

        self.assertEqual(

            len(serial_numbers),

            len(set(serial_numbers))
        )


    def test_deterministic_drive_metadata(self):

        first = self.filesystem.create_snapshot(
            26
        )

        second = self.filesystem.create_snapshot(
            26
        )

        self.assertEqual(

            first.drives,

            second.drives
        )


    def test_drive_metadata_consistent_across_counts(self):

        smaller = self.filesystem.create_snapshot(
            6
        )

        larger = self.filesystem.create_snapshot(
            26
        )

        larger_drives = {

            drive.letter: drive

            for drive in larger.drives
        }

        for drive in smaller.drives:

            self.assertEqual(

                drive,

                larger_drives[drive.letter]
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )