import unittest

from datetime import datetime

from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine
from layout.city_layout_properties import CityLayoutProperties

from layout.environment_bounds import EnvironmentBounds
from layout.environment_layout_engine import EnvironmentLayoutEngine

from layout.gateway_district_planner import GatewayDistrictPlanner
from layout.gateway_layout_item import GatewayLayoutItem
from layout.gateway_layout_properties import GatewayLayoutProperties

from models.file_metadata import FileMetadata
from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver
from spatial.gateway_visual_properties import GatewayVisualProperties


class GatewayLayoutTests(unittest.TestCase):

    def setUp(self):

        self.properties = GatewayLayoutProperties()

        self.planner = GatewayDistrictPlanner(
            layout_properties=self.properties
        )

        self.city_bounds = EnvironmentBounds(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-52.0,
            maximum_y=52.0
        )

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

        self.environment_engine = EnvironmentLayoutEngine(
            city_layout_engine=city_engine,
            gateway_district_planner=self.planner
        )


    def create_gateway(
        self,
        name,
        gateway_type=GatewayType.CHILD_DIRECTORY,
        destination_path=None,
        width=6.0,
        depth=0.8
    ):

        if destination_path is None:

            destination_path = (
                f"C:\\Projects\\{name}"
            )

        metadata = GatewayMetadata(
            name=name,
            gateway_type=gateway_type,
            destination_path=destination_path
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=gateway_type,
            width=width,
            depth=depth
        )

        item = GatewayLayoutItem(
            metadata=metadata,
            visual_properties=visual_properties
        )

        return item


    def create_gateways(
        self,
        count
    ):

        items = []

        for index in range(count):

            item = self.create_gateway(
                name=f"Directory_{index:04d}"
            )

            items.append(
                item
            )

        return items


    def create_parent_gateway(self):

        return self.create_gateway(
            name="Projects",
            gateway_type=GatewayType.PARENT_DIRECTORY,
            destination_path="C:\\Projects"
        )


    def create_file(self):

        timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )

        metadata = FileMetadata(
            name="example.txt",
            size_bytes=1024,
            created_at=timestamp,
            modified_at=timestamp
        )

        return metadata


    def create_district(
        self,
        items
    ):

        return self.planner.create_district(
            city_bounds=self.city_bounds,
            gateway_items=items
        )


    def bounds_overlap(
        self,
        first,
        second
    ):

        tolerance = 0.000001

        overlap_x = (

            first.minimum_x
            < second.maximum_x - tolerance

            and

            first.maximum_x
            > second.minimum_x + tolerance
        )

        overlap_y = (

            first.minimum_y
            < second.maximum_y - tolerance

            and

            first.maximum_y
            > second.minimum_y + tolerance
        )

        return (
            overlap_x
            and overlap_y
        )


    def assert_bounds_contained(
        self,
        outer,
        inner
    ):

        tolerance = 0.000001

        self.assertLessEqual(
            outer.minimum_x,
            inner.minimum_x + tolerance
        )

        self.assertGreaterEqual(
            outer.maximum_x,
            inner.maximum_x - tolerance
        )

        self.assertLessEqual(
            outer.minimum_y,
            inner.minimum_y + tolerance
        )

        self.assertGreaterEqual(
            outer.maximum_y,
            inner.maximum_y - tolerance
        )


    def test_default_properties(self):

        self.assertEqual(
            self.properties.gateways_per_row,
            6
        )

        self.assertAlmostEqual(
            self.properties.calculate_plot_width(6.0),
            10.0
        )

        self.assertAlmostEqual(
            self.properties.calculate_plot_depth(0.8),
            16.8
        )


    def test_invalid_properties(self):

        configurations = (

            {"side_clearance": 0},

            {"approach_clearance": -1},

            {"plot_spacing": 0},

            {"perimeter_padding": -1},

            {"corridor_width": 0},

            {"columns_per_side": 0},

            {"columns_per_side": 2.5},

            {"columns_per_side": True},

            {"city_separation": 0},

            {"side_clearance": float("nan")}
        )

        for configuration in configurations:

            with self.subTest(configuration=configuration):

                with self.assertRaises(ValueError):

                    GatewayLayoutProperties(
                        **configuration
                    )


    def test_empty_gateway_collection(self):

        district = self.create_district(
            []
        )

        self.assertIsNone(
            district
        )


    def test_single_child_gateway(self):

        item = self.create_gateway(
            "Documents"
        )

        district = self.create_district(
            [item]
        )

        self.assertEqual(
            district.gateway_count,
            1
        )

        self.assertEqual(
            district.row_count,
            1
        )

        self.assertEqual(
            district.placements[0].metadata,
            item.metadata
        )


    def test_parent_only_district(self):

        parent = self.create_parent_gateway()

        district = self.create_district(
            [parent]
        )

        self.assertEqual(
            district.gateway_count,
            1
        )

        self.assertEqual(
            district.row_count,
            0
        )

        self.assertIsNotNone(
            district.parent_gateway
        )

        self.assertAlmostEqual(
            district.width,
            18.0
        )

        self.assertAlmostEqual(
            district.depth,
            24.8
        )


    def test_duplicate_parent_rejected(self):

        parent = self.create_parent_gateway()

        with self.assertRaises(ValueError):

            self.create_district(
                [parent, parent]
            )


    def test_parent_placed_first(self):

        items = self.create_gateways(
            10
        )

        parent = self.create_parent_gateway()

        items.append(
            parent
        )

        district = self.create_district(
            items
        )

        self.assertEqual(
            district.placements[0].metadata,
            parent.metadata
        )

        self.assertEqual(
            district.parent_gateway.position[0],
            0.0
        )

        self.assertEqual(
            len(district.child_gateways),
            10
        )


    def test_alphabetical_ordering(self):

        items = [

            self.create_gateway("Zulu"),

            self.create_gateway("alpha"),

            self.create_gateway("Beta")
        ]

        district = self.create_district(
            items
        )

        names = [

            placement.metadata.name

            for placement in district.placements
        ]

        self.assertEqual(
            names,
            ["alpha", "Beta", "Zulu"]
        )


    def test_alternating_gateway_positions(self):

        district = self.create_district(
            self.create_gateways(6)
        )

        actual_positions = [

            placement.position[0]

            for placement in district.placements
        ]

        expected_positions = [

            9.0,

            -9.0,

            23.0,

            -23.0,

            37.0,

            -37.0
        ]

        self.assertEqual(
            actual_positions,
            expected_positions
        )


    def test_row_allocation(self):

        configurations = (

            (1, 1),

            (6, 1),

            (7, 2),

            (12, 2),

            (13, 3)
        )

        for gateway_count, expected_rows in configurations:

            with self.subTest(gateway_count=gateway_count):

                district = self.create_district(
                    self.create_gateways(gateway_count)
                )

                self.assertEqual(
                    district.row_count,
                    expected_rows
                )


    def test_district_dimensions(self):

        district = self.create_district(
            self.create_gateways(7)
        )

        self.assertAlmostEqual(
            district.width,
            92.0
        )

        self.assertAlmostEqual(
            district.depth,
            45.6
        )


    def test_district_separation(self):

        district = self.create_district(
            self.create_gateways(10)
        )

        separation = (

            self.city_bounds.minimum_y

            -

            district.bounds.maximum_y
        )

        self.assertAlmostEqual(
            separation,
            self.properties.city_separation
        )

        self.assertFalse(
            self.bounds_overlap(
                self.city_bounds,
                district.bounds
            )
        )


    def test_connecting_street(self):

        district = self.create_district(
            self.create_gateways(10)
        )

        street = district.connecting_street_bounds

        self.assertEqual(
            street.maximum_y,
            self.city_bounds.minimum_y
        )

        self.assertEqual(
            street.minimum_y,
            district.bounds.maximum_y
        )

        self.assertEqual(
            street.width,
            self.properties.corridor_width
        )


    def test_gateway_clearance(self):

        district = self.create_district(
            self.create_gateways(20)
        )

        for placement in district.placements:

            physical = placement.physical_bounds

            reserved = placement.reserved_bounds

            self.assertAlmostEqual(
                physical.minimum_x - reserved.minimum_x,
                self.properties.side_clearance
            )

            self.assertAlmostEqual(
                reserved.maximum_x - physical.maximum_x,
                self.properties.side_clearance
            )

            self.assertAlmostEqual(
                physical.minimum_y - reserved.minimum_y,
                self.properties.approach_clearance
            )

            self.assertAlmostEqual(
                reserved.maximum_y - physical.maximum_y,
                self.properties.approach_clearance
            )


    def test_gateway_plots_do_not_overlap(self):

        items = self.create_gateways(
            100
        )

        items.append(
            self.create_parent_gateway()
        )

        district = self.create_district(
            items
        )

        for index, first in enumerate(district.placements):

            remaining = district.placements[index + 1:]

            for second in remaining:

                self.assertFalse(
                    self.bounds_overlap(
                        first.reserved_bounds,
                        second.reserved_bounds
                    )
                )


    def test_gateway_plots_inside_district(self):

        items = self.create_gateways(
            100
        )

        items.append(
            self.create_parent_gateway()
        )

        district = self.create_district(
            items
        )

        for placement in district.placements:

            self.assert_bounds_contained(
                district.bounds,
                placement.reserved_bounds
            )


    def test_destination_plots_clear_of_corridor(self):

        district = self.create_district(
            self.create_gateways(100)
        )

        for placement in district.placements:

            self.assertFalse(
                self.bounds_overlap(
                    district.corridor_bounds,
                    placement.reserved_bounds
                )
            )


    def test_deterministic_placement(self):

        items = self.create_gateways(
            100
        )

        first = self.create_district(
            items
        )

        second = self.create_district(
            reversed(items)
        )

        self.assertEqual(
            first,
            second
        )


    def test_stable_gateway_positions(self):

        items = self.create_gateways(
            100
        )

        first = self.create_district(
            items[:10]
        )

        second = self.create_district(
            items
        )

        self.assertEqual(
            first.placements,
            second.placements[:10]
        )


    def test_drive_gateways(self):

        items = [

            self.create_gateway(
                name="C:",
                gateway_type=GatewayType.DRIVE,
                destination_path="C:\\"
            ),

            self.create_gateway(
                name="D:",
                gateway_type=GatewayType.DRIVE,
                destination_path="D:\\"
            )
        ]

        district = self.create_district(
            items
        )

        self.assertEqual(
            len(district.drive_gateways),
            2
        )

        self.assertEqual(
            len(district.child_gateways),
            0
        )

        self.assertIsNone(
            district.parent_gateway
        )


    def test_variable_gateway_dimensions(self):

        items = [

            self.create_gateway(
                name="Small",
                width=6.0,
                depth=0.8
            ),

            self.create_gateway(
                name="Large",
                width=8.0,
                depth=1.2
            )
        ]

        district = self.create_district(
            items
        )

        for placement in district.placements:

            self.assertAlmostEqual(
                placement.reserved_bounds.width,
                12.0
            )

            self.assertAlmostEqual(
                placement.reserved_bounds.depth,
                17.2
            )

            self.assert_bounds_contained(
                placement.reserved_bounds,
                placement.physical_bounds
            )


    def test_large_gateway_collection(self):

        items = self.create_gateways(
            10000
        )

        district = self.create_district(
            items
        )

        self.assertEqual(
            district.gateway_count,
            10000
        )

        self.assertEqual(
            district.row_count,
            1667
        )

        for placement in district.placements:

            self.assert_bounds_contained(
                district.bounds,
                placement.reserved_bounds
            )


    def test_empty_environment(self):

        layout = self.environment_engine.create_layout(
            files=[],
            gateway_items=[]
        )

        self.assertEqual(
            layout.file_count,
            0
        )

        self.assertEqual(
            layout.gateway_count,
            0
        )

        self.assertIsNone(
            layout.gateway_district
        )

        self.assertEqual(
            layout.bounds,
            layout.city.bounds
        )


    def test_files_only_environment(self):

        layout = self.environment_engine.create_layout(
            files=[self.create_file()],
            gateway_items=[]
        )

        self.assertEqual(
            layout.file_count,
            1
        )

        self.assertEqual(
            layout.gateway_count,
            0
        )

        self.assertEqual(
            layout.bounds,
            layout.city.bounds
        )


    def test_gateways_only_environment(self):

        layout = self.environment_engine.create_layout(
            files=[],
            gateway_items=self.create_gateways(20)
        )

        self.assertEqual(
            layout.file_count,
            0
        )

        self.assertEqual(
            layout.gateway_count,
            20
        )

        self.assertEqual(
            layout.navigation_origin,
            (0.0, 0.0, 0.0)
        )

        self.assertGreater(
            layout.depth,
            layout.city.depth
        )


    def test_combined_environment_boundaries(self):

        layout = self.environment_engine.create_layout(
            files=[self.create_file()],
            gateway_items=self.create_gateways(20)
        )

        self.assert_bounds_contained(
            layout.bounds,
            layout.city.bounds
        )

        self.assert_bounds_contained(
            layout.bounds,
            layout.gateway_district.bounds
        )

        self.assert_bounds_contained(
            layout.bounds,
            layout.gateway_district.connecting_street_bounds
        )


    def test_combined_environment_placements(self):

        files = [
            self.create_file()
        ]

        gateways = self.create_gateways(
            10
        )

        layout = self.environment_engine.create_layout(
            files=files,
            gateway_items=gateways
        )

        self.assertEqual(
            len(layout.get_file_placements()),
            1
        )

        self.assertEqual(
            len(layout.get_gateway_placements()),
            10
        )


    def test_navigation_origin_unchanged(self):

        layout = self.environment_engine.create_layout(
            files=[self.create_file()],
            gateway_items=self.create_gateways(100)
        )

        self.assertEqual(
            layout.navigation_origin,
            (0.0, 0.0, 0.0)
        )

        self.assertNotEqual(
            layout.bounds.centre,
            layout.navigation_origin
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )