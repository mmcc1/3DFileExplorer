import unittest

from dataclasses import FrozenInstanceError

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from models.environment_location import EnvironmentLocation

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_placement import GatewayPlacement

from layout.gateway_district import GatewayDistrict


class GatewayDistrictTests(unittest.TestCase):

    def setUp(self):

        self.bounds = EnvironmentBounds(

            minimum_x=-50.0,

            maximum_x=50.0,

            minimum_y=-80.0,

            maximum_y=-20.0
        )

        self.corridor_bounds = EnvironmentBounds(

            minimum_x=-4.0,

            maximum_x=4.0,

            minimum_y=-80.0,

            maximum_y=-20.0
        )

        self.connecting_street_bounds = EnvironmentBounds(

            minimum_x=-4.0,

            maximum_x=4.0,

            minimum_y=-20.0,

            maximum_y=-12.0
        )


    def create_placement(
        self,
        gateway_type,
        name,
        destination_path,
        position=(0.0, -40.0, 0.0)
    ):

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination_path,

            gateway_type=gateway_type
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=gateway_type
        )

        x, y, z = position

        reserved_bounds = EnvironmentBounds(

            minimum_x=x - 5.0,

            maximum_x=x + 5.0,

            minimum_y=y - 8.4,

            maximum_y=y + 8.4
        )

        placement = GatewayPlacement(

            metadata=metadata,

            visual_properties=visual_properties,

            position=position,

            heading=0.0,

            reserved_bounds=reserved_bounds
        )

        return placement


    def create_parent_gateway(self):

        return self.create_placement(

            gateway_type=GatewayType.PARENT_DIRECTORY,

            name="C:",

            destination_path="C:\\"
        )


    def create_drive_hub_gateway(self):

        return self.create_placement(

            gateway_type=GatewayType.DRIVE_HUB,

            name="Drive Hub",

            destination_path=None
        )


    def create_child_gateway(
        self,
        name="Documents",
        position=(9.0, -60.0, 0.0)
    ):

        return self.create_placement(

            gateway_type=GatewayType.CHILD_DIRECTORY,

            name=name,

            destination_path=f"C:\\{name}",

            position=position
        )


    def create_drive_gateway(self):

        return self.create_placement(

            gateway_type=GatewayType.DRIVE,

            name="D:",

            destination_path="D:\\",

            position=(-9.0, -60.0, 0.0)
        )


    def create_district(
        self,
        placements=(),
        row_count=0
    ):

        district = GatewayDistrict(

            placements=placements,

            bounds=self.bounds,

            corridor_bounds=self.corridor_bounds,

            connecting_street_bounds=(
                self.connecting_street_bounds
            ),

            row_count=row_count
        )

        return district


    def test_empty_gateway_count(self):

        district = self.create_district()

        self.assertEqual(

            district.gateway_count,

            0
        )


    def test_gateway_count(self):

        district = self.create_district(

            placements=(

                self.create_parent_gateway(),

                self.create_child_gateway(),

                self.create_drive_gateway()
            )
        )

        self.assertEqual(

            district.gateway_count,

            3
        )


    def test_placements_preserved(self):

        placements = (

            self.create_drive_hub_gateway(),

            self.create_child_gateway()
        )

        district = self.create_district(
            placements=placements
        )

        self.assertIs(

            district.placements,

            placements
        )


    def test_bounds_preserved(self):

        district = self.create_district()

        self.assertIs(

            district.bounds,

            self.bounds
        )


    def test_corridor_bounds_preserved(self):

        district = self.create_district()

        self.assertIs(

            district.corridor_bounds,

            self.corridor_bounds
        )


    def test_connecting_street_bounds_preserved(self):

        district = self.create_district()

        self.assertIs(

            district.connecting_street_bounds,

            self.connecting_street_bounds
        )


    def test_row_count_preserved(self):

        district = self.create_district(
            row_count=3
        )

        self.assertEqual(

            district.row_count,

            3
        )


    def test_district_width(self):

        district = self.create_district()

        self.assertEqual(

            district.width,

            100.0
        )


    def test_district_depth(self):

        district = self.create_district()

        self.assertEqual(

            district.depth,

            60.0
        )


    def test_parent_gateway_available(self):

        parent = self.create_parent_gateway()

        district = self.create_district(

            placements=(

                self.create_child_gateway(),

                parent
            )
        )

        self.assertIs(

            district.parent_gateway,

            parent
        )


    def test_parent_gateway_absent(self):

        district = self.create_district(

            placements=(
                self.create_child_gateway(),
            )
        )

        self.assertIsNone(
            district.parent_gateway
        )


    def test_drive_hub_is_not_parent_gateway(self):

        district = self.create_district(

            placements=(
                self.create_drive_hub_gateway(),
            )
        )

        self.assertIsNone(
            district.parent_gateway
        )


    def test_drive_hub_gateway_available(self):

        drive_hub = self.create_drive_hub_gateway()

        district = self.create_district(

            placements=(

                self.create_child_gateway(),

                drive_hub
            )
        )

        self.assertIs(

            district.drive_hub_gateway,

            drive_hub
        )


    def test_drive_hub_gateway_absent(self):

        district = self.create_district(

            placements=(

                self.create_parent_gateway(),

                self.create_child_gateway(),

                self.create_drive_gateway()
            )
        )

        self.assertIsNone(
            district.drive_hub_gateway
        )


    def test_drive_hub_destination_location(self):

        district = self.create_district(

            placements=(
                self.create_drive_hub_gateway(),
            )
        )

        gateway = district.drive_hub_gateway

        self.assertIsNone(
            gateway.metadata.destination_path
        )

        self.assertEqual(

            gateway.metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


    def test_parent_is_return_gateway(self):

        parent = self.create_parent_gateway()

        district = self.create_district(

            placements=(

                self.create_child_gateway(),

                parent
            )
        )

        self.assertIs(

            district.return_gateway,

            parent
        )


    def test_drive_hub_is_return_gateway(self):

        drive_hub = self.create_drive_hub_gateway()

        district = self.create_district(

            placements=(

                self.create_child_gateway(),

                drive_hub
            )
        )

        self.assertIs(

            district.return_gateway,

            drive_hub
        )


    def test_empty_district_has_no_return_gateway(self):

        district = self.create_district()

        self.assertIsNone(
            district.return_gateway
        )

        self.assertFalse(
            district.has_return_gateway
        )


    def test_destination_gateways_are_not_return_gateways(self):

        district = self.create_district(

            placements=(

                self.create_child_gateway(),

                self.create_drive_gateway()
            )
        )

        self.assertIsNone(
            district.return_gateway
        )

        self.assertFalse(
            district.has_return_gateway
        )


    def test_has_parent_return_gateway(self):

        district = self.create_district(

            placements=(
                self.create_parent_gateway(),
            )
        )

        self.assertTrue(
            district.has_return_gateway
        )


    def test_has_drive_hub_return_gateway(self):

        district = self.create_district(

            placements=(
                self.create_drive_hub_gateway(),
            )
        )

        self.assertTrue(
            district.has_return_gateway
        )


    def test_child_gateways_filtered(self):

        first = self.create_child_gateway(
            name="Documents"
        )

        second = self.create_child_gateway(

            name="Images",

            position=(-9.0, -60.0, 0.0)
        )

        district = self.create_district(

            placements=(

                self.create_drive_hub_gateway(),

                first,

                self.create_drive_gateway(),

                second
            )
        )

        self.assertEqual(

            district.child_gateways,

            (first, second)
        )


    def test_child_gateway_order_preserved(self):

        first = self.create_child_gateway(
            name="Zulu"
        )

        second = self.create_child_gateway(
            name="Alpha"
        )

        district = self.create_district(

            placements=(first, second)
        )

        self.assertEqual(

            district.child_gateways,

            (first, second)
        )


    def test_no_child_gateways(self):

        district = self.create_district(

            placements=(
                self.create_drive_hub_gateway(),
            )
        )

        self.assertEqual(

            district.child_gateways,

            ()
        )


    def test_drive_gateways_filtered(self):

        drive = self.create_drive_gateway()

        district = self.create_district(

            placements=(

                self.create_drive_hub_gateway(),

                self.create_child_gateway(),

                drive
            )
        )

        self.assertEqual(

            district.drive_gateways,

            (drive,)
        )


    def test_drive_hub_is_not_drive_gateway(self):

        district = self.create_district(

            placements=(
                self.create_drive_hub_gateway(),
            )
        )

        self.assertEqual(

            district.drive_gateways,

            ()
        )


    def test_empty_gateway_collections(self):

        district = self.create_district()

        self.assertEqual(

            district.child_gateways,

            ()
        )

        self.assertEqual(

            district.drive_gateways,

            ()
        )

        self.assertIsNone(
            district.parent_gateway
        )

        self.assertIsNone(
            district.drive_hub_gateway
        )


    def test_district_is_immutable(self):

        district = self.create_district()

        with self.assertRaises(FrozenInstanceError):

            district.row_count = 5


    def test_return_gateway_property_is_read_only(self):

        district = self.create_district()

        with self.assertRaises(FrozenInstanceError):

            district.return_gateway = (
                self.create_drive_hub_gateway()
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )