import math

import unittest

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_district import GatewayDistrict

from layout.gateway_placement import GatewayPlacement

from layout.gateway_layout_item import GatewayLayoutItem

from layout.gateway_layout_properties import (
    GatewayLayoutProperties
)

from layout.gateway_district_planner import (
    GatewayDistrictPlanner
)

from models.environment_location import EnvironmentLocation


class GatewayDistrictPlannerTests(unittest.TestCase):

    def setUp(self):

        self.properties = GatewayLayoutProperties()

        self.planner = GatewayDistrictPlanner(
            layout_properties=self.properties
        )

        self.city_bounds = EnvironmentBounds(

            minimum_x=-20.0,

            maximum_x=20.0,

            minimum_y=-20.0,

            maximum_y=20.0
        )


    def create_item(
        self,
        name="Documents",
        destination_path="C:\\Documents",
        gateway_type=GatewayType.CHILD_DIRECTORY,
        width=6.0,
        depth=0.8
    ):

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination_path,

            gateway_type=gateway_type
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


    def create_parent_item(self):

        return self.create_item(

            name="C:",

            destination_path="C:\\",

            gateway_type=GatewayType.PARENT_DIRECTORY
        )

    def create_drive_item(self):

        return self.create_item(

            name="D:",

            destination_path="D:\\",

            gateway_type=GatewayType.DRIVE
        )


    def create_drive_hub_item(self):

        return self.create_item(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )


    def create_drive_hub_item(self):

        return self.create_item(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )


    def create_placement(
        self,
        heading=0.0,
        position=(0.0, 0.0, 0.0),
        plot_width=10.0,
        plot_depth=16.8
    ):

        item = self.create_item()

        placement = self.planner.create_placement(

            item=item,

            position=position,

            plot_width=plot_width,

            plot_depth=plot_depth,

            heading=heading
        )

        return placement


    def test_empty_gateway_collection(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=()
        )

        self.assertIsNone(
            district
        )


    def test_district_type(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_item(),
            )
        )

        self.assertIsInstance(
            district,
            GatewayDistrict
        )


    def test_placement_type(self):

        placement = self.create_placement()

        self.assertIsInstance(
            placement,
            GatewayPlacement
        )


    def test_default_placement_heading(self):

        item = self.create_item()

        placement = self.planner.create_placement(

            item=item,

            position=(0.0, 0.0, 0.0),

            plot_width=10.0,

            plot_depth=16.8
        )

        self.assertEqual(
            placement.heading,
            0.0
        )


    def test_zero_heading_reserved_bounds(self):

        placement = self.create_placement()

        bounds = placement.reserved_bounds

        self.assertEqual(
            bounds.minimum_x,
            -5.0
        )

        self.assertEqual(
            bounds.maximum_x,
            5.0
        )

        self.assertEqual(
            bounds.minimum_y,
            -8.4
        )

        self.assertEqual(
            bounds.maximum_y,
            8.4
        )


    def test_ninety_degree_reserved_bounds(self):

        placement = self.create_placement(
            heading=90.0
        )

        bounds = placement.reserved_bounds

        self.assertEqual(
            bounds.width,
            16.8
        )

        self.assertEqual(
            bounds.depth,
            10.0
        )


    def test_forty_five_degree_reserved_bounds(self):

        placement = self.create_placement(
            heading=45.0
        )

        bounds = placement.reserved_bounds

        expected_dimension = (
            26.8 / math.sqrt(2.0)
        )

        self.assertAlmostEqual(
            bounds.width,
            expected_dimension
        )

        self.assertAlmostEqual(
            bounds.depth,
            expected_dimension
        )


    def test_translated_reserved_bounds(self):

        placement = self.create_placement(

            position=(10.0, -20.0, 0.0),

            heading=90.0
        )

        bounds = placement.reserved_bounds

        self.assertAlmostEqual(
            bounds.minimum_x,
            1.6
        )

        self.assertAlmostEqual(
            bounds.maximum_x,
            18.4
        )

        self.assertAlmostEqual(
            bounds.minimum_y,
            -25.0
        )

        self.assertAlmostEqual(
            bounds.maximum_y,
            -15.0
        )


    def test_heading_preserved(self):

        placement = self.create_placement(
            heading=135.0
        )

        self.assertEqual(
            placement.heading,
            135.0
        )


    def test_metadata_and_visual_properties_preserved(self):

        item = self.create_item()

        placement = self.planner.create_placement(

            item=item,

            position=(0.0, 0.0, 0.0),

            plot_width=10.0,

            plot_depth=16.8,

            heading=45.0
        )

        self.assertIs(
            placement.metadata,
            item.metadata
        )

        self.assertIs(
            placement.visual_properties,
            item.visual_properties
        )


    def test_reserved_bounds_contain_physical_bounds(self):

        for heading in range(0, 360, 5):

            with self.subTest(heading=heading):

                placement = self.create_placement(
                    heading=heading
                )

                reserved = placement.reserved_bounds

                physical = placement.physical_bounds

                self.assertLessEqual(

                    reserved.minimum_x,

                    physical.minimum_x
                )

                self.assertGreaterEqual(

                    reserved.maximum_x,

                    physical.maximum_x
                )

                self.assertLessEqual(

                    reserved.minimum_y,

                    physical.minimum_y
                )

                self.assertGreaterEqual(

                    reserved.maximum_y,

                    physical.maximum_y
                )


    def test_invalid_placement_heading(self):

        with self.assertRaises(ValueError):

            self.create_placement(
                heading=math.nan
            )


    def test_single_parent_gateway(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_parent_item(),
            )
        )

        self.assertEqual(
            district.gateway_count,
            1
        )

        self.assertIsNotNone(
            district.parent_gateway
        )

        self.assertEqual(
            district.row_count,
            0
        )


    def test_duplicate_parent_gateways_rejected(self):

        with self.assertRaises(ValueError):

            self.planner.create_district(

                city_bounds=self.city_bounds,

                gateway_items=(

                    self.create_parent_item(),

                    self.create_parent_item()
                )
            )


    def test_single_child_gateway_position(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_item(),
            )
        )

        placement = district.placements[0]

        x, y, z = placement.position

        self.assertAlmostEqual(
            x,
            9.0
        )

        self.assertAlmostEqual(
            y,
            -40.4
        )

        self.assertEqual(
            z,
            0.0
        )


    def test_single_parent_gateway_position(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_parent_item(),
            )
        )

        placement = district.parent_gateway

        x, y, z = placement.position

        self.assertEqual(
            x,
            0.0
        )

        self.assertAlmostEqual(
            y,
            -40.4
        )

        self.assertEqual(
            z,
            0.0
        )


    def test_parent_precedes_child_gateways(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_item(),

                self.create_parent_item()
            )
        )

        self.assertIs(

            district.placements[0].gateway_type,

            GatewayType.PARENT_DIRECTORY
        )

        self.assertIs(

            district.placements[1].gateway_type,

            GatewayType.CHILD_DIRECTORY
        )


    def test_child_gateways_sorted(self):

        items = (

            self.create_item(
                name="Zulu",
                destination_path="C:\\Zulu"
            ),

            self.create_item(
                name="Alpha",
                destination_path="C:\\Alpha"
            ),

            self.create_item(
                name="Bravo",
                destination_path="C:\\Bravo"
            )
        )

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=items
        )

        names = tuple(

            placement.metadata.name

            for placement in district.placements
        )

        self.assertEqual(
            names,
            ("Alpha", "Bravo", "Zulu")
        )


    def test_alternating_gateway_positions(self):

        items = tuple(

            self.create_item(

                name=f"Directory {index}",

                destination_path=f"C:\\Directory {index}"
            )

            for index in range(6)
        )

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=items
        )

        positions = tuple(

            placement.position[0]

            for placement in district.placements
        )

        self.assertEqual(

            positions,

            (
                9.0,
                -9.0,
                23.0,
                -23.0,
                37.0,
                -37.0
            )
        )


    def test_multiple_gateway_rows(self):

        items = tuple(

            self.create_item(

                name=f"Directory {index}",

                destination_path=f"C:\\Directory {index}"
            )

            for index in range(7)
        )

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=items
        )

        self.assertEqual(
            district.row_count,
            2
        )

        first = district.placements[0]

        last = district.placements[-1]

        separation = (

            first.position[1]

            - last.position[1]
        )

        self.assertAlmostEqual(
            separation,
            20.8
        )


    def test_existing_district_headings_remain_zero(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_parent_item(),

                self.create_item(),

                self.create_drive_item()
            )
        )

        for placement in district.placements:

            self.assertEqual(
                placement.heading,
                0.0
            )


    def test_drive_gateway_preserved(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_drive_item(),
            )
        )

        self.assertEqual(
            len(district.drive_gateways),
            1
        )

        self.assertEqual(

            district.drive_gateways[0].metadata.name,

            "D:"
        )


    def test_district_contains_reserved_bounds(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_parent_item(),

                self.create_item(),

                self.create_drive_item()
            )
        )

        for placement in district.placements:

            reserved = placement.reserved_bounds

            self.assertTrue(

                district.bounds.contains(

                    reserved.minimum_x,

                    reserved.minimum_y
                )
            )

            self.assertTrue(

                district.bounds.contains(

                    reserved.maximum_x,

                    reserved.maximum_y
                )
            )


    def test_district_separation_from_city(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_item(),
            )
        )

        separation = (

            self.city_bounds.minimum_y

            - district.bounds.maximum_y
        )

        self.assertAlmostEqual(

            separation,

            self.properties.city_separation
        )


    def test_connecting_street_boundaries(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_item(),
            )
        )

        street = district.connecting_street_bounds

        self.assertEqual(

            street.minimum_y,

            district.bounds.maximum_y
        )

        self.assertEqual(

            street.maximum_y,

            self.city_bounds.minimum_y
        )


    def test_deterministic_district_layout(self):

        items = (

            self.create_parent_item(),

            self.create_item(),

            self.create_drive_item()
        )

        first = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=items
        )

        second = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=tuple(reversed(items))
        )

        self.assertEqual(
            first,
            second
        )


    def test_partition_drive_hub_gateway(self):

        item = self.create_drive_hub_item()

        return_item, destinations = (
            self.planner.partition_gateways(
                (item,)
            )
        )

        self.assertIs(

            return_item,

            item
        )

        self.assertEqual(

            destinations,

            ()
        )


    def test_partition_drive_hub_and_children(self):

        drive_hub = self.create_drive_hub_item()

        child = self.create_item()

        return_item, destinations = (
            self.planner.partition_gateways(
                (
                    child,
                    drive_hub
                )
            )
        )

        self.assertIs(

            return_item,

            drive_hub
        )

        self.assertEqual(

            destinations,

            (child,)
        )


    def test_duplicate_drive_hub_gateways_rejected(self):

        with self.assertRaisesRegex(

            ValueError,

            "Only one return gateway"
        ):

            self.planner.create_district(

                city_bounds=self.city_bounds,

                gateway_items=(

                    self.create_drive_hub_item(),

                    self.create_drive_hub_item()
                )
            )


    def test_parent_and_drive_hub_gateways_rejected(self):

        items = (

            self.create_parent_item(),

            self.create_drive_hub_item()
        )

        for order in (

            items,

            tuple(reversed(items))
        ):

            with self.subTest(items=order):

                with self.assertRaisesRegex(

                    ValueError,

                    "Only one return gateway"
                ):

                    self.planner.create_district(

                        city_bounds=self.city_bounds,

                        gateway_items=order
                    )


    def test_single_drive_hub_gateway(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.assertEqual(

            district.gateway_count,

            1
        )

        self.assertEqual(

            district.row_count,

            0
        )

        self.assertIs(

            district.placements[0].gateway_type,

            GatewayType.DRIVE_HUB
        )


    def test_drive_hub_gateway_position(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        placement = district.placements[0]

        x, y, z = placement.position

        self.assertEqual(
            x,
            0.0
        )

        self.assertAlmostEqual(
            y,
            -40.4
        )

        self.assertEqual(
            z,
            0.0
        )


    def test_drive_hub_matches_parent_gateway_geometry(self):

        parent_district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_parent_item(),
            )
        )

        hub_district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        parent = parent_district.placements[0]

        drive_hub = hub_district.placements[0]

        self.assertEqual(

            drive_hub.position,

            parent.position
        )

        self.assertEqual(

            drive_hub.reserved_bounds,

            parent.reserved_bounds
        )

        self.assertEqual(

            drive_hub.physical_bounds,

            parent.physical_bounds
        )

        self.assertEqual(

            hub_district.bounds,

            parent_district.bounds
        )


    def test_drive_hub_precedes_child_gateways(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_item(),

                self.create_drive_hub_item()
            )
        )

        first, second = district.placements

        self.assertIs(

            first.gateway_type,

            GatewayType.DRIVE_HUB
        )

        self.assertIs(

            second.gateway_type,

            GatewayType.CHILD_DIRECTORY
        )

        self.assertGreater(

            first.position[1],

            second.position[1]
        )


    def test_drive_hub_destination_preserved(self):

        item = self.create_drive_hub_item()

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(item,)
        )

        placement = district.placements[0]

        self.assertIs(

            placement.metadata,

            item.metadata
        )

        self.assertIsNone(
            placement.metadata.destination_path
        )

        self.assertEqual(

            placement.metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


    def test_drive_hub_does_not_change_child_row_count(self):

        children = tuple(

            self.create_item(

                name=f"Directory {index}",

                destination_path=f"C:\\Directory {index}"
            )

            for index in range(7)
        )

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_drive_hub_item(),

                *children
            )
        )

        self.assertEqual(

            district.gateway_count,

            8
        )

        self.assertEqual(

            district.row_count,

            2
        )


    def test_drive_hub_reserved_bounds_contained(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_item()
            )
        )

        for placement in district.placements:

            reserved = placement.reserved_bounds

            self.assertTrue(

                district.bounds.contains(

                    reserved.minimum_x,

                    reserved.minimum_y
                )
            )

            self.assertTrue(

                district.bounds.contains(

                    reserved.maximum_x,

                    reserved.maximum_y
                )
            )


    def test_drive_hub_district_layout_is_deterministic(self):

        items = (

            self.create_item(

                name="Zulu",

                destination_path=r"C:\Zulu"
            ),

            self.create_drive_hub_item(),

            self.create_item(

                name="Alpha",

                destination_path=r"C:\Alpha"
            )
        )

        first = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=items
        )

        second = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=tuple(
                reversed(items)
            )
        )

        self.assertEqual(

            first,

            second
        )


    def test_drive_hub_gateway_accessor(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_item()
            )
        )

        self.assertIs(

            district.drive_hub_gateway,

            district.placements[0]
        )

        self.assertIsNone(
            district.parent_gateway
        )


    def test_drive_hub_return_gateway_accessor(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.assertIs(

            district.return_gateway,

            district.drive_hub_gateway
        )

        self.assertTrue(
            district.has_return_gateway
        )


    def test_parent_return_gateway_accessor(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(
                self.create_parent_item(),
            )
        )

        self.assertIs(

            district.return_gateway,

            district.parent_gateway
        )

        self.assertTrue(
            district.has_return_gateway
        )

        self.assertIsNone(
            district.drive_hub_gateway
        )


    def test_destination_only_district_has_no_return_gateway(self):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(

                self.create_item(),

                self.create_drive_item()
            )
        )

        self.assertIsNone(
            district.return_gateway
        )

        self.assertFalse(
            district.has_return_gateway
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )