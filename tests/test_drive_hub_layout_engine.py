import math

import string

import unittest

from itertools import combinations

from layout.drive_hub_layout import DriveHubLayout

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)

from layout.drive_hub_layout_properties import (
    DriveHubLayoutProperties
)

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_layout_item import GatewayLayoutItem

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DriveHubLayoutEngineTests(unittest.TestCase):

    def setUp(self):

        self.properties = DriveHubLayoutProperties()

        self.engine = DriveHubLayoutEngine(
            layout_properties=self.properties
        )

        self.tolerance = 1e-9


    def create_item(
        self,
        letter="C",
        name=None,
        gateway_type=GatewayType.DRIVE,
        visual_gateway_type=None,
        width=6.0,
        depth=0.8
    ):

        if name is None:

            name = f"{letter}:"

        if visual_gateway_type is None:

            visual_gateway_type = gateway_type

        metadata = GatewayMetadata(

            name=name,

            destination_path=f"{letter}:\\",

            gateway_type=gateway_type
        )

        visual_properties = GatewayVisualProperties(

            gateway_type=visual_gateway_type,

            width=width,

            depth=depth
        )

        return GatewayLayoutItem(

            metadata=metadata,

            visual_properties=visual_properties
        )


    def create_items(
        self,
        count
    ):

        letters = string.ascii_uppercase[:count]

        items = tuple(

            self.create_item(letter=letter)

            for letter in letters
        )

        return items


    def create_layout(
        self,
        count
    ):

        items = self.create_items(
            count
        )

        layout = self.engine.create_layout(
            gateway_items=items
        )

        return layout


    def get_plot_radius(
        self,
        placement
    ):

        visual_properties = (
            placement.visual_properties
        )

        radius = self.properties.calculate_plot_radius(

            gateway_width=visual_properties.width,

            gateway_depth=visual_properties.depth
        )

        return radius


    def test_default_layout_properties(self):

        engine = DriveHubLayoutEngine()

        self.assertIsInstance(

            engine.layout_properties,

            DriveHubLayoutProperties
        )


    def test_injected_layout_properties(self):

        self.assertIs(

            self.engine.layout_properties,

            self.properties
        )


    def test_invalid_layout_properties(self):

        with self.assertRaises(TypeError):

            DriveHubLayoutEngine(
                layout_properties=object()
            )


    def test_layout_type(self):

        layout = self.create_layout(
            count=1
        )

        self.assertIsInstance(
            layout,
            DriveHubLayout
        )


    def test_empty_layout(self):

        layout = self.create_layout(
            count=0
        )

        self.assertTrue(
            layout.is_empty
        )

        self.assertEqual(
            layout.ring_radius,
            0.0
        )

        self.assertEqual(
            layout.gateway_count,
            0
        )


    def test_empty_layout_bounds(self):

        layout = self.create_layout(
            count=0
        )

        expected = EnvironmentBounds(

            minimum_x=-12.0,

            maximum_x=12.0,

            minimum_y=-12.0,

            maximum_y=12.0
        )

        self.assertEqual(
            layout.bounds,
            expected
        )


    def test_single_gateway_position(self):

        layout = self.create_layout(
            count=1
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


    def test_single_gateway_heading(self):

        layout = self.create_layout(
            count=1
        )

        self.assertEqual(

            layout.placements[0].heading,

            180.0
        )


    def test_single_gateway_ring_radius(self):

        layout = self.create_layout(
            count=1
        )

        plot_radius = (
            self.get_plot_radius(
                layout.placements[0]
            )
        )

        expected = (

            self.properties.plaza_radius

            + self.properties.plaza_clearance

            + plot_radius
        )

        self.assertAlmostEqual(
            layout.ring_radius,
            expected
        )


    def test_two_opposing_gateways(self):

        layout = self.create_layout(
            count=2
        )

        first, second = layout.placements

        radius = layout.ring_radius

        self.assertEqual(

            first.position,

            (0.0, radius, 0.0)
        )

        self.assertEqual(

            second.position,

            (0.0, -radius, 0.0)
        )

        self.assertEqual(
            first.heading,
            180.0
        )

        self.assertEqual(
            second.heading,
            0.0
        )


    def test_four_cardinal_gateway_positions(self):

        layout = self.create_layout(
            count=4
        )

        radius = layout.ring_radius

        positions = tuple(

            placement.position

            for placement in layout.placements
        )

        expected = (

            (0.0, radius, 0.0),

            (radius, 0.0, 0.0),

            (0.0, -radius, 0.0),

            (-radius, 0.0, 0.0)
        )

        self.assertEqual(
            positions,
            expected
        )


    def test_four_cardinal_gateway_headings(self):

        layout = self.create_layout(
            count=4
        )

        headings = tuple(

            placement.heading

            for placement in layout.placements
        )

        self.assertEqual(

            headings,

            (180.0, 90.0, 0.0, 270.0)
        )


    def test_all_supported_gateway_counts(self):

        for count in range(27):

            with self.subTest(count=count):

                layout = self.create_layout(
                    count=count
                )

                self.assertEqual(
                    layout.gateway_count,
                    count
                )

                self.assertEqual(
                    layout.drive_count,
                    count
                )

                self.assertEqual(
                    layout.is_empty,
                    count == 0
                )


    def test_gateway_destinations_sorted(self):

        items = (

            self.create_item(letter="Z"),

            self.create_item(letter="C"),

            self.create_item(letter="D")
        )

        layout = self.engine.create_layout(
            gateway_items=items
        )

        destinations = tuple(

            placement.metadata.destination_path

            for placement in layout.placements
        )

        self.assertEqual(

            destinations,

            ("C:\\", "D:\\", "Z:\\")
        )


    def test_sorting_independent_of_volume_labels(self):

        items = (

            self.create_item(

                letter="D",

                name="Alpha (D:)"
            ),

            self.create_item(

                letter="C",

                name="Zulu (C:)"
            )
        )

        layout = self.engine.create_layout(
            gateway_items=items
        )

        self.assertEqual(

            layout.placements[0].metadata.destination_path,

            "C:\\"
        )


    def test_deterministic_layout(self):

        items = self.create_items(
            count=12
        )

        first = self.engine.create_layout(
            gateway_items=items
        )

        second = self.engine.create_layout(
            gateway_items=tuple(reversed(items))
        )

        self.assertEqual(
            first,
            second
        )


    def test_generator_input(self):

        items = self.create_items(
            count=5
        )

        generator = (

            item

            for item in items
        )

        layout = self.engine.create_layout(
            gateway_items=generator
        )

        self.assertEqual(
            layout.gateway_count,
            5
        )


    def test_metadata_and_visual_properties_preserved(self):

        item = self.create_item()

        layout = self.engine.create_layout(
            gateway_items=(item,)
        )

        placement = layout.placements[0]

        self.assertIs(

            placement.metadata,

            item.metadata
        )

        self.assertIs(

            placement.visual_properties,

            item.visual_properties
        )


    def test_all_gateways_on_ring(self):

        for count in range(1, 27):

            layout = self.create_layout(
                count=count
            )

            for placement in layout.placements:

                with self.subTest(

                    count=count,

                    name=placement.metadata.name
                ):

                    x, y, z = placement.position

                    distance = math.hypot(
                        x,
                        y
                    )

                    self.assertAlmostEqual(

                        distance,

                        layout.ring_radius
                    )

                    self.assertEqual(
                        z,
                        0.0
                    )


    def test_equal_angular_spacing(self):

        for count in range(2, 27):

            with self.subTest(count=count):

                layout = self.create_layout(
                    count=count
                )

                expected = (

                    360.0

                    / count
                )

                for index in range(count):

                    first = layout.placements[index]

                    second = layout.placements[
                        (index + 1) % count
                    ]

                    first_angle = math.degrees(

                        math.atan2(

                            first.position[0],

                            first.position[1]
                        )
                    )

                    second_angle = math.degrees(

                        math.atan2(

                            second.position[0],

                            second.position[1]
                        )
                    )

                    spacing = (

                        (second_angle - first_angle)

                        % 360.0
                    )

                    self.assertAlmostEqual(

                        spacing,

                        expected
                    )


    def test_all_gateways_face_navigation_origin(self):

        for count in range(1, 27):

            layout = self.create_layout(
                count=count
            )

            for placement in layout.placements:

                with self.subTest(

                    count=count,

                    name=placement.metadata.name
                ):

                    x, y, z = placement.position

                    distance = math.hypot(
                        x,
                        y
                    )

                    expected_x = (
                        -x / distance
                    )

                    expected_y = (
                        -y / distance
                    )

                    radians = math.radians(
                        placement.heading
                    )

                    forward_x = (
                        -math.sin(radians)
                    )

                    forward_y = (
                        math.cos(radians)
                    )

                    self.assertAlmostEqual(

                        forward_x,

                        expected_x
                    )

                    self.assertAlmostEqual(

                        forward_y,

                        expected_y
                    )


    def test_all_gateway_plots_remain_separated(self):

        for count in range(2, 27):

            layout = self.create_layout(
                count=count
            )

            pairs = combinations(

                layout.placements,

                2
            )

            for first, second in pairs:

                with self.subTest(

                    count=count,

                    first=first.metadata.name,

                    second=second.metadata.name
                ):

                    distance = math.dist(

                        first.position,

                        second.position
                    )

                    minimum_distance = (

                        self.get_plot_radius(first)

                        + self.get_plot_radius(second)

                        + self.properties.plot_spacing
                    )

                    self.assertGreaterEqual(

                        distance + self.tolerance,

                        minimum_distance
                    )


    def test_all_gateway_plots_clear_central_plaza(self):

        for count in range(1, 27):

            layout = self.create_layout(
                count=count
            )

            for placement in layout.placements:

                with self.subTest(

                    count=count,

                    name=placement.metadata.name
                ):

                    x, y, z = placement.position

                    centre_distance = math.hypot(
                        x,
                        y
                    )

                    nearest_plot_distance = (

                        centre_distance

                        - self.get_plot_radius(placement)
                    )

                    required_distance = (

                        layout.plaza_radius

                        + self.properties.plaza_clearance
                    )

                    self.assertGreaterEqual(

                        nearest_plot_distance
                        + self.tolerance,

                        required_distance
                    )


    def test_all_reserved_bounds_contained_in_environment(self):

        for count in range(1, 27):

            layout = self.create_layout(
                count=count
            )

            for placement in layout.placements:

                with self.subTest(

                    count=count,

                    name=placement.metadata.name
                ):

                    bounds = placement.reserved_bounds

                    self.assertTrue(

                        layout.bounds.contains(

                            bounds.minimum_x,

                            bounds.minimum_y
                        )
                    )

                    self.assertTrue(

                        layout.bounds.contains(

                            bounds.maximum_x,

                            bounds.maximum_y
                        )
                    )


    def test_all_physical_bounds_contained_in_reserved_bounds(self):

        for count in range(1, 27):

            layout = self.create_layout(
                count=count
            )

            for placement in layout.placements:

                with self.subTest(

                    count=count,

                    name=placement.metadata.name
                ):

                    physical = placement.physical_bounds

                    reserved = placement.reserved_bounds

                    self.assertTrue(

                        reserved.contains(

                            physical.minimum_x,

                            physical.minimum_y
                        )
                    )

                    self.assertTrue(

                        reserved.contains(

                            physical.maximum_x,

                            physical.maximum_y
                        )
                    )


    def test_environment_perimeter_padding(self):

        for count in range(1, 27):

            layout = self.create_layout(
                count=count
            )

            bounds = layout.bounds

            padding = (
                self.properties.perimeter_padding
            )

            for placement in layout.placements:

                with self.subTest(

                    count=count,

                    name=placement.metadata.name
                ):

                    reserved = placement.reserved_bounds

                    distances = (

                        reserved.minimum_x
                        - bounds.minimum_x,

                        bounds.maximum_x
                        - reserved.maximum_x,

                        reserved.minimum_y
                        - bounds.minimum_y,

                        bounds.maximum_y
                        - reserved.maximum_y
                    )

                    for distance in distances:

                        self.assertGreaterEqual(

                            distance + self.tolerance,

                            padding
                        )


    def test_environment_is_square(self):

        for count in range(27):

            with self.subTest(count=count):

                layout = self.create_layout(
                    count=count
                )

                self.assertEqual(

                    layout.width,

                    layout.depth
                )


    def test_environment_centred_on_navigation_origin(self):

        for count in range(27):

            with self.subTest(count=count):

                layout = self.create_layout(
                    count=count
                )

                self.assertEqual(

                    layout.bounds.centre,

                    layout.navigation_origin
                )


    def test_ring_radius_does_not_decrease(self):

        previous_radius = 0.0

        for count in range(1, 27):

            with self.subTest(count=count):

                layout = self.create_layout(
                    count=count
                )

                self.assertGreaterEqual(

                    layout.ring_radius,

                    previous_radius
                )

                previous_radius = (
                    layout.ring_radius
                )


    def test_custom_gateway_dimensions(self):

        items = (

            self.create_item(

                letter="C",

                width=6.0,

                depth=0.8
            ),

            self.create_item(

                letter="D",

                width=12.0,

                depth=3.0
            ),

            self.create_item(

                letter="E",

                width=8.0,

                depth=2.0
            )
        )

        layout = self.engine.create_layout(
            gateway_items=items
        )

        for first, second in combinations(
            layout.placements,
            2
        ):

            distance = math.dist(

                first.position,

                second.position
            )

            required = (

                self.get_plot_radius(first)

                + self.get_plot_radius(second)

                + self.properties.plot_spacing
            )

            self.assertGreaterEqual(

                distance + self.tolerance,

                required
            )


    def test_larger_gateways_increase_ring_radius(self):

        standard = self.create_layout(
            count=6
        )

        items = tuple(

            self.create_item(

                letter=letter,

                width=20.0,

                depth=5.0
            )

            for letter in "ABCDEF"
        )

        larger = self.engine.create_layout(
            gateway_items=items
        )

        self.assertGreater(

            larger.ring_radius,

            standard.ring_radius
        )


    def test_custom_plaza_radius(self):

        properties = DriveHubLayoutProperties(
            plaza_radius=30.0
        )

        engine = DriveHubLayoutEngine(
            layout_properties=properties
        )

        layout = engine.create_layout(
            gateway_items=self.create_items(1)
        )

        standard = self.create_layout(
            count=1
        )

        self.assertEqual(
            layout.plaza_radius,
            30.0
        )

        self.assertGreater(

            layout.ring_radius,

            standard.ring_radius
        )


    def test_custom_plot_spacing(self):

        properties = DriveHubLayoutProperties(
            plot_spacing=20.0
        )

        engine = DriveHubLayoutEngine(
            layout_properties=properties
        )

        layout = engine.create_layout(
            gateway_items=self.create_items(12)
        )

        standard = self.create_layout(
            count=12
        )

        self.assertGreater(

            layout.ring_radius,

            standard.ring_radius
        )


    def test_custom_starting_angle(self):

        properties = DriveHubLayoutProperties(
            starting_angle=90.0
        )

        engine = DriveHubLayoutEngine(
            layout_properties=properties
        )

        layout = engine.create_layout(
            gateway_items=self.create_items(1)
        )

        placement = layout.placements[0]

        self.assertEqual(

            placement.position,

            (
                layout.ring_radius,
                0.0,
                0.0
            )
        )

        self.assertEqual(
            placement.heading,
            90.0
        )


    def test_negative_starting_angle(self):

        properties = DriveHubLayoutProperties(
            starting_angle=-90.0
        )

        engine = DriveHubLayoutEngine(
            layout_properties=properties
        )

        layout = engine.create_layout(
            gateway_items=self.create_items(1)
        )

        placement = layout.placements[0]

        self.assertEqual(

            placement.position,

            (
                -layout.ring_radius,
                0.0,
                0.0
            )
        )

        self.assertEqual(
            placement.heading,
            270.0
        )


    def test_starting_angle_above_full_rotation(self):

        properties = DriveHubLayoutProperties(
            starting_angle=450.0
        )

        engine = DriveHubLayoutEngine(
            layout_properties=properties
        )

        layout = engine.create_layout(
            gateway_items=self.create_items(1)
        )

        placement = layout.placements[0]

        self.assertEqual(

            placement.position,

            (
                layout.ring_radius,
                0.0,
                0.0
            )
        )

        self.assertEqual(
            placement.heading,
            90.0
        )


    def test_invalid_gateway_item(self):

        with self.assertRaises(TypeError):

            self.engine.create_layout(
                gateway_items=(object(),)
            )


    def test_non_drive_gateway_metadata_rejected(self):

        item = self.create_item(
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        with self.assertRaises(ValueError):

            self.engine.create_layout(
                gateway_items=(item,)
            )


    def test_non_drive_gateway_visual_properties_rejected(self):

        item = self.create_item(
            visual_gateway_type=GatewayType.PARENT_DIRECTORY
        )

        with self.assertRaises(ValueError):

            self.engine.create_layout(
                gateway_items=(item,)
            )


    def test_duplicate_destination_rejected(self):

        items = (

            self.create_item(letter="C"),

            self.create_item(letter="C")
        )

        with self.assertRaises(ValueError):

            self.engine.create_layout(
                gateway_items=items
            )


    def test_duplicate_destination_case_insensitive(self):

        items = (

            self.create_item(letter="C"),

            self.create_item(letter="c")
        )

        with self.assertRaises(ValueError):

            self.engine.create_layout(
                gateway_items=items
            )


    def test_more_than_26_gateways_rejected(self):

        items = self.create_items(
            count=26
        )

        items += (

            self.create_item(letter="AA"),

        )

        with self.assertRaises(ValueError):

            self.engine.create_layout(
                gateway_items=items
            )


    def test_invalid_ring_gateway_count(self):

        values = (

            -1,

            27,

            True,

            1.5
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.engine.calculate_ring_radius(

                        gateway_count=value,

                        maximum_plot_radius=10.0
                    )


    def test_invalid_maximum_plot_radius(self):

        values = (

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.engine.calculate_ring_radius(

                        gateway_count=1,

                        maximum_plot_radius=value
                    )


    def test_zero_plot_radius_rejected_for_populated_hub(self):

        with self.assertRaises(ValueError):

            self.engine.calculate_ring_radius(

                gateway_count=1,

                maximum_plot_radius=0.0
            )


    def test_zero_gateway_ring_radius(self):

        radius = self.engine.calculate_ring_radius(

            gateway_count=0,

            maximum_plot_radius=0.0
        )

        self.assertEqual(
            radius,
            0.0
        )


    def test_ring_radius_satisfies_separation_formula(self):

        count = 26

        plot_radius = 10.0

        radius = self.engine.calculate_ring_radius(

            gateway_count=count,

            maximum_plot_radius=plot_radius
        )

        centre_separation = (

            2 * radius

            * math.sin(math.pi / count)
        )

        required = (

            2 * plot_radius

            + self.properties.plot_spacing
        )

        self.assertAlmostEqual(

            centre_separation,

            required
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )