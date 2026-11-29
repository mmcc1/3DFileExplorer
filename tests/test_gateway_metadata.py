import unittest

from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType
from dataclasses import FrozenInstanceError

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType


class GatewayMetadataTests(unittest.TestCase):

    def test_child_directory_metadata(self):

        metadata = GatewayMetadata(
            name="Documents",
            destination_path=r"C:\Projects\Documents",
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(
            metadata.name,
            "Documents"
        )

        self.assertEqual(
            metadata.destination_path,
            r"C:\Projects\Documents"
        )

        self.assertEqual(
            metadata.type_label,
            "CHILD DIRECTORY"
        )

    def test_child_directory_destination_location(self):

        path = r"C:\Projects\Documents"

        metadata = GatewayMetadata(

            name="Documents",

            destination_path=path,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        location = metadata.destination_location

        self.assertEqual(

            location,

            EnvironmentLocation.directory(path)
        )

        self.assertTrue(
            location.is_directory
        )

        self.assertEqual(

            location.directory_path,

            path
        )


    def test_parent_directory_destination_location(self):

        path = r"C:\Projects"

        metadata = GatewayMetadata(

            name="Projects",

            destination_path=path,

            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        location = metadata.destination_location

        self.assertEqual(

            location,

            EnvironmentLocation.directory(path)
        )

        self.assertTrue(
            location.is_directory
        )


    def test_drive_destination_location(self):

        metadata = GatewayMetadata(

            name="C:",

            destination_path="C:\\",

            gateway_type=GatewayType.DRIVE
        )

        location = metadata.destination_location

        self.assertEqual(

            location,

            EnvironmentLocation.directory("C:\\")
        )

        self.assertTrue(
            location.is_directory
        )


    def test_drive_hub_metadata(self):

        metadata = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            metadata.name,

            "Drive Hub"
        )

        self.assertIsNone(
            metadata.destination_path
        )

        self.assertIs(

            metadata.gateway_type,

            GatewayType.DRIVE_HUB
        )


    def test_drive_hub_type_label(self):

        metadata = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            metadata.type_label,

            "DRIVE HUB"
        )


    def test_drive_hub_destination_location(self):

        metadata = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        location = metadata.destination_location

        self.assertEqual(

            location,

            EnvironmentLocation.drive_hub()
        )

        self.assertTrue(
            location.is_drive_hub
        )

        self.assertFalse(
            location.is_directory
        )

        self.assertIs(

            location.environment_type,

            EnvironmentType.DRIVE_HUB
        )

        self.assertIsNone(
            location.directory_path
        )


    def test_drive_hub_destination_path_rejected(self):

        paths = (

            "C:\\",

            r"C:\Projects",

            "Drive Hub",

            "",

            "   ",

            123,

            object()
        )

        for path in paths:

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    GatewayMetadata(

                        name="Drive Hub",

                        destination_path=path,

                        gateway_type=GatewayType.DRIVE_HUB
                    )


    def test_physical_gateway_requires_destination_path(self):

        gateway_types = (

            GatewayType.CHILD_DIRECTORY,

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE
        )

        for gateway_type in gateway_types:

            with self.subTest(
                gateway_type=gateway_type
            ):

                with self.assertRaises(ValueError):

                    GatewayMetadata(

                        name="Gateway",

                        destination_path=None,

                        gateway_type=gateway_type
                    )


    def test_physical_gateway_rejects_non_string_path(self):

        gateway_types = (

            GatewayType.CHILD_DIRECTORY,

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE
        )

        paths = (

            123,

            object(),

            []
        )

        for gateway_type in gateway_types:

            for path in paths:

                with self.subTest(

                    gateway_type=gateway_type,

                    path=path
                ):

                    with self.assertRaises(ValueError):

                        GatewayMetadata(

                            name="Gateway",

                            destination_path=path,

                            gateway_type=gateway_type
                        )


    def test_drive_hub_requires_name(self):

        names = (

            None,

            "",

            "   ",

            123
        )

        for name in names:

            with self.subTest(name=name):

                with self.assertRaises(ValueError):

                    GatewayMetadata(

                        name=name,

                        destination_path=None,

                        gateway_type=GatewayType.DRIVE_HUB
                    )


    def test_destination_location_preserves_path(self):

        path = r"C:\Projects\Documents"

        metadata = GatewayMetadata(

            name="Documents",

            destination_path=path,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        location = metadata.destination_location

        self.assertEqual(

            metadata.destination_path,

            path
        )

        self.assertEqual(

            location.directory_path,

            path
        )


    def test_equivalent_destination_locations(self):

        first = GatewayMetadata(

            name="Documents",

            destination_path=r"C:\Projects\Documents",

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        second = GatewayMetadata(

            name="Documents",

            destination_path=r"c:\PROJECTS\DOCUMENTS",

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(

            first.destination_location,

            second.destination_location
        )

        self.assertNotEqual(

            first.destination_path,

            second.destination_path
        )


    def test_unc_destination_location(self):

        path = r"\\Server\Share\Documents"

        metadata = GatewayMetadata(

            name="Documents",

            destination_path=path,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        location = metadata.destination_location

        self.assertEqual(

            location,

            EnvironmentLocation.directory(path)
        )

        self.assertTrue(
            location.is_directory
        )


    def test_relative_path_metadata_compatibility(self):

        metadata = GatewayMetadata(

            name="Documents",

            destination_path="Documents",

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(

            metadata.destination_path,

            "Documents"
        )

        with self.assertRaises(ValueError):

            _ = metadata.destination_location


    def test_destination_location_is_consistent(self):

        metadata = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        first = metadata.destination_location

        second = metadata.destination_location

        self.assertEqual(

            first,

            second
        )


    def test_drive_hub_metadata_equality(self):

        first = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        second = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            first,

            second
        )

        self.assertEqual(

            hash(first),

            hash(second)
        )


    def test_drive_hub_metadata_is_immutable(self):

        metadata = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        with self.assertRaises(FrozenInstanceError):

            metadata.destination_path = "C:\\"


    def test_destination_location_is_read_only(self):

        metadata = GatewayMetadata(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        with self.assertRaises(FrozenInstanceError):

            metadata.destination_location = (
                EnvironmentLocation.directory("C:\\")
            )


    def test_parent_directory_label(self):

        metadata = GatewayMetadata(
            name="Projects",
            destination_path=r"C:\Projects",
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.assertEqual(
            metadata.type_label,
            "PARENT DIRECTORY"
        )


    def test_drive_label(self):

        metadata = GatewayMetadata(
            name="C:\\",
            destination_path="C:\\",
            gateway_type=GatewayType.DRIVE
        )

        self.assertEqual(
            metadata.type_label,
            "DRIVE"
        )


    def test_empty_name(self):

        with self.assertRaises(ValueError):

            GatewayMetadata(
                name="",
                destination_path=r"C:\Projects",
                gateway_type=GatewayType.CHILD_DIRECTORY
            )


    def test_whitespace_name(self):

        with self.assertRaises(ValueError):

            GatewayMetadata(
                name="   ",
                destination_path=r"C:\Projects",
                gateway_type=GatewayType.CHILD_DIRECTORY
            )


    def test_empty_destination(self):

        with self.assertRaises(ValueError):

            GatewayMetadata(
                name="Documents",
                destination_path="",
                gateway_type=GatewayType.CHILD_DIRECTORY
            )


    def test_whitespace_destination(self):

        with self.assertRaises(ValueError):

            GatewayMetadata(
                name="Documents",
                destination_path="   ",
                gateway_type=GatewayType.CHILD_DIRECTORY
            )


    def test_invalid_gateway_type(self):

        with self.assertRaises(ValueError):

            GatewayMetadata(
                name="Documents",
                destination_path=r"C:\Projects\Documents",
                gateway_type="invalid"
            )


    def test_long_directory_name_preserved(self):

        name = (
            "A particularly long directory name "
            "containing archived project documentation"
        )

        metadata = GatewayMetadata(
            name=name,
            destination_path="C:\\Projects\\" + name,
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(
            metadata.name,
            name
        )


    def test_unicode_directory_name_preserved(self):

        name = "Documents – 日本語"

        metadata = GatewayMetadata(
            name=name,
            destination_path="C:\\Projects\\" + name,
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(
            metadata.name,
            name
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )