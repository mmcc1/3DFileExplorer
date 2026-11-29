import unittest

from pathlib import PureWindowsPath

from filesystem.synthetic_filesystem import SyntheticFilesystem

from models.gateway_type import GatewayType


class SyntheticFilesystemTests(unittest.TestCase):

    def setUp(self):

        self.filesystem = SyntheticFilesystem()


    def test_empty_files(self):

        files = self.filesystem.create_files(
            0
        )

        self.assertEqual(
            files,
            ()
        )


    def test_file_count(self):

        files = self.filesystem.create_files(
            150
        )

        self.assertEqual(
            len(files),
            150
        )


    def test_file_names_unique(self):

        files = self.filesystem.create_files(
            150
        )

        names = {

            metadata.name

            for metadata in files
        }

        self.assertEqual(
            len(names),
            150
        )


    def test_file_sizes_non_negative(self):

        files = self.filesystem.create_files(
            150
        )

        for metadata in files:

            self.assertGreaterEqual(
                metadata.size_bytes,
                0
            )


    def test_file_timestamps(self):

        files = self.filesystem.create_files(
            10
        )

        for metadata in files:

            self.assertEqual(
                metadata.created_at,
                metadata.modified_at
            )


    def test_deterministic_file_generation(self):

        first = self.filesystem.create_files(
            150
        )

        second = self.filesystem.create_files(
            150
        )

        first_properties = [

            (metadata.name, metadata.size_bytes)

            for metadata in first
        ]

        second_properties = [

            (metadata.name, metadata.size_bytes)

            for metadata in second
        ]

        self.assertEqual(
            first_properties,
            second_properties
        )


    def test_different_seeds(self):

        first = SyntheticFilesystem(
            seed=42
        )

        second = SyntheticFilesystem(
            seed=43
        )

        first_files = first.create_files(
            20
        )

        second_files = second.create_files(
            20
        )

        first_sizes = [

            metadata.size_bytes

            for metadata in first_files
        ]

        second_sizes = [

            metadata.size_bytes

            for metadata in second_files
        ]

        self.assertNotEqual(
            first_sizes,
            second_sizes
        )


    def test_invalid_file_count(self):

        for count in (-1, 1.5, True, "10"):

            with self.subTest(count=count):

                with self.assertRaises(ValueError):

                    self.filesystem.create_files(
                        count
                    )


    def test_gateway_count(self):

        gateways = self.filesystem.create_gateways(
            18
        )

        self.assertEqual(
            len(gateways),
            20
        )


    def test_gateway_types(self):

        gateways = self.filesystem.create_gateways(
            18
        )

        types = [

            item.metadata.gateway_type

            for item in gateways
        ]

        self.assertEqual(
            types.count(GatewayType.CHILD_DIRECTORY),
            18
        )

        self.assertEqual(
            types.count(GatewayType.PARENT_DIRECTORY),
            1
        )

        self.assertEqual(
            types.count(GatewayType.DRIVE),
            1
        )


    def test_parent_destination(self):

        gateways = self.filesystem.create_gateways(
            0,
            include_drive=False
        )

        parent = gateways[0]

        self.assertEqual(
            parent.metadata.destination_path,
            r"C:\Projects"
        )

        self.assertEqual(
            parent.metadata.name,
            "Projects"
        )


    def test_child_destinations(self):

        gateways = self.filesystem.create_gateways(
            18,
            include_parent=False,
            include_drive=False
        )

        for item in gateways:

            destination = PureWindowsPath(
                item.metadata.destination_path
            )

            self.assertEqual(
                destination.parent,
                self.filesystem.directory_path
            )

            self.assertEqual(
                destination.name,
                item.metadata.name
            )


    def test_drive_destination(self):

        gateways = self.filesystem.create_gateways(
            0,
            include_parent=False
        )

        drive = gateways[0]

        self.assertEqual(
            drive.metadata.destination_path,
            "D:\\"
        )

        self.assertEqual(
            drive.metadata.gateway_type,
            GatewayType.DRIVE
        )


    def test_gateway_visual_types(self):

        gateways = self.filesystem.create_gateways(
            18
        )

        for item in gateways:

            self.assertEqual(
                item.metadata.gateway_type,
                item.visual_properties.gateway_type
            )


    def test_empty_gateway_collection(self):

        gateways = self.filesystem.create_gateways(
            0,
            include_parent=False,
            include_drive=False
        )

        self.assertEqual(
            gateways,
            ()
        )


    def test_invalid_directory_count(self):

        for count in (-1, 1.5, True, "10"):

            with self.subTest(count=count):

                with self.assertRaises(ValueError):

                    self.filesystem.create_gateways(
                        count
                    )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )