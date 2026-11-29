import unittest

from datetime import datetime

from unittest.mock import Mock

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from models.file_metadata import FileMetadata

from models.directory_metadata import DirectoryMetadata

from models.directory_snapshot import DirectorySnapshot

from models.filesystem_entry_type import FilesystemEntryType

from models.filesystem_warning import FilesystemWarning

from models.gateway_type import GatewayType

from layout.city_layout_properties import CityLayoutProperties

from layout.city_block_packer import CityBlockPacker

from layout.city_layout_engine import CityLayoutEngine

from layout.gateway_layout_properties import GatewayLayoutProperties

from layout.gateway_district_planner import GatewayDistrictPlanner

from layout.environment_layout_engine import EnvironmentLayoutEngine

from spatial.file_size_scaler import FileSizeScaler

from spatial.file_type_palette import FileTypePalette

from spatial.file_visual_resolver import FileVisualResolver

from models.environment_location import EnvironmentLocation


class DirectoryEnvironmentBuilderTests(unittest.TestCase):

    def setUp(self):

        self.timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )

        self.layout_engine = Mock()

        self.builder = DirectoryEnvironmentBuilder(
            layout_engine=self.layout_engine
        )


    def create_file(
        self,
        name="README.txt",
        size_bytes=1024,
        entry_type=FilesystemEntryType.FILE
    ):

        metadata = FileMetadata(
            name=name,
            size_bytes=size_bytes,
            created_at=self.timestamp,
            modified_at=self.timestamp,
            absolute_path=(
                f"C:\\Projects\\Example\\{name}"
            ),
            entry_type=entry_type
        )

        return metadata


    def create_directory(
        self,
        name="Documents",
        entry_type=FilesystemEntryType.DIRECTORY
    ):

        metadata = DirectoryMetadata(
            name=name,
            absolute_path=(
                f"C:\\Projects\\Example\\{name}"
            ),
            created_at=self.timestamp,
            modified_at=self.timestamp,
            entry_type=entry_type
        )

        return metadata


    def create_snapshot(
        self,
        files=(),
        directories=(),
        warnings=(),
        directory_path=r"C:\Projects\Example",
        parent_path=r"C:\Projects"
    ):

        snapshot = DirectorySnapshot(
            directory_path=directory_path,
            parent_path=parent_path,
            enumerated_at=self.timestamp,
            files=files,
            directories=directories,
            warnings=warnings
        )

        return snapshot


    def create_real_layout_engine(self):

        city_properties = CityLayoutProperties()

        visual_resolver = FileVisualResolver(
            size_scaler=FileSizeScaler(),
            type_palette=FileTypePalette()
        )

        block_packer = CityBlockPacker(
            layout_properties=city_properties,
            file_visual_resolver=visual_resolver
        )

        city_engine = CityLayoutEngine(
            layout_properties=city_properties,
            block_packer=block_packer
        )

        district_planner = GatewayDistrictPlanner(
            layout_properties=GatewayLayoutProperties()
        )

        engine = EnvironmentLayoutEngine(
            city_layout_engine=city_engine,
            gateway_district_planner=district_planner
        )

        return engine


    def create_real_builder(self):

        builder = DirectoryEnvironmentBuilder(
            layout_engine=self.create_real_layout_engine()
        )

        return builder


    def test_invalid_snapshot(self):

        with self.assertRaises(TypeError):

            self.builder.build(
                None
            )

        self.layout_engine.create_layout.assert_not_called()


    def test_layout_engine_called(self):

        snapshot = self.create_snapshot()

        self.builder.build(
            snapshot
        )

        self.layout_engine.create_layout.assert_called_once()


    def test_layout_returned(self):

        snapshot = self.create_snapshot()

        layout = self.builder.build(
            snapshot
        )

        self.assertIs(
            layout,
            self.layout_engine.create_layout.return_value
        )


    def test_file_collection_preserved(self):

        snapshot = self.create_snapshot(
            files=(
                self.create_file("first.txt"),
                self.create_file("second.txt")
            )
        )

        self.builder.build(
            snapshot
        )

        arguments = (
            self.layout_engine.create_layout.call_args.kwargs
        )

        self.assertIs(
            arguments["files"],
            snapshot.files
        )


    def test_parent_gateway_created(self):

        snapshot = self.create_snapshot()

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            len(items),
            1
        )

        self.assertEqual(
            items[0].metadata.gateway_type,
            GatewayType.PARENT_DIRECTORY
        )


    def test_parent_gateway_name(self):

        item = self.builder.create_parent_gateway(
            r"C:\Projects"
        )

        self.assertEqual(
            item.metadata.name,
            "Projects"
        )


    def test_parent_gateway_destination(self):

        item = self.builder.create_parent_gateway(
            r"C:\Projects"
        )

        self.assertEqual(
            item.metadata.destination_path,
            r"C:\Projects"
        )


    def test_drive_root_parent_gateway_name(self):

        item = self.builder.create_parent_gateway(
            "C:\\"
        )

        self.assertEqual(
            item.metadata.name,
            "C:\\"
        )

        self.assertEqual(
            item.metadata.destination_path,
            "C:\\"
        )


    def test_unc_root_parent_gateway_name(self):

        parent_path = "\\\\server\\share\\"

        item = self.builder.create_parent_gateway(
            parent_path
        )

        self.assertEqual(
            item.metadata.name,
            parent_path
        )

        self.assertEqual(
            item.metadata.destination_path,
            parent_path
        )


    def test_root_has_drive_hub_return_gateway(self):

        snapshot = self.create_snapshot(

            directory_path="C:\\",

            parent_path=None
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            len(items),
            1
        )

        self.assertIs(

            items[0].metadata.gateway_type,

            GatewayType.DRIVE_HUB
        )

        self.assertFalse(
            snapshot.has_parent
        )


    def test_child_gateway_created(self):

        directory = self.create_directory()

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.gateway_type,
            GatewayType.CHILD_DIRECTORY
        )


    def test_child_gateway_name(self):

        directory = self.create_directory(
            "Documents"
        )

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.name,
            directory.name
        )


    def test_child_gateway_destination(self):

        directory = self.create_directory()

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.destination_path,
            directory.absolute_path
        )


    def test_multiple_child_gateways(self):

        snapshot = self.create_snapshot(
            directories=(
                self.create_directory("Documents"),
                self.create_directory("Images"),
                self.create_directory("Archive")
            )
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        children = [

            item

            for item in items

            if item.metadata.gateway_type
            == GatewayType.CHILD_DIRECTORY
        ]

        self.assertEqual(
            len(children),
            3
        )


    def test_parent_gateway_first(self):

        snapshot = self.create_snapshot(
            directories=(
                self.create_directory("Documents"),
                self.create_directory("Images")
            )
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            items[0].metadata.gateway_type,
            GatewayType.PARENT_DIRECTORY
        )


    def test_gateway_visual_types(self):

        snapshot = self.create_snapshot(
            directories=(
                self.create_directory("Documents"),
                self.create_directory("Images")
            )
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        for item in items:

            self.assertEqual(
                item.metadata.gateway_type,
                item.visual_properties.gateway_type
            )


    def test_junction_gateway(self):

        directory = self.create_directory(
            name="Archive",
            entry_type=FilesystemEntryType.JUNCTION
        )

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.gateway_type,
            GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(
            item.metadata.destination_path,
            directory.absolute_path
        )


    def test_symbolic_link_gateway(self):

        directory = self.create_directory(
            name="LinkedDirectory",
            entry_type=(
                FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK
            )
        )

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.gateway_type,
            GatewayType.CHILD_DIRECTORY
        )


    def test_other_reparse_point_gateway(self):

        directory = self.create_directory(
            name="CloudDirectory",
            entry_type=(
                FilesystemEntryType.OTHER_REPARSE_POINT
            )
        )

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.gateway_type,
            GatewayType.CHILD_DIRECTORY
        )


    def test_unicode_gateway_metadata(self):

        directory = self.create_directory(
            "研究資料"
        )

        item = self.builder.create_child_gateway(
            directory
        )

        self.assertEqual(
            item.metadata.name,
            "研究資料"
        )

        self.assertEqual(
            item.metadata.destination_path,
            directory.absolute_path
        )


    def test_warnings_do_not_generate_gateways(self):

        warning = FilesystemWarning(
            path=r"C:\Projects\Example\missing.txt",
            operation="stat",
            message="File not found."
        )

        snapshot = self.create_snapshot(
            warnings=(warning,)
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            len(items),
            1
        )

        self.assertEqual(
            snapshot.warning_count,
            1
        )


    def test_no_drive_gateways(self):

        snapshot = self.create_snapshot(
            directories=(
                self.create_directory("Documents"),
            )
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        for item in items:

            self.assertNotEqual(
                item.metadata.gateway_type,
                GatewayType.DRIVE
            )


    def test_real_layout_empty_directory(self):

        builder = self.create_real_builder()

        snapshot = self.create_snapshot()

        layout = builder.build(
            snapshot
        )

        self.assertEqual(
            layout.file_count,
            0
        )

        self.assertEqual(
            layout.block_count,
            0
        )

        self.assertEqual(
            layout.gateway_count,
            1
        )


    def test_real_layout_empty_root(self):

        builder = self.create_real_builder()

        snapshot = self.create_snapshot(

            directory_path="C:\\",

            parent_path=None
        )

        layout = builder.build(
            snapshot
        )

        self.assertEqual(

            layout.file_count,

            0
        )

        self.assertEqual(

            layout.gateway_count,

            1
        )

        self.assertIsNotNone(
            layout.gateway_district
        )

        placements = layout.get_gateway_placements()

        self.assertIs(

            placements[0].gateway_type,

            GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            placements[0].metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


    def test_real_layout_files(self):

        builder = self.create_real_builder()

        snapshot = self.create_snapshot(
            files=(
                self.create_file("README.txt"),
                self.create_file("application.py"),
                self.create_file("report.pdf")
            )
        )

        layout = builder.build(
            snapshot
        )

        self.assertEqual(
            layout.file_count,
            3
        )

        self.assertGreater(
            layout.block_count,
            0
        )


    def test_real_layout_directories(self):

        builder = self.create_real_builder()

        snapshot = self.create_snapshot(
            directories=(
                self.create_directory("Documents"),
                self.create_directory("Images"),
                self.create_directory("Archive")
            )
        )

        layout = builder.build(
            snapshot
        )

        self.assertEqual(
            layout.gateway_count,
            4
        )


    def test_real_layout_mixed_entries(self):

        builder = self.create_real_builder()

        snapshot = self.create_snapshot(
            files=(
                self.create_file("README.txt"),
                self.create_file("application.py")
            ),
            directories=(
                self.create_directory("Documents"),
                self.create_directory("Images")
            )
        )

        layout = builder.build(
            snapshot
        )

        self.assertEqual(
            layout.file_count,
            2
        )

        self.assertEqual(
            layout.gateway_count,
            3
        )

        self.assertIsNotNone(
            layout.gateway_district
        )


    def test_real_layout_file_metadata_preserved(self):

        builder = self.create_real_builder()

        metadata = self.create_file(
            "README.txt"
        )

        snapshot = self.create_snapshot(
            files=(metadata,)
        )

        layout = builder.build(
            snapshot
        )

        placements = layout.get_file_placements()

        self.assertEqual(
            len(placements),
            1
        )

        self.assertIs(
            placements[0].metadata,
            metadata
        )


    def test_real_layout_gateway_destinations(self):

        builder = self.create_real_builder()

        directories = (

            self.create_directory("Documents"),

            self.create_directory("Images")
        )

        snapshot = self.create_snapshot(
            directories=directories
        )

        layout = builder.build(
            snapshot
        )

        placements = layout.get_gateway_placements()

        actual_destinations = {

            placement.metadata.destination_path

            for placement in placements
        }

        expected_destinations = {

            snapshot.parent_path,

            directories[0].absolute_path,

            directories[1].absolute_path
        }

        self.assertEqual(
            actual_destinations,
            expected_destinations
        )


    def test_real_layout_symbolic_link_file(self):

        builder = self.create_real_builder()

        metadata = self.create_file(
            name="linked.txt",
            size_bytes=0,
            entry_type=(
                FilesystemEntryType.FILE_SYMBOLIC_LINK
            )
        )

        snapshot = self.create_snapshot(
            files=(metadata,)
        )

        layout = builder.build(
            snapshot
        )

        placements = layout.get_file_placements()

        self.assertEqual(
            layout.file_count,
            1
        )

        self.assertEqual(
            placements[0].metadata.entry_type,
            FilesystemEntryType.FILE_SYMBOLIC_LINK
        )


    def test_all_drive_letter_roots_detected(self):

        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

            with self.subTest(letter=letter):

                path = f"{letter}:\\"

                self.assertTrue(

                    self.builder.is_drive_root(
                        path
                    )
                )


    def test_lowercase_drive_root_detected(self):

        self.assertTrue(

            self.builder.is_drive_root(
                "c:\\"
            )
        )


    def test_forward_slash_drive_root_detected(self):

        self.assertTrue(

            self.builder.is_drive_root(
                "C:/"
            )
        )


    def test_non_drive_roots_rejected(self):

        paths = (

            "C:",

            r"C:\Projects",

            r"C:\Projects\Documents",

            r"\\server\share",

            "\\\\server\\share\\",

            r"\\server\share\Documents",

            "\\",

            ".",

            "Documents",

            "1:\\",

            "\\\\?\\C:\\"
        )

        for path in paths:

            with self.subTest(path=path):

                self.assertFalse(

                    self.builder.is_drive_root(
                        path
                    )
                )


    def test_drive_hub_gateway_name(self):

        item = self.builder.create_drive_hub_gateway()

        self.assertEqual(

            item.metadata.name,

            "Drive Hub"
        )


    def test_drive_hub_gateway_destination(self):

        item = self.builder.create_drive_hub_gateway()

        self.assertIsNone(
            item.metadata.destination_path
        )

        self.assertEqual(

            item.metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


    def test_drive_hub_gateway_visual_type(self):

        item = self.builder.create_drive_hub_gateway()

        self.assertIs(

            item.visual_properties.gateway_type,

            GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            item.visual_properties.colour,

            (0.7, 0.4, 1.0, 1.0)
        )


    def test_unc_root_has_no_return_gateway(self):

        snapshot = self.create_snapshot(

            directory_path="\\\\server\\share\\",

            parent_path=None
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            items,
            ()
        )


    def test_ordinary_directory_has_no_drive_hub_gateway(self):

        snapshot = self.create_snapshot()

        items = self.builder.create_gateway_items(
            snapshot
        )

        for item in items:

            self.assertIsNot(

                item.metadata.gateway_type,

                GatewayType.DRIVE_HUB
            )


    def test_drive_root_return_gateway_precedes_children(self):

        directories = (

            self.create_directory("Documents"),

            self.create_directory("Images")
        )

        snapshot = self.create_snapshot(

            directory_path="C:\\",

            parent_path=None,

            directories=directories
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            len(items),
            3
        )

        self.assertIs(

            items[0].metadata.gateway_type,

            GatewayType.DRIVE_HUB
        )

        for item in items[1:]:

            self.assertIs(

                item.metadata.gateway_type,

                GatewayType.CHILD_DIRECTORY
            )


    def test_drive_root_snapshot_remains_unchanged(self):

        snapshot = self.create_snapshot(

            directory_path="C:\\",

            parent_path=None
        )

        self.builder.build(
            snapshot
        )

        self.assertIsNone(
            snapshot.parent_path
        )

        self.assertFalse(
            snapshot.has_parent
        )

        self.assertTrue(
            snapshot.is_root
        )

        self.assertEqual(
            snapshot.directories,
            ()
        )


    def test_real_layout_unc_root(self):

        builder = self.create_real_builder()

        snapshot = self.create_snapshot(

            directory_path="\\\\server\\share\\",

            parent_path=None
        )

        layout = builder.build(
            snapshot
        )

        self.assertEqual(

            layout.gateway_count,

            0
        )

        self.assertIsNone(
            layout.gateway_district
        )


    def test_real_layout_drive_root_with_children(self):

        builder = self.create_real_builder()

        directories = (

            DirectoryMetadata(

                name="Documents",

                absolute_path=r"C:\Documents",

                created_at=self.timestamp,

                modified_at=self.timestamp
            ),

            DirectoryMetadata(

                name="Archive",

                absolute_path=r"C:\Archive",

                created_at=self.timestamp,

                modified_at=self.timestamp
            )
        )

        snapshot = self.create_snapshot(

            directory_path="C:\\",

            parent_path=None,

            directories=directories
        )

        layout = builder.build(
            snapshot
        )

        placements = layout.get_gateway_placements()

        self.assertEqual(

            layout.gateway_count,

            3
        )

        self.assertIs(

            placements[0].gateway_type,

            GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            placements[0].position[0],

            0.0
        )

        names = tuple(

            placement.metadata.name

            for placement in placements
        )

        self.assertEqual(

            names,

            (
                "Drive Hub",
                "Archive",
                "Documents"
            )
        )


    def test_real_layout_drive_root_with_files(self):

        builder = self.create_real_builder()

        metadata = FileMetadata(

            name="README.txt",

            size_bytes=1024,

            created_at=self.timestamp,

            modified_at=self.timestamp,

            absolute_path=r"C:\README.txt"
        )

        snapshot = self.create_snapshot(

            directory_path="C:\\",

            parent_path=None,

            files=(metadata,)
        )

        layout = builder.build(
            snapshot
        )

        self.assertEqual(

            layout.file_count,

            1
        )

        self.assertEqual(

            layout.gateway_count,

            1
        )

        placements = layout.get_file_placements()

        self.assertIs(

            placements[0].metadata,

            metadata
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )