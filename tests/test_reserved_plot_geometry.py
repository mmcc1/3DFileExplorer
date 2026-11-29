import math

import string

import unittest

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_layout_item import GatewayLayoutItem

from layout.gateway_layout_properties import (
    GatewayLayoutProperties
)

from layout.gateway_district_planner import (
    GatewayDistrictPlanner
)

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)

from layout.oriented_rectangle import OrientedRectangle

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class ReservedPlotGeometryTests(unittest.TestCase):

    def setUp(self):

        self.district_properties = (
            GatewayLayoutProperties()
        )

        self.district_planner = GatewayDistrictPlanner(
            layout_properties=self.district_properties
        )

        self.hub_engine = DriveHubLayoutEngine()

        self.city_bounds = EnvironmentBounds(

            minimum_x=-50.0,

            maximum_x=50.0,

            minimum_y=-50.0,

            maximum_y=50.0
        )


    def create_item(
        self,
        name,
        destination,
        gateway_type,
        width=6.0,
        depth=0.8
    ):

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination,

            gateway_type=gateway_type
        )

        properties = GatewayVisualProperties(

            gateway_type=gateway_type,

            width=width,

            depth=depth
        )

        return GatewayLayoutItem(

            metadata=metadata,

            visual_properties=properties
        )


    def create_drive_items(
        self,
        count
    ):

        items = tuple(

            self.create_item(

                name=f"{letter}:",

                destination=f"{letter}:\\",

                gateway_type=GatewayType.DRIVE
            )

            for letter in string.ascii_uppercase[:count]
        )

        return items


    def assert_plot_consistent(
        self,
        placement
    ):

        plot = placement.reserved_plot

        self.assertIsInstance(

            plot,

            OrientedRectangle
        )

        self.assertEqual(

            plot.position,

            placement.position
        )

        self.assertEqual(

            plot.heading,

            placement.heading
        )

        self.assertEqual(

            plot.bounds,

            placement.reserved_bounds
        )

        self.assertGreaterEqual(

            plot.width,

            placement.visual_properties.width
        )

        self.assertGreaterEqual(

            plot.depth,

            placement.visual_properties.depth
        )


    def test_directory_planner_populates_reserved_plot(self):

        item = self.create_item(

            name="Documents",

            destination="C:\\Documents",

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        district = self.district_planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(item,)
        )

        self.assert_plot_consistent(
            district.placements[0]
        )


    def test_directory_parent_gateway_reserved_plot(self):

        item = self.create_item(

            name="C:",

            destination="C:\\",

            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        district = self.district_planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=(item,)
        )

        self.assert_plot_consistent(
            district.parent_gateway
        )


    def test_directory_uniform_plot_dimensions(self):

        items = (

            self.create_item(

                name="Small",

                destination="C:\\Small",

                gateway_type=GatewayType.CHILD_DIRECTORY
            ),

            self.create_item(

                name="Large",

                destination="C:\\Large",

                gateway_type=GatewayType.CHILD_DIRECTORY,

                width=10.0,

                depth=2.0
            )
        )

        district = self.district_planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=items
        )

        expected_width = (
            self.district_properties.calculate_plot_width(
                10.0
            )
        )

        expected_depth = (
            self.district_properties.calculate_plot_depth(
                2.0
            )
        )

        for placement in district.placements:

            plot = placement.reserved_plot

            self.assertEqual(

                plot.width,

                expected_width
            )

            self.assertEqual(

                plot.depth,

                expected_depth
            )


    def test_directory_rotated_placement(self):

        item = self.create_drive_items(1)[0]

        placement = self.district_planner.create_placement(

            item=item,

            position=(10.0, 20.0, 0.0),

            plot_width=10.0,

            plot_depth=16.8,

            heading=45.0
        )

        self.assert_plot_consistent(
            placement
        )

        self.assertEqual(

            placement.reserved_plot.heading,

            45.0
        )


    def test_hub_all_supported_drive_counts(self):

        for count in range(27):

            with self.subTest(count=count):

                items = self.create_drive_items(
                    count
                )

                layout = self.hub_engine.create_layout(
                    gateway_items=items
                )

                self.assertEqual(

                    layout.gateway_count,

                    count
                )

                for placement in layout.placements:

                    self.assert_plot_consistent(
                        placement
                    )


    def test_hub_individual_plot_dimensions(self):

        items = (

            self.create_item(

                name="C:",

                destination="C:\\",

                gateway_type=GatewayType.DRIVE
            ),

            self.create_item(

                name="D:",

                destination="D:\\",

                gateway_type=GatewayType.DRIVE,

                width=10.0,

                depth=2.0
            )
        )

        layout = self.hub_engine.create_layout(
            gateway_items=items
        )

        properties = (
            self.hub_engine.layout_properties
        )

        for placement in layout.placements:

            plot = placement.reserved_plot

            visual = placement.visual_properties

            self.assertEqual(

                plot.width,

                properties.calculate_plot_width(
                    visual.width
                )
            )

            self.assertEqual(

                plot.depth,

                properties.calculate_plot_depth(
                    visual.depth
                )
            )


    def test_hub_plots_face_navigation_origin(self):

        for count in range(1, 27):

            items = self.create_drive_items(
                count
            )

            layout = self.hub_engine.create_layout(
                gateway_items=items
            )

            origin_x, origin_y, origin_z = (
                layout.navigation_origin
            )

            for placement in layout.placements:

                plot = placement.reserved_plot

                local_x, local_y = plot.world_to_local(

                    origin_x,

                    origin_y
                )

                self.assertAlmostEqual(

                    local_x,

                    0.0
                )

                self.assertGreater(

                    local_y,

                    plot.half_depth
                )


    def test_hub_plots_clear_central_plaza(self):

        for count in range(1, 27):

            items = self.create_drive_items(
                count
            )

            layout = self.hub_engine.create_layout(
                gateway_items=items
            )

            for placement in layout.placements:

                plot = placement.reserved_plot

                local_x, local_y = plot.world_to_local(
                    0.0,
                    0.0
                )

                distance_x = max(

                    abs(local_x) - plot.half_width,

                    0.0
                )

                distance_y = max(

                    abs(local_y) - plot.half_depth,

                    0.0
                )

                distance = math.hypot(

                    distance_x,

                    distance_y
                )

                self.assertGreaterEqual(

                    distance + 1e-9,

                    layout.plaza_radius
                )


    def test_hub_plot_corners_inside_environment(self):

        for count in range(1, 27):

            items = self.create_drive_items(
                count
            )

            layout = self.hub_engine.create_layout(
                gateway_items=items
            )

            for placement in layout.placements:

                for x, y in placement.reserved_plot.corners:

                    self.assertTrue(

                        layout.bounds.contains(
                            x,
                            y
                        )
                    )


    def rectangles_are_separated(
        self,
        first,
        second
    ):

        first_cosine, first_sine = (
            first.rotation_components
        )

        second_cosine, second_sine = (
            second.rotation_components
        )

        axes = (

            (first_cosine, first_sine),

            (-first_sine, first_cosine),

            (second_cosine, second_sine),

            (-second_sine, second_cosine)
        )

        first_corners = first.corners

        second_corners = second.corners

        for axis_x, axis_y in axes:

            first_projections = tuple(

                x * axis_x + y * axis_y

                for x, y in first_corners
            )

            second_projections = tuple(

                x * axis_x + y * axis_y

                for x, y in second_corners
            )

            if (

                max(first_projections)
                < min(second_projections)

                or

                max(second_projections)
                < min(first_projections)
            ):

                return True

        return False


    def test_hub_oriented_plots_do_not_overlap(self):

        for count in range(2, 27):

            with self.subTest(count=count):

                items = self.create_drive_items(
                    count
                )

                layout = self.hub_engine.create_layout(
                    gateway_items=items
                )

                placements = layout.placements

                for index, first in enumerate(
                    placements
                ):

                    for second in placements[index + 1:]:

                        separated = (
                            self.rectangles_are_separated(

                                first.reserved_plot,

                                second.reserved_plot
                            )
                        )

                        self.assertTrue(

                            separated,

                            (
                                f"Overlapping plots: "
                                f"{first.metadata.name}, "
                                f"{second.metadata.name}"
                            )
                        )


    def test_hub_plot_geometry_is_deterministic(self):

        items = self.create_drive_items(
            13
        )

        first = self.hub_engine.create_layout(
            gateway_items=items
        )

        second = self.hub_engine.create_layout(
            gateway_items=reversed(items)
        )

        first_plots = tuple(

            placement.reserved_plot

            for placement in first.placements
        )

        second_plots = tuple(

            placement.reserved_plot

            for placement in second.placements
        )

        self.assertEqual(

            first_plots,

            second_plots
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )