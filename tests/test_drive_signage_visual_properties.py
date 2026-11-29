import unittest

from dataclasses import FrozenInstanceError

from rendering.drive_signage_visual_properties import (
    DriveSignageVisualProperties
)


class DriveSignageVisualPropertiesTests(unittest.TestCase):

    def setUp(self):

        self.properties = (
            DriveSignageVisualProperties()
        )


    def test_default_thresholds(self):

        self.assertEqual(

            self.properties.high_utilisation_threshold,

            80.0
        )

        self.assertEqual(

            self.properties.critical_utilisation_threshold,

            95.0
        )


    def test_default_colours(self):

        self.assertEqual(

            self.properties.normal_utilisation_colour,

            (34, 184, 207)
        )

        self.assertEqual(

            self.properties.high_utilisation_colour,

            (234, 179, 8)
        )

        self.assertEqual(

            self.properties.critical_utilisation_colour,

            (239, 68, 68)
        )

        self.assertEqual(

            self.properties.utilisation_background_colour,

            (48, 40, 61)
        )


    def test_normal_utilisation_colour(self):

        for percentage in (

            0.0,

            50.0,

            79.999
        ):

            with self.subTest(percentage=percentage):

                self.assertEqual(

                    self.properties.get_utilisation_colour(
                        percentage
                    ),

                    self.properties.normal_utilisation_colour
                )


    def test_high_utilisation_colour(self):

        for percentage in (

            80.0,

            90.0,

            94.999
        ):

            with self.subTest(percentage=percentage):

                self.assertEqual(

                    self.properties.get_utilisation_colour(
                        percentage
                    ),

                    self.properties.high_utilisation_colour
                )


    def test_critical_utilisation_colour(self):

        for percentage in (

            95.0,

            99.0,

            100.0
        ):

            with self.subTest(percentage=percentage):

                self.assertEqual(

                    self.properties.get_utilisation_colour(
                        percentage
                    ),

                    self.properties.critical_utilisation_colour
                )


    def test_custom_thresholds(self):

        properties = DriveSignageVisualProperties(

            high_utilisation_threshold=60.0,

            critical_utilisation_threshold=90.0
        )

        self.assertEqual(

            properties.get_utilisation_colour(59.0),

            properties.normal_utilisation_colour
        )

        self.assertEqual(

            properties.get_utilisation_colour(60.0),

            properties.high_utilisation_colour
        )

        self.assertEqual(

            properties.get_utilisation_colour(90.0),

            properties.critical_utilisation_colour
        )


    def test_custom_colours(self):

        properties = DriveSignageVisualProperties(

            normal_utilisation_colour=(1, 2, 3),

            high_utilisation_colour=(4, 5, 6),

            critical_utilisation_colour=(7, 8, 9)
        )

        self.assertEqual(

            properties.get_utilisation_colour(50.0),

            (1, 2, 3)
        )

        self.assertEqual(

            properties.get_utilisation_colour(85.0),

            (4, 5, 6)
        )

        self.assertEqual(

            properties.get_utilisation_colour(99.0),

            (7, 8, 9)
        )


    def test_equal_thresholds_rejected(self):

        with self.assertRaises(ValueError):

            DriveSignageVisualProperties(

                high_utilisation_threshold=90.0,

                critical_utilisation_threshold=90.0
            )


    def test_reversed_thresholds_rejected(self):

        with self.assertRaises(ValueError):

            DriveSignageVisualProperties(

                high_utilisation_threshold=95.0,

                critical_utilisation_threshold=80.0
            )


    def test_invalid_threshold_values(self):

        names = (

            "high_utilisation_threshold",

            "critical_utilisation_threshold"
        )

        values = (

            -1.0,

            101.0,

            float("nan"),

            float("inf"),

            float("-inf"),

            True,

            None,

            "80"
        )

        for name in names:

            for value in values:

                with self.subTest(
                    name=name,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        DriveSignageVisualProperties(
                            **{name: value}
                        )


    def test_invalid_utilisation_percentage(self):

        for percentage in (

            -1.0,

            101.0,

            float("nan"),

            float("inf"),

            True,

            None,

            "50"
        ):

            with self.subTest(percentage=percentage):

                with self.assertRaises(ValueError):

                    self.properties.get_utilisation_colour(
                        percentage
                    )


    def test_invalid_colour_components(self):

        names = (

            "normal_utilisation_colour",

            "high_utilisation_colour",

            "critical_utilisation_colour",

            "utilisation_background_colour"
        )

        values = (

            (0, 0),

            (0, 0, 0, 0),

            (-1, 0, 0),

            (256, 0, 0),

            (0.5, 0, 0),

            (True, 0, 0),

            ("0", 0, 0)
        )

        for name in names:

            for value in values:

                with self.subTest(
                    name=name,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        DriveSignageVisualProperties(
                            **{name: value}
                        )


    def test_colour_normalised_to_tuple(self):

        colour = [10, 20, 30]

        properties = DriveSignageVisualProperties(

            normal_utilisation_colour=colour
        )

        colour[0] = 255

        self.assertEqual(

            properties.normal_utilisation_colour,

            (10, 20, 30)
        )


    def test_immutable_properties(self):

        with self.assertRaises(FrozenInstanceError):

            self.properties.high_utilisation_threshold = 50.0


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )