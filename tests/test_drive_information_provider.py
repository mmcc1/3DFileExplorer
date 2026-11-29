import unittest

from datetime import datetime

from dataclasses import replace

from unittest.mock import Mock

from unittest.mock import call

from unittest.mock import patch

from models.drive_type import DriveType

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.filesystem_warning import FilesystemWarning

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)

from filesystem.drive_information_provider import (
    DriveInformationProvider
)


class DriveInformationProviderTests(unittest.TestCase):

    def setUp(self):

        self.metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED
        )

        self.volume_information = DriveVolumeInformation(

            volume_label="System",

            filesystem_name="NTFS",

            serial_number=0x1234ABCD,

            maximum_component_length=255,

            filesystem_flags=3
        )

        self.storage_information = DriveStorageInformation(

            total_bytes=1000,

            total_free_bytes=400,

            available_free_bytes=300
        )

        self.drive_api = Mock()

        self.drive_api.get_volume_information.return_value = (
            self.volume_information
        )

        self.drive_api.get_storage_information.return_value = (
            self.storage_information
        )

        self.provider = DriveInformationProvider(
            drive_api=self.drive_api
        )

        self.snapshot = DriveSnapshot(

            enumerated_at=datetime.now(),

            drives=(self.metadata,)
        )


    def test_default_drive_api(self):

        with patch(
            "filesystem.drive_information_provider.WindowsDriveApi"
        ) as factory:

            provider = DriveInformationProvider()

        factory.assert_called_once()

        self.assertIs(
            provider.drive_api,
            factory.return_value
        )


    def test_injected_drive_api(self):

        self.assertIs(
            self.provider.drive_api,
            self.drive_api
        )


    def test_enrich_drive(self):

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertIs(
            metadata.volume_information,
            self.volume_information
        )

        self.assertIs(
            metadata.storage_information,
            self.storage_information
        )

        self.assertEqual(
            warnings,
            ()
        )


    def test_original_metadata_unchanged(self):

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertIsNone(
            self.metadata.volume_information
        )

        self.assertIsNone(
            self.metadata.storage_information
        )

        self.assertIsNot(
            metadata,
            self.metadata
        )


    def test_drive_identity_preserved(self):

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertEqual(
            metadata.letter,
            self.metadata.letter
        )

        self.assertIs(
            metadata.drive_type,
            self.metadata.drive_type
        )

        self.assertEqual(
            metadata.absolute_path,
            self.metadata.absolute_path
        )


    def test_native_root_paths(self):

        self.provider.enrich_drive(
            self.metadata
        )

        self.drive_api.get_volume_information.assert_called_once_with(
            "C:\\"
        )

        self.drive_api.get_storage_information.assert_called_once_with(
            "C:\\"
        )


    def test_volume_information_failure(self):

        self.drive_api.get_volume_information.side_effect = (
            OSError(5, "Access denied.")
        )

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertIsNone(
            metadata.volume_information
        )

        self.assertIs(
            metadata.storage_information,
            self.storage_information
        )

        self.assertEqual(
            len(warnings),
            1
        )

        self.assertEqual(
            warnings[0].operation,
            "volume_information"
        )

        self.assertEqual(
            warnings[0].path,
            "C:\\"
        )

        self.assertEqual(
            warnings[0].error_number,
            5
        )


    def test_storage_information_failure(self):

        self.drive_api.get_storage_information.side_effect = (
            OSError("Storage information unavailable.")
        )

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertIs(
            metadata.volume_information,
            self.volume_information
        )

        self.assertIsNone(
            metadata.storage_information
        )

        self.assertEqual(
            len(warnings),
            1
        )

        self.assertEqual(
            warnings[0].operation,
            "storage_information"
        )


    def test_both_information_queries_fail(self):

        self.drive_api.get_volume_information.side_effect = (
            OSError("Volume failure.")
        )

        self.drive_api.get_storage_information.side_effect = (
            OSError("Storage failure.")
        )

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertIsNone(
            metadata.volume_information
        )

        self.assertIsNone(
            metadata.storage_information
        )

        self.assertEqual(
            len(warnings),
            2
        )

        self.assertEqual(
            metadata.letter,
            "C"
        )


    def test_windows_error_preserved(self):

        exception = OSError(
            5,
            "Access denied."
        )

        exception.winerror = 21

        self.drive_api.get_volume_information.side_effect = (
            exception
        )

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.assertEqual(
            warnings[0].windows_error,
            21
        )


    def test_enrich_snapshot(self):

        snapshot = self.provider.enrich_snapshot(
            self.snapshot
        )

        self.assertEqual(
            snapshot.drive_count,
            1
        )

        self.assertTrue(
            snapshot.drives[0].has_complete_information
        )


    def test_snapshot_timestamp_preserved(self):

        snapshot = self.provider.enrich_snapshot(
            self.snapshot
        )

        self.assertEqual(
            snapshot.enumerated_at,
            self.snapshot.enumerated_at
        )


    def test_original_snapshot_unchanged(self):

        snapshot = self.provider.enrich_snapshot(
            self.snapshot
        )

        self.assertIsNot(
            snapshot,
            self.snapshot
        )

        self.assertIs(
            self.snapshot.drives[0],
            self.metadata
        )

        self.assertFalse(
            self.snapshot.drives[0].has_complete_information
        )


    def test_existing_warnings_preserved(self):

        warning = FilesystemWarning(

            path="C:\\",

            operation="drive_type",

            message="Classification failed."
        )

        original = replace(

            self.snapshot,

            warnings=(warning,)
        )

        snapshot = self.provider.enrich_snapshot(
            original
        )

        self.assertEqual(
            snapshot.warnings,
            (warning,)
        )


    def test_warnings_accumulated(self):

        warning = FilesystemWarning(

            path="C:\\",

            operation="drive_type",

            message="Classification failed."
        )

        original = replace(

            self.snapshot,

            warnings=(warning,)
        )

        self.drive_api.get_storage_information.side_effect = (
            OSError("Storage failure.")
        )

        snapshot = self.provider.enrich_snapshot(
            original
        )

        self.assertEqual(
            snapshot.warning_count,
            2
        )

        self.assertIn(
            warning,
            snapshot.warnings
        )


    def test_multiple_drives(self):

        second_drive = DriveMetadata(

            letter="D",

            drive_type=DriveType.NETWORK
        )

        original = replace(

            self.snapshot,

            drives=(
                self.metadata,
                second_drive
            )
        )

        snapshot = self.provider.enrich_snapshot(
            original
        )

        self.assertEqual(
            snapshot.drive_count,
            2
        )

        expected_calls = [

            call("C:\\"),

            call("D:\\")
        ]

        self.assertEqual(
            self.drive_api.get_volume_information.call_args_list,
            expected_calls
        )

        self.assertEqual(
            self.drive_api.get_storage_information.call_args_list,
            expected_calls
        )


    def test_failure_does_not_prevent_other_drive_queries(self):

        second_drive = DriveMetadata(

            letter="D",

            drive_type=DriveType.NETWORK
        )

        original = replace(

            self.snapshot,

            drives=(
                self.metadata,
                second_drive
            )
        )

        self.drive_api.get_volume_information.side_effect = (

            OSError("Volume failure."),

            self.volume_information
        )

        snapshot = self.provider.enrich_snapshot(
            original
        )

        self.assertEqual(
            snapshot.drive_count,
            2
        )

        self.assertFalse(
            snapshot.drives[0].has_volume_information
        )

        self.assertTrue(
            snapshot.drives[1].has_complete_information
        )


    def test_warning_sorting(self):

        self.drive_api.get_volume_information.side_effect = (
            OSError("Volume failure.")
        )

        self.drive_api.get_storage_information.side_effect = (
            OSError("Storage failure.")
        )

        snapshot = self.provider.enrich_snapshot(
            self.snapshot
        )

        operations = tuple(

            warning.operation

            for warning in snapshot.warnings
        )

        self.assertEqual(
            operations,
            (
                "storage_information",
                "volume_information"
            )
        )


    def test_empty_snapshot(self):

        original = DriveSnapshot(
            enumerated_at=datetime.now()
        )

        snapshot = self.provider.enrich_snapshot(
            original
        )

        self.assertTrue(
            snapshot.is_empty
        )

        self.drive_api.get_volume_information.assert_not_called()

        self.drive_api.get_storage_information.assert_not_called()


    def test_invalid_snapshot(self):

        with self.assertRaises(TypeError):

            self.provider.enrich_snapshot(
                object()
            )


    def test_invalid_metadata(self):

        with self.assertRaises(TypeError):

            self.provider.enrich_drive(
                object()
            )


    def test_invalid_volume_information(self):

        self.drive_api.get_volume_information.return_value = (
            object()
        )

        with self.assertRaises(TypeError):

            self.provider.enrich_drive(
                self.metadata
            )


    def test_invalid_storage_information(self):

        self.drive_api.get_storage_information.return_value = (
            object()
        )

        with self.assertRaises(TypeError):

            self.provider.enrich_drive(
                self.metadata
            )


    def test_failed_refresh_discards_stale_information(self):

        metadata, warnings = self.provider.enrich_drive(
            self.metadata
        )

        self.drive_api.get_storage_information.side_effect = (
            OSError("Refresh failed.")
        )

        refreshed, warnings = self.provider.enrich_drive(
            metadata
        )

        self.assertIsNone(
            refreshed.storage_information
        )

        self.assertIs(
            metadata.storage_information,
            self.storage_information
        )


    def test_unexpected_exception_propagates(self):

        self.drive_api.get_volume_information.side_effect = (
            RuntimeError("Unexpected failure.")
        )

        with self.assertRaises(RuntimeError):

            self.provider.enrich_drive(
                self.metadata
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )