import unittest

from dataclasses import FrozenInstanceError

from dataclasses import replace

from rendering.drive_hub_visual_properties import (
    DriveHubVisualProperties
)


class DriveHubVisualPropertiesTests(unittest.TestCase):

    def setUp(self):

        self.properties = DriveHubVisualProperties()


    def test_default_pathway_width(self):

        self.assertEqual(

            self.properties.pathway_width,

            4.0
        )


    def test_default_spacing_ratio(self):

        self.assertEqual(

            self.properties.pathway_spacing_ratio,

            0.8
        )


    def test_default_connection_ratio(self):

        self.assertEqual(

            self.properties.plaza_connection_ratio,

            0.9
        )


    def test_custom_pathway_width(self):

        properties = DriveHubVisualProperties(
            pathway_width=6.0
        )

        self.assertEqual(

            properties.pathway_width,

            6.0
        )


    def test_invalid_pathway_width(self):

        for value in (

            0.0,

            -1.0,

            float("nan"),

            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubVisualProperties(
                        pathway_width=value
                    )


    def test_invalid_spacing_ratio(self):

        for value in (

            0.0,

            -0.1,

            1.1,

            float("nan"),

            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubVisualProperties(
                        pathway_spacing_ratio=value
                    )


    def test_maximum_spacing_ratio(self):

        properties = DriveHubVisualProperties(
            pathway_spacing_ratio=1.0
        )

        self.assertEqual(

            properties.pathway_spacing_ratio,

            1.0
        )


    def test_invalid_connection_ratio(self):

        for value in (

            0.0,

            -0.1,

            1.0,

            1.1,

            float("nan"),

            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubVisualProperties(
                        plaza_connection_ratio=value
                    )


    def test_default_colours(self):

        for name, value in vars(
            self.properties
        ).items():

            if not name.endswith("_colour"):

                continue

            with self.subTest(name=name):

                self.assertIsInstance(
                    value,
                    tuple
                )

                self.assertEqual(
                    len(value),
                    4
                )

                for component in value:

                    self.assertGreaterEqual(
                        component,
                        0.0
                    )

                    self.assertLessEqual(
                        component,
                        1.0
                    )


    def test_custom_colour(self):

        colour = (
            1.0,
            0.5,
            0.25,
            1.0
        )

        properties = DriveHubVisualProperties(
            plot_boundary_colour=colour
        )

        self.assertEqual(

            properties.plot_boundary_colour,

            colour
        )


    def test_colour_normalised_to_tuple(self):

        colour = [
            0.1,
            0.2,
            0.3,
            1.0
        ]

        properties = DriveHubVisualProperties(
            plot_surface_colour=colour
        )

        colour[0] = 1.0

        self.assertEqual(

            properties.plot_surface_colour,

            (0.1, 0.2, 0.3, 1.0)
        )


    def test_invalid_colour_component_count(self):

        for colour in (

            (0.0, 0.0, 0.0),

            (0.0, 0.0, 0.0, 1.0, 1.0),

            ()
        ):

            with self.subTest(colour=colour):

                with self.assertRaises(ValueError):

                    DriveHubVisualProperties(
                        plot_surface_colour=colour
                    )


    def test_invalid_colour_components(self):

        for value in (

            -0.1,

            1.1,

            float("nan"),

            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubVisualProperties(

                        plot_surface_colour=(

                            value,

                            0.0,

                            0.0,

                            1.0
                        )
                    )


    def test_all_colours_are_validated(self):

        for name in vars(
            self.properties
        ):

            if not name.endswith("_colour"):

                continue

            with self.subTest(name=name):

                with self.assertRaises(ValueError):

                    replace(

                        self.properties,

                        **{
                            name: (2.0, 0.0, 0.0, 1.0)
                        }
                    )


    def test_properties_are_immutable(self):

        with self.assertRaises(FrozenInstanceError):

            self.properties.pathway_width = 8.0


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )