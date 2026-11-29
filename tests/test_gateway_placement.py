import math

import unittest

from dataclasses import FrozenInstanceError
from dataclasses import replace

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_placement import GatewayPlacement

from layout.oriented_rectangle import OrientedRectangle

from models.environment_location import EnvironmentLocation




class GatewayPlacementTests(unittest.TestCase):

    def create_placement(
        self,
        heading=0.0,
        position=(0.0, 0.0, 0.0),
        gateway_type=GatewayType.DRIVE,
        width=6.0,
        depth=0.8
    ):

        if gateway_type == GatewayType.DRIVE_HUB:

            name = "Drive Hub"

            destination_path = None

        else:

            name = "C:"

            destination_path = "C:\\"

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

        reserved_bounds = EnvironmentBounds(

            minimum_x=-100.0,

            maximum_x=100.0,

            minimum_y=-100.0,

            maximum_y=100.0
        )

        placement = GatewayPlacement(

            metadata=metadata,

            visual_properties=visual_properties,

            position=position,

            heading=heading,

            reserved_bounds=reserved_bounds
        )

        return placement


    def test_gateway_metadata(self):

        placement = self.create_placement()

        self.assertEqual(
            placement.metadata.name,
            "C:"
        )

        self.assertEqual(
            placement.metadata.destination_path,
            "C:\\"
        )


    def test_gateway_type(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                placement = self.create_placement(
                    gateway_type=gateway_type
                )

                self.assertIs(
                    placement.gateway_type,
                    gateway_type
                )


    def test_position_preserved(self):

        position = (
            10.0,
            20.0,
            3.0
        )

        placement = self.create_placement(
            position=position
        )

        self.assertEqual(
            placement.position,
            position
        )


    def test_heading_preserved(self):

        placement = self.create_placement(
            heading=135.0
        )

        self.assertEqual(
            placement.heading,
            135.0
        )


    def test_zero_heading_physical_bounds(self):

        placement = self.create_placement()

        bounds = placement.physical_bounds

        self.assertEqual(
            bounds.minimum_x,
            -3.0
        )

        self.assertEqual(
            bounds.maximum_x,
            3.0
        )

        self.assertEqual(
            bounds.minimum_y,
            -0.4
        )

        self.assertEqual(
            bounds.maximum_y,
            0.4
        )


    def test_ninety_degree_physical_bounds(self):

        placement = self.create_placement(
            heading=90.0
        )

        bounds = placement.physical_bounds

        self.assertEqual(
            bounds.width,
            0.8
        )

        self.assertEqual(
            bounds.depth,
            6.0
        )


    def test_one_hundred_eighty_degree_physical_bounds(self):

        placement = self.create_placement(
            heading=180.0
        )

        expected = self.create_placement(
            heading=0.0
        )

        self.assertEqual(
            placement.physical_bounds,
            expected.physical_bounds
        )


    def test_two_hundred_seventy_degree_physical_bounds(self):

        placement = self.create_placement(
            heading=270.0
        )

        expected = self.create_placement(
            heading=90.0
        )

        self.assertEqual(
            placement.physical_bounds,
            expected.physical_bounds
        )


    def test_forty_five_degree_physical_bounds(self):

        placement = self.create_placement(
            heading=45.0
        )

        bounds = placement.physical_bounds

        expected_dimension = (
            6.8 / math.sqrt(2.0)
        )

        self.assertAlmostEqual(
            bounds.width,
            expected_dimension
        )

        self.assertAlmostEqual(
            bounds.depth,
            expected_dimension
        )


    def test_negative_heading(self):

        placement = self.create_placement(
            heading=-90.0
        )

        expected = self.create_placement(
            heading=270.0
        )

        self.assertEqual(
            placement.physical_bounds,
            expected.physical_bounds
        )


    def test_translated_physical_bounds(self):

        placement = self.create_placement(
            position=(10.0, -20.0, 0.0)
        )

        bounds = placement.physical_bounds

        self.assertAlmostEqual(
            bounds.minimum_x,
            7.0
        )

        self.assertAlmostEqual(
            bounds.maximum_x,
            13.0
        )

        self.assertAlmostEqual(
            bounds.minimum_y,
            -20.4
        )

        self.assertAlmostEqual(
            bounds.maximum_y,
            -19.6
        )


    def test_rotated_translated_physical_bounds(self):

        placement = self.create_placement(

            position=(10.0, -20.0, 0.0),

            heading=90.0
        )

        bounds = placement.physical_bounds

        self.assertAlmostEqual(
            bounds.minimum_x,
            9.6
        )

        self.assertAlmostEqual(
            bounds.maximum_x,
            10.4
        )

        self.assertAlmostEqual(
            bounds.minimum_y,
            -23.0
        )

        self.assertAlmostEqual(
            bounds.maximum_y,
            -17.0
        )


    def test_custom_gateway_dimensions(self):

        placement = self.create_placement(

            width=10.0,

            depth=2.0,

            heading=90.0
        )

        bounds = placement.physical_bounds

        self.assertEqual(
            bounds.width,
            2.0
        )

        self.assertEqual(
            bounds.depth,
            10.0
        )


    def test_reserved_bounds_preserved(self):

        placement = self.create_placement(
            heading=45.0
        )

        expected = EnvironmentBounds(

            minimum_x=-100.0,

            maximum_x=100.0,

            minimum_y=-100.0,

            maximum_y=100.0
        )

        self.assertEqual(
            placement.reserved_bounds,
            expected
        )


    def test_physical_bounds_do_not_modify_reserved_bounds(self):

        placement = self.create_placement(
            heading=45.0
        )

        reserved_bounds = (
            placement.reserved_bounds
        )

        physical_bounds = (
            placement.physical_bounds
        )

        self.assertIs(
            placement.reserved_bounds,
            reserved_bounds
        )

        self.assertNotEqual(
            physical_bounds,
            reserved_bounds
        )


    def test_invalid_heading_rejected_when_calculating_bounds(self):

        placement = self.create_placement(
            heading=math.nan
        )

        with self.assertRaises(ValueError):

            bounds = placement.physical_bounds


    def test_placement_is_immutable(self):

        placement = self.create_placement()

        with self.assertRaises(FrozenInstanceError):

            placement.heading = 90.0

    
    def create_oriented_placement(self):

        placement = self.create_placement(
            heading=35.0
        )

        plot = OrientedRectangle(

            position=placement.position,

            width=10.0,

            depth=16.8,

            heading=placement.heading
        )

        return replace(

            placement,

            reserved_bounds=plot.bounds,

            reserved_plot=plot
        )


    def test_legacy_placement_has_no_reserved_plot(self):

        placement = self.create_placement()

        self.assertIsNone(
            placement.reserved_plot
        )

        self.assertFalse(
            placement.has_reserved_plot
        )


    def test_oriented_reserved_plot_available(self):

        placement = self.create_oriented_placement()

        self.assertTrue(
            placement.has_reserved_plot
        )

        self.assertIsInstance(

            placement.reserved_plot,

            OrientedRectangle
        )


    def test_reserved_plot_dimensions_preserved(self):

        placement = self.create_oriented_placement()

        plot = placement.reserved_plot

        self.assertEqual(
            plot.width,
            10.0
        )

        self.assertEqual(
            plot.depth,
            16.8
        )


    def test_reserved_plot_bounds_match(self):

        placement = self.create_oriented_placement()

        self.assertEqual(

            placement.reserved_bounds,

            placement.reserved_plot.bounds
        )


    def test_invalid_reserved_plot_type(self):

        placement = self.create_placement()

        with self.assertRaises(TypeError):

            replace(

                placement,

                reserved_plot=object()
            )


    def test_mismatched_reserved_plot_position(self):

        placement = self.create_oriented_placement()

        plot = replace(

            placement.reserved_plot,

            position=(10.0, 20.0, 0.0)
        )

        with self.assertRaisesRegex(

            ValueError,

            "position"
        ):

            replace(

                placement,

                reserved_plot=plot,

                reserved_bounds=plot.bounds
            )


    def test_mismatched_reserved_plot_heading(self):

        placement = self.create_oriented_placement()

        plot = replace(

            placement.reserved_plot,

            heading=90.0
        )

        with self.assertRaisesRegex(

            ValueError,

            "heading"
        ):

            replace(

                placement,

                reserved_plot=plot,

                reserved_bounds=plot.bounds
            )


    def test_equivalent_reserved_plot_heading(self):

        placement = self.create_oriented_placement()

        plot = replace(

            placement.reserved_plot,

            heading=placement.heading + 360.0
        )

        replacement = replace(

            placement,

            reserved_plot=plot,

            reserved_bounds=plot.bounds
        )

        self.assertTrue(
            replacement.has_reserved_plot
        )


    def test_mismatched_reserved_plot_bounds(self):

        placement = self.create_oriented_placement()

        bounds = EnvironmentBounds(

            minimum_x=-100.0,

            maximum_x=100.0,

            minimum_y=-100.0,

            maximum_y=100.0
        )

        with self.assertRaisesRegex(

            ValueError,

            "bounds"
        ):

            replace(

                placement,

                reserved_bounds=bounds
            )


    def test_reserved_plot_smaller_than_gateway(self):

        placement = self.create_oriented_placement()

        for width, depth in (
            (1.0, 16.8),
            (10.0, 0.1)
        ):

            with self.subTest(

                width=width,

                depth=depth
            ):

                plot = replace(

                    placement.reserved_plot,

                    width=width,

                    depth=depth
                )

                with self.assertRaisesRegex(

                    ValueError,

                    "smaller"
                ):

                    replace(

                        placement,

                        reserved_plot=plot,

                        reserved_bounds=plot.bounds
                    )


    def test_reserved_plot_is_immutable(self):

        placement = self.create_oriented_placement()

        with self.assertRaises(FrozenInstanceError):

            placement.reserved_plot = None


    def test_drive_hub_gateway_metadata(self):

        placement = self.create_placement(
            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            placement.metadata.name,

            "Drive Hub"
        )

        self.assertIsNone(
            placement.metadata.destination_path
        )

        self.assertIs(

            placement.gateway_type,

            GatewayType.DRIVE_HUB
        )


    def test_drive_hub_gateway_destination_location(self):

        placement = self.create_placement(
            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            placement.metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


    def test_drive_hub_gateway_physical_bounds(self):

        drive = self.create_placement(

            gateway_type=GatewayType.DRIVE,

            heading=45.0
        )

        drive_hub = self.create_placement(

            gateway_type=GatewayType.DRIVE_HUB,

            heading=45.0
        )

        self.assertEqual(

            drive_hub.physical_bounds,

            drive.physical_bounds
        )


    def test_drive_hub_gateway_reserved_plot(self):

        placement = self.create_placement(

            gateway_type=GatewayType.DRIVE_HUB,

            heading=35.0
        )

        plot = OrientedRectangle(

            position=placement.position,

            width=10.0,

            depth=16.8,

            heading=placement.heading
        )

        replacement = replace(

            placement,

            reserved_bounds=plot.bounds,

            reserved_plot=plot
        )

        self.assertTrue(
            replacement.has_reserved_plot
        )

        self.assertEqual(

            replacement.reserved_bounds,

            plot.bounds
        )

        self.assertEqual(

            replacement.metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )