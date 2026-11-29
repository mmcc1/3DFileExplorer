import unittest

from datetime import datetime

from unittest.mock import Mock

from unittest.mock import call

from unittest.mock import patch

from models.drive_type import DriveType

from models.drive_snapshot import DriveSnapshot

from filesystem.drive_enumerator import DriveEnumerator

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)


class DriveEnumeratorTests(unittest.TestCase):

    def setUp(self):

        self.drive_api = Mock()

        self.drive_api.get_logical_drives.return_value = (
            "C",
            "D"
        )

        self.drive_api.get_drive_type.return_value = (
            DriveType.FIXED
        )

        self.enumerator = DriveEnumerator(
            drive_api=self.drive_api
        )


    def test_default_drive_api(self):

        with patch(
            "filesystem.drive_enumerator.WindowsDriveApi"
        ) as factory:

            enumerator = DriveEnumerator()

        factory.assert_called_once()

        self.assertIs(
            enumerator.drive_api,
            factory.return_value
        )


    def test_injected_drive_api(self):

        self.assertIs(
            self.enumerator.drive_api,
            self.drive_api
        )


    def test_snapshot_type(self):

        snapshot = self.enumerator.enumerate()

        self.assertIsInstance(
            snapshot,
            DriveSnapshot
        )


    def test_drive_count(self):

        snapshot = self.enumerator.enumerate()

        self.assertEqual(
            snapshot.drive_count,
            2
        )


    def test_drive_discovery_called_once(self):

        self.enumerator.enumerate()

        self.drive_api.get_logical_drives.assert_called_once()


    def test_root_paths_used_for_classification(self):

        self.enumerator.enumerate()

        expected_calls = [
            call("C:\\"),
            call("D:\\")
        ]

        self.assertEqual(
            self.drive_api.get_drive_type.call_args_list,
            expected_calls
        )


    def test_drive_classification(self):

        self.drive_api.get_drive_type.side_effect = (
            DriveType.FIXED,
            DriveType.NETWORK
        )

        snapshot = self.enumerator.enumerate()

        self.assertIs(
            snapshot.drives[0].drive_type,
            DriveType.FIXED
        )

        self.assertIs(
            snapshot.drives[1].drive_type,
            DriveType.NETWORK
        )


    def test_drive_sorting(self):

        self.drive_api.get_logical_drives.return_value = (
            "Z",
            "C",
            "A",
            "D"
        )

        snapshot = self.enumerator.enumerate()

        letters = tuple(

            metadata.letter

            for metadata in snapshot.drives
        )

        self.assertEqual(
            letters,
            ("A", "C", "D", "Z")
        )


    def test_enumeration_timestamp(self):

        before = datetime.now()

        snapshot = self.enumerator.enumerate()

        after = datetime.now()

        self.assertGreaterEqual(
            snapshot.enumerated_at,
            before
        )

        self.assertLessEqual(
            snapshot.enumerated_at,
            after
        )


    def test_empty_drive_collection(self):

        self.drive_api.get_logical_drives.return_value = ()

        snapshot = self.enumerator.enumerate()

        self.assertTrue(
            snapshot.is_empty
        )

        self.drive_api.get_drive_type.assert_not_called()


    def test_drive_discovery_failure(self):

        exception = OSError(
            5,
            "Drive discovery failed."
        )

        self.drive_api.get_logical_drives.side_effect = (
            exception
        )

        with self.assertRaises(
            DriveEnumerationError
        ) as context:

            self.enumerator.enumerate()

        self.assertIs(
            context.exception.original_exception,
            exception
        )

        self.assertIs(
            context.exception.__cause__,
            exception
        )

        self.assertEqual(
            context.exception.error_number,
            5
        )


    def test_classification_failure_preserves_drive(self):

        self.drive_api.get_drive_type.side_effect = (
            OSError("Classification failed."),
            DriveType.FIXED
        )

        snapshot = self.enumerator.enumerate()

        self.assertEqual(
            snapshot.drive_count,
            2
        )

        self.assertIs(
            snapshot.drives[0].drive_type,
            DriveType.UNKNOWN
        )

        self.assertIs(
            snapshot.drives[1].drive_type,
            DriveType.FIXED
        )


    def test_classification_failure_creates_warning(self):

        self.drive_api.get_drive_type.side_effect = (
            OSError("Classification failed."),
            DriveType.FIXED
        )

        snapshot = self.enumerator.enumerate()

        self.assertEqual(
            snapshot.warning_count,
            1
        )

        warning = snapshot.warnings[0]

        self.assertEqual(
            warning.path,
            "C:\\"
        )

        self.assertEqual(
            warning.operation,
            "drive_type"
        )


    def test_multiple_classification_failures(self):

        self.drive_api.get_drive_type.side_effect = (
            OSError("First failure."),
            OSError("Second failure.")
        )

        snapshot = self.enumerator.enumerate()

        self.assertEqual(
            snapshot.drive_count,
            2
        )

        self.assertEqual(
            snapshot.warning_count,
            2
        )


    def test_warning_sorting(self):

        self.drive_api.get_logical_drives.return_value = (
            "Z",
            "A"
        )

        self.drive_api.get_drive_type.side_effect = (
            OSError("First failure."),
            OSError("Second failure.")
        )

        snapshot = self.enumerator.enumerate()

        paths = tuple(

            warning.path

            for warning in snapshot.warnings
        )

        self.assertEqual(
            paths,
            ("A:\\", "Z:\\")
        )


    def test_unknown_drive_preserved(self):

        self.drive_api.get_drive_type.return_value = (
            DriveType.UNKNOWN
        )

        snapshot = self.enumerator.enumerate()

        self.assertEqual(
            snapshot.drive_count,
            2
        )

        self.assertFalse(
            snapshot.has_warnings
        )


    def test_drive_without_root_preserved(self):

        self.drive_api.get_drive_type.return_value = (
            DriveType.NO_ROOT_DIRECTORY
        )

        snapshot = self.enumerator.enumerate()

        self.assertEqual(
            snapshot.drive_count,
            2
        )

        self.assertIs(
            snapshot.drives[0].drive_type,
            DriveType.NO_ROOT_DIRECTORY
        )


    def test_invalid_drive_letter(self):

        self.drive_api.get_logical_drives.return_value = (
            "INVALID",
        )

        with self.assertRaises(ValueError):

            self.enumerator.enumerate()


    def test_invalid_drive_classification(self):

        self.drive_api.get_drive_type.return_value = (
            "invalid"
        )

        with self.assertRaises(ValueError):

            self.enumerator.enumerate()


    def test_duplicate_drive_letters(self):

        self.drive_api.get_logical_drives.return_value = (
            "C",
            "c"
        )

        with self.assertRaises(ValueError):

            self.enumerator.enumerate()


    def test_repeated_enumeration(self):

        first = self.enumerator.enumerate()

        self.drive_api.get_logical_drives.return_value = (
            "E",
        )

        second = self.enumerator.enumerate()

        self.assertEqual(
            first.drive_count,
            2
        )

        self.assertEqual(
            second.drive_count,
            1
        )

        self.assertEqual(
            second.drives[0].letter,
            "E"
        )

        self.assertIsNot(
            first,
            second
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )