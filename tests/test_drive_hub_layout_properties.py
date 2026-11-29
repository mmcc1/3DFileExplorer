import math

import unittest

from dataclasses import FrozenInstanceError

from layout.drive_hub_layout_properties import (
    DriveHubLayoutProperties
)


class DriveHubLayoutPropertiesTests(unittest.TestCase):

    def test_default_properties(self):

        properties = DriveHubLayoutProperties()

        self.assertEqual(
            properties.plaza_radius,
            8.0
        )

        self.assertEqual(
            properties.side_clearance,
            2.0
        )

        self.assertEqual(
            properties.approach_clearance,
            8.0
        )

        self.assertEqual(
            properties.plot_spacing,
            4.0
        )

        self.assertEqual(
            properties.plaza_clearance,
            4.0
        )

        self.assertEqual(
            properties.perimeter_padding,
            4.0
        )

        self.assertEqual(
            properties.starting_angle,
            0.0
        )


    def test_custom_properties(self):

        properties = DriveHubLayoutProperties(

            plaza_radius=12.0,

            side_clearance=3.0,

            approach_clearance=10.0,

            plot_spacing=6.0,

            plaza_clearance=5.0,

            perimeter_padding=8.0,

            starting_angle=45.0
        )

        self.assertEqual(
            properties.plaza_radius,
            12.0
        )

        self.assertEqual(
            properties.side_clearance,
            3.0
        )

        self.assertEqual(
            properties.approach_clearance,
            10.0
        )

        self.assertEqual(
            properties.plot_spacing,
            6.0
        )

        self.assertEqual(
            properties.plaza_clearance,
            5.0
        )

        self.assertEqual(
            properties.perimeter_padding,
            8.0
        )

        self.assertEqual(
            properties.starting_angle,
            45.0
        )


    def test_default_plot_width(self):

        properties = DriveHubLayoutProperties()

        width = properties.calculate_plot_width(
            6.0
        )

        self.assertEqual(
            width,
            10.0
        )


    def test_default_plot_depth(self):

        properties = DriveHubLayoutProperties()

        depth = properties.calculate_plot_depth(
            0.8
        )

        self.assertAlmostEqual(
            depth,
            16.8
        )


    def test_custom_plot_width(self):

        properties = DriveHubLayoutProperties(
            side_clearance=4.0
        )

        width = properties.calculate_plot_width(
            8.0
        )

        self.assertEqual(
            width,
            16.0
        )


    def test_custom_plot_depth(self):

        properties = DriveHubLayoutProperties(
            approach_clearance=6.0
        )

        depth = properties.calculate_plot_depth(
            2.0
        )

        self.assertEqual(
            depth,
            14.0
        )


    def test_plot_radius(self):

        properties = DriveHubLayoutProperties()

        radius = properties.calculate_plot_radius(

            gateway_width=6.0,

            gateway_depth=0.8
        )

        expected = (

            math.sqrt(
                10.0 ** 2 + 16.8 ** 2
            )

            / 2
        )

        self.assertAlmostEqual(
            radius,
            expected
        )


    def test_invalid_positive_properties(self):

        names = (

            "plaza_radius",

            "side_clearance",

            "approach_clearance",

            "plot_spacing",

            "plaza_clearance",

            "perimeter_padding"
        )

        values = (

            0.0,

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        )

        for name in names:

            for value in values:

                with self.subTest(
                    name=name,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        DriveHubLayoutProperties(
                            **{name: value}
                        )


    def test_invalid_starting_angle(self):

        for value in (
            math.inf,
            -math.inf,
            math.nan
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubLayoutProperties(
                        starting_angle=value
                    )


    def test_negative_starting_angle(self):

        properties = DriveHubLayoutProperties(
            starting_angle=-90.0
        )

        self.assertEqual(
            properties.starting_angle,
            -90.0
        )


    def test_starting_angle_above_full_rotation(self):

        properties = DriveHubLayoutProperties(
            starting_angle=450.0
        )

        self.assertEqual(
            properties.starting_angle,
            450.0
        )


    def test_invalid_gateway_width(self):

        properties = DriveHubLayoutProperties()

        for value in (
            0.0,
            -1.0,
            math.inf,
            math.nan
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    properties.calculate_plot_width(
                        value
                    )


    def test_invalid_gateway_depth(self):

        properties = DriveHubLayoutProperties()

        for value in (
            0.0,
            -1.0,
            math.inf,
            math.nan
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    properties.calculate_plot_depth(
                        value
                    )


    def test_immutable_properties(self):

        properties = DriveHubLayoutProperties()

        with self.assertRaises(FrozenInstanceError):

            properties.plaza_radius = 20.0


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )