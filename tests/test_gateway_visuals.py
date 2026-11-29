import unittest

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import GatewayVisualProperties


class GatewayVisualTests(unittest.TestCase):

    def setUp(self):

        self.properties = GatewayVisualProperties(
            gateway_type=GatewayType.CHILD_DIRECTORY
        )


    def test_default_entrance_width(self):

        self.assertAlmostEqual(
            self.properties.entrance_width,
            4.8
        )


    def test_default_entrance_height(self):

        self.assertAlmostEqual(
            self.properties.entrance_height,
            5.2
        )


    def test_pillar_offset(self):

        self.assertAlmostEqual(
            self.properties.pillar_offset,
            2.7
        )


    def test_pillar_dimensions(self):

        width, depth, height = (
            self.properties.pillar_dimensions
        )

        self.assertAlmostEqual(
            width,
            0.6
        )

        self.assertAlmostEqual(
            depth,
            0.8
        )

        self.assertAlmostEqual(
            height,
            5.2
        )


    def test_header_dimensions(self):

        self.assertEqual(
            self.properties.header_dimensions,
            (6.0, 0.8, 1.3)
        )


    def test_navigation_category_colours_are_unique(self):

        gateway_types = (

            GatewayType.CHILD_DIRECTORY,

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE
        )

        colours = []

        for gateway_type in gateway_types:

            properties = GatewayVisualProperties(
                gateway_type=gateway_type
            )

            colours.append(
                properties.colour
            )

        self.assertEqual(

            len(colours),

            len(set(colours))
        )


    def test_all_gateway_types_have_valid_colours(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                properties = GatewayVisualProperties(
                    gateway_type=gateway_type
                )

                colour = properties.colour

                self.assertEqual(
                    len(colour),
                    4
                )

                for component in colour:

                    self.assertGreaterEqual(
                        component,
                        0.0
                    )

                    self.assertLessEqual(
                        component,
                        1.0
                    )

                self.assertEqual(
                    colour[3],
                    1.0
                )


    def test_child_directory_colour(self):

        properties = GatewayVisualProperties(
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(

            properties.colour,

            (0.0, 0.9, 1.0, 1.0)
        )


    def test_parent_directory_colour(self):

        properties = GatewayVisualProperties(
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.assertEqual(

            properties.colour,

            (1.0, 0.7, 0.0, 1.0)
        )


    def test_drive_colour(self):

        properties = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE
        )

        self.assertEqual(

            properties.colour,

            (0.7, 0.4, 1.0, 1.0)
        )


    def test_drive_hub_shares_drive_colour(self):

        drive = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE
        )

        drive_hub = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            drive_hub.colour,

            drive.colour
        )


    def test_drive_hub_geometry_matches_drive_geometry(self):

        drive = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE
        )

        drive_hub = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE_HUB
        )

        properties = (

            "width",

            "height",

            "depth",

            "pillar_width",

            "header_height",

            "entrance_width",

            "entrance_height",

            "pillar_offset",

            "pillar_dimensions",

            "header_dimensions",

            "surface_brightness",

            "edge_thickness"
        )

        for name in properties:

            with self.subTest(property=name):

                self.assertEqual(

                    getattr(drive_hub, name),

                    getattr(drive, name)
                )


    def test_invalid_gateway_type(self):

        with self.assertRaises(ValueError):

            GatewayVisualProperties(
                gateway_type="invalid"
            )


    def test_invalid_dimensions(self):

        with self.assertRaises(ValueError):

            GatewayVisualProperties(
                gateway_type=GatewayType.CHILD_DIRECTORY,
                width=0
            )


    def test_invalid_pillar_width(self):

        with self.assertRaises(ValueError):

            GatewayVisualProperties(
                gateway_type=GatewayType.CHILD_DIRECTORY,
                pillar_width=3.0
            )


    def test_invalid_header_height(self):

        with self.assertRaises(ValueError):

            GatewayVisualProperties(
                gateway_type=GatewayType.CHILD_DIRECTORY,
                header_height=6.5
            )


    def test_invalid_surface_brightness(self):

        with self.assertRaises(ValueError):

            GatewayVisualProperties(
                gateway_type=GatewayType.CHILD_DIRECTORY,
                surface_brightness=1.5
            )


    def test_invalid_edge_thickness(self):

        with self.assertRaises(ValueError):

            GatewayVisualProperties(
                gateway_type=GatewayType.CHILD_DIRECTORY,
                edge_thickness=0
            )


    def test_custom_dimensions(self):

        properties = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE,
            width=8.0,
            height=9.0,
            depth=1.0,
            pillar_width=1.0,
            header_height=2.0
        )

        self.assertAlmostEqual(
            properties.entrance_width,
            6.0
        )

        self.assertAlmostEqual(
            properties.entrance_height,
            7.0
        )

        self.assertAlmostEqual(
            properties.pillar_offset,
            3.5
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )