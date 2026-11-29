import math

import unittest

from dataclasses import FrozenInstanceError

from layout.drive_hub_layout import DriveHubLayout

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_placement import GatewayPlacement

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DriveHubLayoutTests(unittest.TestCase):

    def create_bounds(self):

        return EnvironmentBounds(

            minimum_x=-40.0,

            maximum_x=40.0,

            minimum_y=-40.0,

            maximum_y=40.0
        )


    def create_placement(
        self,
        letter="C",
        gateway_type=GatewayType.DRIVE
    ):

        metadata = GatewayMetadata(

            name=f"{letter}:",

            destination_path=f"{letter}:\\",

            gateway_type=gateway_type
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=gateway_type
        )

        reserved_bounds = EnvironmentBounds(

            minimum_x=-5.0,

            maximum_x=5.0,

            minimum_y=11.6,

            maximum_y=28.4
        )

        return GatewayPlacement(

            metadata=metadata,

            visual_properties=visual_properties,

            position=(0.0, 20.0, 0.0),

            heading=180.0,

            reserved_bounds=reserved_bounds
        )


    def create_layout(
        self,
        **overrides
    ):

        arguments = {

            "placements": (
                self.create_placement(),
            ),

            "bounds": self.create_bounds(),

            "plaza_radius": 8.0,

            "ring_radius": 20.0
        }

        arguments.update(
            overrides
        )

        return DriveHubLayout(
            **arguments
        )


    def test_layout_properties(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.plaza_radius,
            8.0
        )

        self.assertEqual(
            layout.ring_radius,
            20.0
        )


    def test_navigation_origin(self):

        layout = self.create_layout()

        self.assertEqual(

            layout.navigation_origin,

            (0.0, 0.0, 0.0)
        )


    def test_gateway_count(self):

        layout = self.create_layout(

            placements=(

                self.create_placement("C"),

                self.create_placement("D")
            )
        )

        self.assertEqual(
            layout.gateway_count,
            2
        )


    def test_drive_count(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.drive_count,
            layout.gateway_count
        )


    def test_drive_gateways(self):

        layout = self.create_layout()

        self.assertIs(
            layout.drive_gateways,
            layout.placements
        )


    def test_gateway_placements(self):

        layout = self.create_layout()

        self.assertIs(

            layout.get_gateway_placements(),

            layout.placements
        )


    def test_no_file_placements(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.get_file_placements(),
            ()
        )


    def test_zero_file_count(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.file_count,
            0
        )


    def test_zero_block_count(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.block_count,
            0
        )


    def test_layout_width(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.width,
            80.0
        )


    def test_layout_depth(self):

        layout = self.create_layout()

        self.assertEqual(
            layout.depth,
            80.0
        )


    def test_plaza_bounds(self):

        layout = self.create_layout()

        expected = EnvironmentBounds(

            minimum_x=-8.0,

            maximum_x=8.0,

            minimum_y=-8.0,

            maximum_y=8.0
        )

        self.assertEqual(
            layout.plaza_bounds,
            expected
        )


    def test_populated_layout(self):

        layout = self.create_layout()

        self.assertFalse(
            layout.is_empty
        )


    def test_empty_layout(self):

        layout = self.create_layout(

            placements=(),

            ring_radius=0.0
        )

        self.assertTrue(
            layout.is_empty
        )

        self.assertEqual(
            layout.gateway_count,
            0
        )

        self.assertEqual(
            layout.drive_gateways,
            ()
        )


    def test_placement_collection_converted_to_tuple(self):

        placements = [
            self.create_placement()
        ]

        layout = self.create_layout(
            placements=placements
        )

        self.assertIsInstance(
            layout.placements,
            tuple
        )

        placements.clear()

        self.assertEqual(
            layout.gateway_count,
            1
        )


    def test_invalid_bounds(self):

        with self.assertRaises(TypeError):

            self.create_layout(
                bounds=object()
            )


    def test_invalid_placement(self):

        with self.assertRaises(TypeError):

            self.create_layout(
                placements=(object(),)
            )


    def test_non_drive_gateways_rejected(self):

        for gateway_type in (

            GatewayType.CHILD_DIRECTORY,

            GatewayType.PARENT_DIRECTORY
        ):

            with self.subTest(
                gateway_type=gateway_type
            ):

                placement = self.create_placement(
                    gateway_type=gateway_type
                )

                with self.assertRaises(ValueError):

                    self.create_layout(
                        placements=(placement,)
                    )


    def test_invalid_plaza_radius(self):

        for radius in (

            0.0,

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        ):

            with self.subTest(radius=radius):

                with self.assertRaises(ValueError):

                    self.create_layout(
                        plaza_radius=radius
                    )


    def test_invalid_ring_radius(self):

        for radius in (

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        ):

            with self.subTest(radius=radius):

                with self.assertRaises(ValueError):

                    self.create_layout(
                        ring_radius=radius
                    )


    def test_populated_layout_requires_ring_radius(self):

        with self.assertRaises(ValueError):

            self.create_layout(
                ring_radius=0.0
            )


    def test_empty_layout_requires_zero_ring_radius(self):

        with self.assertRaises(ValueError):

            self.create_layout(

                placements=(),

                ring_radius=20.0
            )


    def test_immutable_layout(self):

        layout = self.create_layout()

        with self.assertRaises(FrozenInstanceError):

            layout.plaza_radius = 20.0


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )