import unittest

from dataclasses import FrozenInstanceError

from models.drive_type import DriveType

from models.drive_metadata import DriveMetadata

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)


class DriveMetadataTests(unittest.TestCase):

    def test_drive_letter(self):

        metadata = DriveMetadata(
            letter="C",
            drive_type=DriveType.FIXED
        )

        self.assertEqual(
            metadata.letter,
            "C"
        )


    def test_lowercase_letter_normalised(self):

        metadata = DriveMetadata(
            letter="c",
            drive_type=DriveType.FIXED
        )

        self.assertEqual(
            metadata.letter,
            "C"
        )


    def test_all_drive_letters(self):

        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

            with self.subTest(letter=letter):

                metadata = DriveMetadata(
                    letter=letter,
                    drive_type=DriveType.UNKNOWN
                )

                self.assertEqual(
                    metadata.letter,
                    letter
                )


    def test_drive_name(self):

        metadata = DriveMetadata(
            letter="D",
            drive_type=DriveType.FIXED
        )

        self.assertEqual(
            metadata.name,
            "D:"
        )


    def test_absolute_path(self):

        metadata = DriveMetadata(
            letter="E",
            drive_type=DriveType.REMOVABLE
        )

        self.assertEqual(
            metadata.absolute_path,
            "E:\\"
        )


    def test_invalid_drive_letters(self):

        invalid_letters = (
            "",
            " ",
            "AB",
            "C:",
            "C:\\",
            "1",
            "/",
            "\\",
            "é",
            "ß",
            None,
            3
        )

        for letter in invalid_letters:

            with self.subTest(letter=letter):

                with self.assertRaises(ValueError):

                    DriveMetadata(
                        letter=letter,
                        drive_type=DriveType.FIXED
                    )


    def test_invalid_drive_type(self):

        with self.assertRaises(ValueError):

            DriveMetadata(
                letter="C",
                drive_type="fixed"
            )


    def test_all_drive_types(self):

        for drive_type in DriveType:

            with self.subTest(drive_type=drive_type):

                metadata = DriveMetadata(
                    letter="C",
                    drive_type=drive_type
                )

                self.assertIs(
                    metadata.drive_type,
                    drive_type
                )


    def test_type_labels(self):

        expected_labels = {
            DriveType.UNKNOWN: "UNKNOWN",
            DriveType.NO_ROOT_DIRECTORY: "NO ROOT DIRECTORY",
            DriveType.REMOVABLE: "REMOVABLE",
            DriveType.FIXED: "FIXED",
            DriveType.NETWORK: "NETWORK",
            DriveType.OPTICAL: "OPTICAL",
            DriveType.RAM_DISK: "RAM DISK"
        }

        for drive_type, label in expected_labels.items():

            with self.subTest(drive_type=drive_type):

                metadata = DriveMetadata(
                    letter="C",
                    drive_type=drive_type
                )

                self.assertEqual(
                    metadata.type_label,
                    label
                )


    def test_metadata_is_immutable(self):

        metadata = DriveMetadata(
            letter="C",
            drive_type=DriveType.FIXED
        )

        with self.assertRaises(FrozenInstanceError):

            metadata.letter = "D"

    def create_volume_information(
        self,
        volume_label="System"
    ):

        return DriveVolumeInformation(

            volume_label=volume_label,

            filesystem_name="NTFS",

            serial_number=1234,

            maximum_component_length=255,

            filesystem_flags=3
        )


    def create_storage_information(self):

        return DriveStorageInformation(

            total_bytes=1000,

            total_free_bytes=400,

            available_free_bytes=300
        )


    def test_default_information(self):

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED
        )

        self.assertIsNone(
            metadata.volume_information
        )

        self.assertIsNone(
            metadata.storage_information
        )

        self.assertFalse(
            metadata.has_volume_information
        )

        self.assertFalse(
            metadata.has_storage_information
        )

        self.assertFalse(
            metadata.has_complete_information
        )


    def test_volume_information(self):

        information = self.create_volume_information()

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED,

            volume_information=information
        )

        self.assertIs(
            metadata.volume_information,
            information
        )

        self.assertTrue(
            metadata.has_volume_information
        )

        self.assertFalse(
            metadata.has_complete_information
        )


    def test_storage_information(self):

        information = self.create_storage_information()

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED,

            storage_information=information
        )

        self.assertIs(
            metadata.storage_information,
            information
        )

        self.assertTrue(
            metadata.has_storage_information
        )

        self.assertFalse(
            metadata.has_complete_information
        )


    def test_complete_information(self):

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED,

            volume_information=(
                self.create_volume_information()
            ),

            storage_information=(
                self.create_storage_information()
            )
        )

        self.assertTrue(
            metadata.has_complete_information
        )


    def test_display_name_with_volume_label(self):

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED,

            volume_information=(
                self.create_volume_information()
            )
        )

        self.assertEqual(
            metadata.display_name,
            "System (C:)"
        )

        self.assertEqual(
            metadata.name,
            "C:"
        )


    def test_display_name_without_volume_information(self):

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED
        )

        self.assertEqual(
            metadata.display_name,
            "C:"
        )


    def test_display_name_without_volume_label(self):

        metadata = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED,

            volume_information=(
                self.create_volume_information(
                    volume_label=""
                )
            )
        )

        self.assertEqual(
            metadata.display_name,
            "C:"
        )


    def test_invalid_volume_information(self):

        with self.assertRaises(TypeError):

            DriveMetadata(

                letter="C",

                drive_type=DriveType.FIXED,

                volume_information=object()
            )


    def test_invalid_storage_information(self):

        with self.assertRaises(TypeError):

            DriveMetadata(

                letter="C",

                drive_type=DriveType.FIXED,

                storage_information=object()
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )