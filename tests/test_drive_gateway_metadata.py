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

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.environment_location import EnvironmentLocation


class DriveGatewayMetadataTests(unittest.TestCase):

    def create_volume_information(self):

        return DriveVolumeInformation(

            volume_label="Windows",

            filesystem_name="NTFS",

            serial_number=0x5290E747,

            maximum_component_length=255,

            filesystem_flags=0x03E72EFF
        )


    def create_storage_information(self):

        return DriveStorageInformation(

            total_bytes=1021821579264,

            total_free_bytes=489415585792,

            available_free_bytes=489415585792
        )


    def create_drive(
        self,
        **overrides
    ):

        arguments = {

            "letter": "C",

            "drive_type": DriveType.FIXED,

            "volume_information": (
                self.create_volume_information()
            ),

            "storage_information": (
                self.create_storage_information()
            )
        }

        arguments.update(
            overrides
        )

        return DriveMetadata(
            **arguments
        )


    def create_metadata(
        self,
        **overrides
    ):

        drive = self.create_drive()

        arguments = {

            "name": drive.display_name,

            "destination_path": drive.absolute_path,

            "gateway_type": GatewayType.DRIVE,

            "drive_metadata": drive
        }

        arguments.update(
            overrides
        )

        return DriveGatewayMetadata(
            **arguments
        )


    def test_metadata_type(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertIsInstance(

            metadata,

            DriveGatewayMetadata
        )


    def test_inherits_gateway_metadata(self):

        metadata = self.create_metadata()

        self.assertIsInstance(

            metadata,

            GatewayMetadata
        )


    def test_factory_gateway_name(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            metadata.name,

            "Windows (C:)"
        )


    def test_factory_destination_path(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            metadata.destination_path,

            "C:\\"
        )


    def test_factory_gateway_type(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertIs(

            metadata.gateway_type,

            GatewayType.DRIVE
        )


    def test_inherited_type_label(self):

        metadata = self.create_metadata()

        self.assertEqual(

            metadata.type_label,

            "DRIVE"
        )


    def test_original_drive_metadata_preserved(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertIs(

            metadata.drive_metadata,

            drive
        )


    def test_original_volume_information_preserved(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertIs(

            metadata.drive_metadata.volume_information,

            drive.volume_information
        )


    def test_original_storage_information_preserved(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertIs(

            metadata.drive_metadata.storage_information,

            drive.storage_information
        )


    def test_drive_without_volume_information(self):

        drive = self.create_drive(
            volume_information=None
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            metadata.name,

            "C:"
        )

        self.assertIsNone(

            metadata.drive_metadata.volume_information
        )


    def test_drive_without_storage_information(self):

        drive = self.create_drive(
            storage_information=None
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            metadata.name,

            "Windows (C:)"
        )

        self.assertIsNone(

            metadata.drive_metadata.storage_information
        )


    def test_drive_without_additional_information(self):

        drive = self.create_drive(

            volume_information=None,

            storage_information=None
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            metadata.name,

            "C:"
        )

        self.assertFalse(

            metadata.drive_metadata.has_complete_information
        )


    def test_drive_with_empty_volume_label(self):

        volume_information = DriveVolumeInformation(

            volume_label="",

            filesystem_name="NTFS",

            serial_number=0,

            maximum_component_length=255,

            filesystem_flags=0
        )

        drive = self.create_drive(
            volume_information=volume_information
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            metadata.name,

            "C:"
        )


    def test_all_drive_types_supported(self):

        for drive_type in DriveType:

            with self.subTest(
                drive_type=drive_type
            ):

                drive = self.create_drive(

                    drive_type=drive_type,

                    volume_information=None,

                    storage_information=None
                )

                metadata = (
                    DriveGatewayMetadata.from_drive(
                        drive
                    )
                )

                self.assertIs(

                    metadata.drive_metadata.drive_type,

                    drive_type
                )

                self.assertIs(

                    metadata.gateway_type,

                    GatewayType.DRIVE
                )


    def test_all_drive_letters_supported(self):

        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

            with self.subTest(letter=letter):

                drive = self.create_drive(

                    letter=letter,

                    volume_information=None,

                    storage_information=None
                )

                metadata = (
                    DriveGatewayMetadata.from_drive(
                        drive
                    )
                )

                self.assertEqual(

                    metadata.name,

                    f"{letter}:"
                )

                self.assertEqual(

                    metadata.destination_path,

                    f"{letter}:\\"
                )


    def test_invalid_factory_argument(self):

        with self.assertRaises(TypeError):

            DriveGatewayMetadata.from_drive(
                object()
            )


    def test_invalid_drive_metadata(self):

        with self.assertRaises(TypeError):

            self.create_metadata(
                drive_metadata=object()
            )


    def test_non_drive_gateway_type_rejected(self):

        for gateway_type in (

            GatewayType.CHILD_DIRECTORY,

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE_HUB
        ):

            with self.subTest(
                gateway_type=gateway_type
            ):

                with self.assertRaises(ValueError):

                    self.create_metadata(
                        gateway_type=gateway_type
                    )


    def test_mismatched_destination_rejected(self):

        with self.assertRaises(ValueError):

            self.create_metadata(
                destination_path="D:\\"
            )


    def test_mismatched_name_rejected(self):

        with self.assertRaises(ValueError):

            self.create_metadata(
                name="Incorrect volume"
            )


    def test_empty_gateway_name_rejected(self):

        with self.assertRaises(ValueError):

            self.create_metadata(
                name=""
            )


    def test_empty_destination_rejected(self):

        with self.assertRaises(ValueError):

            self.create_metadata(
                destination_path=""
            )


    def test_metadata_equality(self):

        drive = self.create_drive()

        first = DriveGatewayMetadata.from_drive(
            drive
        )

        second = DriveGatewayMetadata.from_drive(
            drive
        )

        self.assertEqual(

            first,

            second
        )


    def test_metadata_is_immutable(self):

        metadata = self.create_metadata()

        with self.assertRaises(FrozenInstanceError):

            metadata.name = "New name"


    def test_drive_metadata_reference_is_immutable(self):

        metadata = self.create_metadata()

        replacement = self.create_drive(
            letter="D"
        )

        with self.assertRaises(FrozenInstanceError):

            metadata.drive_metadata = replacement


    def test_destination_location(self):

        metadata = self.create_metadata()

        location = metadata.destination_location

        self.assertEqual(

            location,

            EnvironmentLocation.directory("C:\\")
        )

        self.assertTrue(
            location.is_directory
        )

        self.assertFalse(
            location.is_drive_hub
        )


    def test_factory_destination_location(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        expected = EnvironmentLocation.directory(
            drive.absolute_path
        )

        self.assertEqual(

            metadata.destination_location,

            expected
        )


    def test_destination_location_for_all_drive_letters(self):

        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

            with self.subTest(letter=letter):

                drive = self.create_drive(

                    letter=letter,

                    volume_information=None,

                    storage_information=None
                )

                metadata = DriveGatewayMetadata.from_drive(
                    drive
                )

                location = metadata.destination_location

                self.assertEqual(

                    location,

                    EnvironmentLocation.directory(
                        drive.absolute_path
                    )
                )

                self.assertEqual(

                    location.directory_path,

                    f"{letter}:\\"
                )


    def test_drive_hub_destination_rejected(self):

        with self.assertRaisesRegex(

            ValueError,

            "requires the drive gateway type"
        ):

            self.create_metadata(

                gateway_type=GatewayType.DRIVE_HUB,

                destination_path=None
            )


    def test_missing_drive_destination_rejected(self):

        with self.assertRaises(ValueError):

            self.create_metadata(
                destination_path=None
            )


    def test_destination_location_preserves_drive_metadata(self):

        drive = self.create_drive()

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        location = metadata.destination_location

        self.assertIs(

            metadata.drive_metadata,

            drive
        )

        self.assertEqual(

            location.directory_path,

            drive.absolute_path
        )

        self.assertEqual(

            metadata.destination_path,

            drive.absolute_path
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )