import string

import unittest

from datetime import datetime

from unittest.mock import Mock

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from layout.drive_hub_layout import DriveHubLayout

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)

from layout.gateway_layout_item import GatewayLayoutItem

from models.drive_type import DriveType

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)

from models.filesystem_warning import FilesystemWarning

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DriveHubEnvironmentBuilderTests(unittest.TestCase):

    def setUp(self):

        self.layout_engine = Mock(
            spec=DriveHubLayoutEngine
        )

        self.builder = DriveHubEnvironmentBuilder(
            layout_engine=self.layout_engine
        )


    def create_drive(
        self,
        letter="C",
        drive_type=DriveType.FIXED,
        volume_information=None,
        storage_information=None
    ):

        return DriveMetadata(

            letter=letter,

            drive_type=drive_type,

            volume_information=volume_information,

            storage_information=storage_information
        )


    def create_snapshot(
        self,
        drives=(),
        warnings=()
    ):

        return DriveSnapshot(

            enumerated_at=datetime.now(),

            drives=drives,

            warnings=warnings
        )


    def create_volume_information(
        self,
        label="Windows"
    ):

        return DriveVolumeInformation(

            volume_label=label,

            filesystem_name="NTFS",

            serial_number=12345,

            maximum_component_length=255,

            filesystem_flags=0
        )


    def create_storage_information(self):

        return DriveStorageInformation(

            total_bytes=1000000,

            total_free_bytes=400000,

            available_free_bytes=400000
        )


    def test_injected_layout_engine(self):

        self.assertIs(

            self.builder.layout_engine,

            self.layout_engine
        )


    def test_build_returns_layout_engine_result(self):

        snapshot = self.create_snapshot()

        layout = self.builder.build(
            snapshot
        )

        self.assertIs(

            layout,

            self.layout_engine.create_layout.return_value
        )


    def test_invalid_snapshot_rejected(self):

        with self.assertRaises(TypeError):

            self.builder.build(
                object()
            )

        self.layout_engine.create_layout.assert_not_called()


    def test_empty_snapshot(self):

        snapshot = self.create_snapshot()

        self.builder.build(
            snapshot
        )

        self.layout_engine.create_layout.assert_called_once_with(
            gateway_items=()
        )


    def test_single_drive_snapshot(self):

        drive = self.create_drive()

        snapshot = self.create_snapshot(
            drives=(drive,)
        )

        self.builder.build(
            snapshot
        )

        arguments = (
            self.layout_engine.create_layout.call_args.kwargs
        )

        items = arguments["gateway_items"]

        self.assertEqual(
            len(items),
            1
        )

        self.assertIs(

            items[0].metadata.drive_metadata,

            drive
        )


    def test_multiple_drive_snapshot(self):

        drives = (

            self.create_drive(letter="C"),

            self.create_drive(letter="D"),

            self.create_drive(letter="E")
        )

        snapshot = self.create_snapshot(
            drives=drives
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(

            len(items),

            3
        )


    def test_gateway_items_returned_as_tuple(self):

        snapshot = self.create_snapshot(
            drives=(self.create_drive(),)
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertIsInstance(

            items,

            tuple
        )


    def test_gateway_layout_item_type(self):

        drive = self.create_drive()

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertIsInstance(

            item,

            GatewayLayoutItem
        )


    def test_specialised_gateway_metadata_type(self):

        drive = self.create_drive()

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertIsInstance(

            item.metadata,

            DriveGatewayMetadata
        )


    def test_gateway_visual_properties_type(self):

        drive = self.create_drive()

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertIsInstance(

            item.visual_properties,

            GatewayVisualProperties
        )


    def test_gateway_types_match(self):

        drive = self.create_drive()

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertIs(

            item.metadata.gateway_type,

            GatewayType.DRIVE
        )

        self.assertIs(

            item.visual_properties.gateway_type,

            GatewayType.DRIVE
        )


    def test_gateway_name(self):

        drive = self.create_drive(
            letter="D"
        )

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertEqual(

            item.metadata.name,

            "D:"
        )


    def test_gateway_volume_display_name(self):

        drive = self.create_drive(

            letter="D",

            volume_information=(
                self.create_volume_information(
                    label="Data"
                )
            )
        )

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertEqual(

            item.metadata.name,

            "Data (D:)"
        )


    def test_gateway_destination(self):

        drive = self.create_drive(
            letter="E"
        )

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertEqual(

            item.metadata.destination_path,

            "E:\\"
        )


    def test_drive_metadata_reference_preserved(self):

        drive = self.create_drive(

            volume_information=(
                self.create_volume_information()
            ),

            storage_information=(
                self.create_storage_information()
            )
        )

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertIs(

            item.metadata.drive_metadata,

            drive
        )


    def test_default_gateway_dimensions(self):

        drive = self.create_drive()

        item = self.builder.create_drive_gateway(
            drive
        )

        properties = item.visual_properties

        self.assertEqual(
            properties.width,
            6.0
        )

        self.assertEqual(
            properties.height,
            6.5
        )

        self.assertEqual(
            properties.depth,
            0.8
        )


    def test_drive_gateway_colour(self):

        drive = self.create_drive()

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertEqual(

            item.visual_properties.colour,

            (0.7, 0.4, 1.0, 1.0)
        )


    def test_invalid_drive_rejected(self):

        with self.assertRaises(TypeError):

            self.builder.create_drive_gateway(
                object()
            )


    def test_all_drive_types_retained(self):

        drives = tuple(

            self.create_drive(

                letter=letter,

                drive_type=drive_type
            )

            for letter, drive_type in zip(

                string.ascii_uppercase,

                DriveType
            )
        )

        snapshot = self.create_snapshot(
            drives=drives
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(

            len(items),

            len(drives)
        )

        for item, drive in zip(
            items,
            drives
        ):

            self.assertIs(

                item.metadata.drive_metadata,

                drive
            )


    def test_missing_additional_information(self):

        drive = self.create_drive(

            volume_information=None,

            storage_information=None
        )

        item = self.builder.create_drive_gateway(
            drive
        )

        self.assertEqual(

            item.metadata.name,

            "C:"
        )

        self.assertIsNone(

            item.metadata.drive_metadata.volume_information
        )

        self.assertIsNone(

            item.metadata.drive_metadata.storage_information
        )


    def test_snapshot_order_preserved_by_builder(self):

        drives = (

            self.create_drive(letter="Z"),

            self.create_drive(letter="C"),

            self.create_drive(letter="D")
        )

        snapshot = self.create_snapshot(
            drives=drives
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        destinations = tuple(

            item.metadata.destination_path

            for item in items
        )

        self.assertEqual(

            destinations,

            ("Z:\\", "C:\\", "D:\\")
        )


    def test_filesystem_warning_does_not_remove_drive(self):

        drive = self.create_drive(
            drive_type=DriveType.OPTICAL
        )

        warning = FilesystemWarning(

            path=drive.absolute_path,

            operation="volume_information",

            message="The device is not ready."
        )

        snapshot = self.create_snapshot(

            drives=(drive,),

            warnings=(warning,)
        )

        items = self.builder.create_gateway_items(
            snapshot
        )

        self.assertEqual(
            len(items),
            1
        )

        self.assertIs(

            items[0].metadata.drive_metadata,

            drive
        )


    def test_snapshot_warnings_preserved(self):

        warning = FilesystemWarning(

            path="C:\\",

            operation="storage_information",

            message="Access denied."
        )

        snapshot = self.create_snapshot(

            drives=(self.create_drive(),),

            warnings=(warning,)
        )

        self.builder.build(
            snapshot
        )

        self.assertEqual(
            snapshot.warning_count,
            1
        )

        self.assertIs(

            snapshot.warnings[0],

            warning
        )


    def test_layout_engine_called_once(self):

        snapshot = self.create_snapshot(

            drives=(

                self.create_drive(letter="C"),

                self.create_drive(letter="D")
            )
        )

        self.builder.build(
            snapshot
        )

        self.layout_engine.create_layout.assert_called_once()


    def test_layout_engine_exception_propagates(self):

        self.layout_engine.create_layout.side_effect = (
            RuntimeError("Layout construction failed.")
        )

        snapshot = self.create_snapshot(
            drives=(self.create_drive(),)
        )

        with self.assertRaisesRegex(

            RuntimeError,

            "Layout construction failed."
        ):

            self.builder.build(
                snapshot
            )


class DriveHubEnvironmentBuilderIntegrationTests(
    unittest.TestCase
):

    def setUp(self):

        self.layout_engine = DriveHubLayoutEngine()

        self.builder = DriveHubEnvironmentBuilder(
            layout_engine=self.layout_engine
        )


    def create_drive(
        self,
        letter="C",
        label=None
    ):

        volume_information = None

        if label is not None:

            volume_information = DriveVolumeInformation(

                volume_label=label,

                filesystem_name="NTFS",

                serial_number=12345,

                maximum_component_length=255,

                filesystem_flags=0
            )

        return DriveMetadata(

            letter=letter,

            drive_type=DriveType.FIXED,

            volume_information=volume_information
        )


    def create_snapshot(
        self,
        drives=()
    ):

        return DriveSnapshot(

            enumerated_at=datetime.now(),

            drives=drives
        )


    def test_real_layout_type(self):

        snapshot = self.create_snapshot(
            drives=(self.create_drive(),)
        )

        layout = self.builder.build(
            snapshot
        )

        self.assertIsInstance(

            layout,

            DriveHubLayout
        )


    def test_real_empty_layout(self):

        snapshot = self.create_snapshot()

        layout = self.builder.build(
            snapshot
        )

        self.assertTrue(
            layout.is_empty
        )

        self.assertEqual(
            layout.gateway_count,
            0
        )

        self.assertEqual(
            layout.ring_radius,
            0.0
        )


    def test_real_single_drive_layout(self):

        drive = self.create_drive(
            letter="C"
        )

        snapshot = self.create_snapshot(
            drives=(drive,)
        )

        layout = self.builder.build(
            snapshot
        )

        self.assertEqual(
            layout.gateway_count,
            1
        )

        placement = layout.placements[0]

        self.assertEqual(

            placement.position,

            (
                0.0,
                layout.ring_radius,
                0.0
            )
        )

        self.assertEqual(
            placement.heading,
            180.0
        )


    def test_specialised_metadata_survives_layout(self):

        drive = self.create_drive(
            label="Windows"
        )

        snapshot = self.create_snapshot(
            drives=(drive,)
        )

        layout = self.builder.build(
            snapshot
        )

        metadata = layout.placements[0].metadata

        self.assertIsInstance(

            metadata,

            DriveGatewayMetadata
        )

        self.assertIs(

            metadata.drive_metadata,

            drive
        )


    def test_layout_sorts_by_drive_letter(self):

        drives = (

            self.create_drive(

                letter="Z",

                label="Alpha"
            ),

            self.create_drive(

                letter="C",

                label="Zulu"
            ),

            self.create_drive(

                letter="D",

                label="Bravo"
            )
        )

        snapshot = self.create_snapshot(
            drives=drives
        )

        layout = self.builder.build(
            snapshot
        )

        letters = tuple(

            placement.metadata.drive_metadata.letter

            for placement in layout.placements
        )

        self.assertEqual(

            letters,

            ("C", "D", "Z")
        )


    def test_all_supported_drive_counts(self):

        for count in range(27):

            with self.subTest(count=count):

                drives = tuple(

                    self.create_drive(
                        letter=letter
                    )

                    for letter in (
                        string.ascii_uppercase[:count]
                    )
                )

                snapshot = self.create_snapshot(
                    drives=drives
                )

                layout = self.builder.build(
                    snapshot
                )

                self.assertEqual(

                    layout.gateway_count,

                    count
                )

                for placement, drive in zip(

                    layout.placements,

                    drives
                ):

                    self.assertIs(

                        placement.metadata.drive_metadata,

                        drive
                    )


    def test_no_directory_gateways_created(self):

        drives = (

            self.create_drive(letter="C"),

            self.create_drive(letter="D")
        )

        snapshot = self.create_snapshot(
            drives=drives
        )

        layout = self.builder.build(
            snapshot
        )

        for placement in layout.placements:

            self.assertIs(

                placement.gateway_type,

                GatewayType.DRIVE
            )


    def test_no_files_or_city_blocks_created(self):

        snapshot = self.create_snapshot(
            drives=(self.create_drive(),)
        )

        layout = self.builder.build(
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

            layout.get_file_placements(),

            ()
        )


    def test_deterministic_layout(self):

        drives = (

            self.create_drive(letter="C"),

            self.create_drive(letter="D"),

            self.create_drive(letter="E")
        )

        first_snapshot = self.create_snapshot(
            drives=drives
        )

        second_snapshot = self.create_snapshot(
            drives=tuple(reversed(drives))
        )

        first = self.builder.build(
            first_snapshot
        )

        second = self.builder.build(
            second_snapshot
        )

        self.assertEqual(

            first,

            second
        )


    def test_updated_volume_label_preserves_spatial_placement(self):

        first_drive = self.create_drive(
            label="Windows"
        )

        second_drive = self.create_drive(
            label="System"
        )

        first_snapshot = self.create_snapshot(
            drives=(first_drive,)
        )

        second_snapshot = self.create_snapshot(
            drives=(second_drive,)
        )

        first_layout = self.builder.build(
            first_snapshot
        )

        second_layout = self.builder.build(
            second_snapshot
        )

        first = first_layout.placements[0]

        second = second_layout.placements[0]

        self.assertNotEqual(

            first.metadata.name,

            second.metadata.name
        )

        self.assertEqual(

            first.position,

            second.position
        )

        self.assertEqual(

            first.heading,

            second.heading
        )

        self.assertEqual(

            first.reserved_bounds,

            second.reserved_bounds
        )

        self.assertEqual(

            first_layout.bounds,

            second_layout.bounds
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )