import math

import unittest

from dataclasses import replace

from layout.city_layout import CityLayout

from layout.environment_bounds import EnvironmentBounds

from layout.environment_layout import EnvironmentLayout

from layout.gateway_district_planner import GatewayDistrictPlanner

from layout.gateway_layout_item import GatewayLayoutItem

from layout.gateway_layout_properties import GatewayLayoutProperties

from models.gateway_arrival import GatewayArrival

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from navigation.gateway_arrival_resolver import GatewayArrivalResolver

from spatial.gateway_visual_properties import GatewayVisualProperties

from layout.drive_hub_layout_engine import DriveHubLayoutEngine

from layout.oriented_rectangle import OrientedRectangle

from models.environment_location import EnvironmentLocation


class GatewayArrivalResolverTests(unittest.TestCase):

    def setUp(self):

        self.resolver = GatewayArrivalResolver()

        self.layout_properties = GatewayLayoutProperties()

        self.district_planner = GatewayDistrictPlanner(
            layout_properties=self.layout_properties
        )

        self.city_bounds = EnvironmentBounds(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-52.0,
            maximum_y=52.0
        )

        self.city = CityLayout(
            blocks=(),
            streets=(),
            bounds=self.city_bounds,
            ring_count=1
        )


    def create_gateway_item(
        self,
        name,
        destination_path,
        gateway_type
    ):

        metadata = GatewayMetadata(
            name=name,
            destination_path=destination_path,
            gateway_type=gateway_type
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=gateway_type
        )

        item = GatewayLayoutItem(
            metadata=metadata,
            visual_properties=visual_properties
        )

        return item


    def create_parent_item(
        self,
        destination_path=r"C:\Projects"
    ):

        return self.create_gateway_item(
            name="Projects",
            destination_path=destination_path,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )


    def create_child_item(
        self,
        name="Application",
        destination_path=r"C:\Projects\Application"
    ):

        return self.create_gateway_item(
            name=name,
            destination_path=destination_path,
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

    
    def create_drive_hub_item(self):

        return self.create_gateway_item(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )


    def create_drive_item(
        self,
        letter
    ):

        return self.create_gateway_item(

            name=f"{letter}:",

            destination_path=f"{letter}:\\",

            gateway_type=GatewayType.DRIVE
        )


    def create_drive_hub_layout(
        self,
        *letters
    ):

        engine = DriveHubLayoutEngine()

        gateway_items = tuple(

            self.create_drive_item(letter)

            for letter in letters
        )

        layout = engine.create_layout(

            gateway_items=gateway_items
        )

        return layout


    def resolve_drive_hub_arrival(
        self,
        layout,
        previous_directory_path="C:\\"
    ):

        previous_location = EnvironmentLocation.directory(
            previous_directory_path
        )

        arrival = self.resolver.resolve_location(

            previous_location=previous_location,

            destination_layout=layout,

            departure_gateway_type=GatewayType.DRIVE_HUB
        )

        return arrival


    def resolve_drive_root_arrival(
        self,
        layout
    ):

        arrival = self.resolver.resolve_location(

            previous_location=EnvironmentLocation.drive_hub(),

            destination_layout=layout,

            departure_gateway_type=GatewayType.DRIVE
        )

        return arrival


    def create_layout(
        self,
        *gateway_items
    ):

        district = self.district_planner.create_district(
            city_bounds=self.city_bounds,
            gateway_items=gateway_items
        )

        bounds = self.city_bounds

        if district is not None:

            bounds = EnvironmentBounds(
                minimum_x=min(
                    self.city_bounds.minimum_x,
                    district.bounds.minimum_x
                ),
                maximum_x=max(
                    self.city_bounds.maximum_x,
                    district.bounds.maximum_x
                ),
                minimum_y=min(
                    self.city_bounds.minimum_y,
                    district.bounds.minimum_y
                ),
                maximum_y=max(
                    self.city_bounds.maximum_y,
                    district.bounds.maximum_y
                )
            )

        layout = EnvironmentLayout(
            city=self.city,
            gateway_district=district,
            bounds=bounds
        )

        return layout


    def replace_gateway(
        self,
        layout,
        gateway
    ):

        district = replace(
            layout.gateway_district,
            placements=(gateway,)
        )

        layout = replace(
            layout,
            gateway_district=district
        )

        return layout


    def resolve_parent_arrival(
        self,
        layout
    ):

        return self.resolver.resolve(
            previous_directory_path=r"C:\Projects",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )


    def assert_position(
        self,
        arrival,
        x,
        y,
        z
    ):

        self.assertAlmostEqual(
            arrival.position[0],
            x,
            places=6
        )

        self.assertAlmostEqual(
            arrival.position[1],
            y,
            places=6
        )

        self.assertAlmostEqual(
            arrival.position[2],
            z,
            places=6
        )


    def assert_fallback(
        self,
        arrival
    ):

        self.assertTrue(
            arrival.is_fallback
        )

        self.assertFalse(
            arrival.has_reciprocal_gateway
        )

        self.assertIsNone(
            arrival.reciprocal_gateway
        )

        self.assert_position(
            arrival,
            0.0,
            0.0,
            self.resolver.arrival_height
        )


    def test_default_properties(self):

        self.assertEqual(
            self.resolver.arrival_clearance,
            3.0
        )

        self.assertEqual(
            self.resolver.minimum_clearance,
            0.5
        )

        self.assertEqual(
            self.resolver.arrival_height,
            1.7
        )


    def test_custom_properties(self):

        resolver = GatewayArrivalResolver(
            arrival_clearance=5.0,
            minimum_clearance=1.0,
            arrival_height=2.0
        )

        self.assertEqual(
            resolver.arrival_clearance,
            5.0
        )

        self.assertEqual(
            resolver.minimum_clearance,
            1.0
        )

        self.assertEqual(
            resolver.arrival_height,
            2.0
        )


    def test_invalid_arrival_clearance(self):

        for value in (
            0.0,
            -1.0,
            float("nan"),
            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    GatewayArrivalResolver(
                        arrival_clearance=value
                    )


    def test_invalid_minimum_clearance(self):

        for value in (
            0.0,
            -1.0,
            float("nan"),
            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    GatewayArrivalResolver(
                        minimum_clearance=value
                    )


    def test_invalid_arrival_height(self):

        for value in (
            0.0,
            -1.0,
            float("nan"),
            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    GatewayArrivalResolver(
                        arrival_height=value
                    )


    def test_minimum_clearance_exceeds_preferred_clearance(self):

        with self.assertRaises(ValueError):

            GatewayArrivalResolver(
                arrival_clearance=2.0,
                minimum_clearance=3.0
            )


    def test_child_transition_selects_parent_gateway(self):

        layout = self.create_layout(
            self.create_parent_item(),
            self.create_child_item()
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertIsInstance(
            arrival,
            GatewayArrival
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertIs(
            arrival.reciprocal_gateway,
            layout.gateway_district.parent_gateway
        )


    def test_parent_transition_selects_correct_child_gateway(self):

        layout = self.create_layout(

            self.create_child_item(
                name="Application",
                destination_path=r"C:\Projects\Application"
            ),

            self.create_child_item(
                name="Documentation",
                destination_path=r"C:\Projects\Documentation"
            ),

            self.create_child_item(
                name="Tests",
                destination_path=r"C:\Projects\Tests"
            )
        )

        arrival = self.resolver.resolve(
            previous_directory_path=r"C:\Projects\Documentation",
            destination_layout=layout,
            departure_gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertEqual(
            arrival.reciprocal_gateway.metadata.name,
            "Documentation"
        )


    def test_path_matching_is_case_insensitive(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolver.resolve(
            previous_directory_path=r"c:\PROJECTS",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )


    def test_path_matching_accepts_forward_slashes(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolver.resolve(
            previous_directory_path="C:/Projects",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )


    def test_path_matching_accepts_trailing_separator(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolver.resolve(
            previous_directory_path="C:\\Projects\\",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )


    def test_path_matching_normalises_dot_segments(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolver.resolve(
            previous_directory_path=r"C:\Projects\Temporary\..\.",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )


    def test_unc_path_matching(self):

        layout = self.create_layout(
            self.create_parent_item(
                destination_path=r"\\Server\Share\Projects"
            )
        )

        arrival = self.resolver.resolve(
            previous_directory_path=r"\\server\share\PROJECTS",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )


    def test_root_path_matching(self):

        layout = self.create_layout(
            self.create_parent_item(
                destination_path="C:\\"
            )
        )

        arrival = self.resolver.resolve(
            previous_directory_path="c:/",
            destination_layout=layout,
            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertFalse(
            arrival.is_fallback
        )


    def test_gateway_type_must_match(self):

        layout = self.create_layout(
            self.create_child_item(
                destination_path=r"C:\Projects"
            )
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_gateway_path_must_match(self):

        layout = self.create_layout(
            self.create_parent_item(
                destination_path=r"C:\Other"
            )
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_partial_path_match_is_rejected(self):

        layout = self.create_layout(
            self.create_parent_item(
                destination_path=r"C:\Projects2"
            )
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_missing_gateway_district(self):

        layout = self.create_layout()

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_drive_transition_uses_fallback(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolver.resolve(
            previous_directory_path=r"C:\Projects",
            destination_layout=layout,
            departure_gateway_type=GatewayType.DRIVE
        )

        self.assert_fallback(
            arrival
        )


    def test_default_arrival_position(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_position(
            arrival,
            x,
            y + 3.4,
            z + 1.7
        )


    def test_default_arrival_orientation(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertEqual(
            arrival.orientation,
            (0.0, 0.0, 0.0)
        )


    def test_arrival_outside_gateway_structure(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        arrival = self.resolve_parent_arrival(
            layout
        )

        x, y, _ = arrival.position

        self.assertFalse(
            gateway.physical_bounds.contains(
                x,
                y
            )
        )


    def test_arrival_inside_reserved_bounds(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        arrival = self.resolve_parent_arrival(
            layout
        )

        x, y, _ = arrival.position

        self.assertTrue(
            gateway.reserved_bounds.contains(
                x,
                y
            )
        )


    def test_arrival_inside_environment_bounds(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        x, y, _ = arrival.position

        self.assertTrue(
            layout.bounds.contains(
                x,
                y
            )
        )


    def test_custom_arrival_clearance(self):

        self.resolver = GatewayArrivalResolver(
            arrival_clearance=5.0
        )

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_position(
            arrival,
            x,
            y + 5.4,
            z + 1.7
        )


    def test_custom_arrival_height(self):

        self.resolver = GatewayArrivalResolver(
            arrival_height=2.5
        )

        layout = self.create_layout(
            self.create_parent_item()
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertAlmostEqual(
            arrival.position[2],
            2.5
        )


    def test_gateway_depth_affects_arrival_offset(self):

        item = self.create_parent_item()

        visual_properties = replace(
            item.visual_properties,
            depth=2.0
        )

        item = replace(
            item,
            visual_properties=visual_properties
        )

        layout = self.create_layout(
            item
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_position(
            arrival,
            x,
            y + 4.0,
            z + 1.7
        )


    def test_clearance_reduced_to_fit_reserved_bounds(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            reserved_bounds=EnvironmentBounds(

                minimum_x=x - 5.0,

                maximum_x=x + 5.0,

                minimum_y=y - 2.4,

                maximum_y=y + 2.4
            )
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assert_position(
            arrival,
            x,
            y + 2.4,
            z + 1.7
        )


    def test_minimum_clearance_is_accepted(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            reserved_bounds=EnvironmentBounds(

                minimum_x=x - 5.0,

                maximum_x=x + 5.0,

                minimum_y=y - 0.9,

                maximum_y=y + 0.9
            )
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assert_position(
            arrival,
            x,
            y + 0.9,
            z + 1.7
        )


    def test_opposite_side_used_when_preferred_side_unavailable(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            reserved_bounds=EnvironmentBounds(

                minimum_x=x - 5.0,

                maximum_x=x + 5.0,

                minimum_y=y - 8.4,

                maximum_y=y + 0.6
            )
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assert_position(
            arrival,
            x,
            y - 3.4,
            z + 1.7
        )

        self.assertEqual(
            arrival.orientation,
            (-180.0, 0.0, 0.0)
        )


    def test_insufficient_clearance_on_both_sides(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, _ = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            reserved_bounds=EnvironmentBounds(

                minimum_x=x - 5.0,

                maximum_x=x + 5.0,

                minimum_y=y - 0.6,

                maximum_y=y + 0.6
            )
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_rotated_gateway_ninety_degrees(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            heading=90.0
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_position(
            arrival,
            x - 3.4,
            y,
            z + 1.7
        )

        self.assertEqual(
            arrival.orientation,
            (90.0, 0.0, 0.0)
        )


    def test_rotated_gateway_negative_ninety_degrees(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            heading=-90.0
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_position(
            arrival,
            x + 3.4,
            y,
            z + 1.7
        )

        self.assertEqual(
            arrival.orientation,
            (-90.0, 0.0, 0.0)
        )


    def test_rotated_gateway_one_hundred_eighty_degrees(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            heading=180.0
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_position(
            arrival,
            x,
            y + 3.4,
            z + 1.7
        )

        self.assertEqual(
            arrival.orientation,
            (0.0, 0.0, 0.0)
        )


    def test_rotated_gateway_forty_five_degrees(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        gateway = replace(

            gateway,

            reserved_plot=None,

            heading=45.0
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        component = (
            3.4 / math.sqrt(2.0)
        )

        self.assert_position(
            arrival,
            x - component,
            y + component,
            z + 1.7
        )

        self.assertEqual(
            arrival.orientation,
            (45.0, 0.0, 0.0)
        )


    def test_gateway_heading_normalised(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        gateway = replace(
            gateway,
            heading=360.0
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertEqual(
            arrival.orientation,
            (0.0, 0.0, 0.0)
        )


    def test_arrival_faces_away_from_gateway(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        arrival = self.resolve_parent_arrival(
            layout
        )

        gateway_x, gateway_y, _ = gateway.position

        arrival_x, arrival_y, _ = arrival.position

        direction_x = (
            arrival_x - gateway_x
        )

        direction_y = (
            arrival_y - gateway_y
        )

        forward_x, forward_y = (
            self.resolver.calculate_forward_direction(
                arrival.orientation[0]
            )
        )

        alignment = (

            direction_x * forward_x

            +

            direction_y * forward_y
        )

        self.assertGreater(
            alignment,
            0.0
        )


    def test_fallback_orientation(self):

        layout = self.create_layout()

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertEqual(
            arrival.orientation,
            (0.0, 0.0, 0.0)
        )


    def test_fallback_respects_navigation_origin(self):

        layout = self.create_layout()

        city = replace(
            layout.city,
            navigation_origin=(5.0, 10.0, 0.0)
        )

        layout = replace(
            layout,
            city=city
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertTrue(
            arrival.is_fallback
        )

        self.assert_position(
            arrival,
            5.0,
            10.0,
            1.7
        )


    def test_invalid_previous_directory_path(self):

        layout = self.create_layout()

        for path in (
            None,
            "",
            "   ",
            123
        ):

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    self.resolver.resolve(
                        previous_directory_path=path,
                        destination_layout=layout,
                        departure_gateway_type=GatewayType.CHILD_DIRECTORY
                    )


    def test_invalid_destination_layout(self):

        with self.assertRaises(TypeError):

            self.resolver.resolve(
                previous_directory_path=r"C:\Projects",
                destination_layout=None,
                departure_gateway_type=GatewayType.CHILD_DIRECTORY
            )


    def test_invalid_departure_gateway_type(self):

        layout = self.create_layout()

        with self.assertRaises(ValueError):

            self.resolver.resolve(
                previous_directory_path=r"C:\Projects",
                destination_layout=layout,
                departure_gateway_type="invalid"
            )


    def test_available_distance_positive_y(self):

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=0.0,
            y=10.0,
            direction_x=0.0,
            direction_y=1.0
        )

        self.assertAlmostEqual(
            distance,
            42.0
        )


    def test_available_distance_negative_y(self):

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=0.0,
            y=10.0,
            direction_x=0.0,
            direction_y=-1.0
        )

        self.assertAlmostEqual(
            distance,
            62.0
        )


    def test_available_distance_positive_x(self):

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=10.0,
            y=0.0,
            direction_x=1.0,
            direction_y=0.0
        )

        self.assertAlmostEqual(
            distance,
            42.0
        )


    def test_available_distance_negative_x(self):

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=10.0,
            y=0.0,
            direction_x=-1.0,
            direction_y=0.0
        )

        self.assertAlmostEqual(
            distance,
            62.0
        )


    def test_available_distance_diagonal(self):

        component = (
            1.0 / math.sqrt(2.0)
        )

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=0.0,
            y=0.0,
            direction_x=component,
            direction_y=component
        )

        self.assertAlmostEqual(
            distance,
            52.0 * math.sqrt(2.0)
        )


    def test_available_distance_uses_nearest_boundary(self):

        component = (
            1.0 / math.sqrt(2.0)
        )

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=40.0,
            y=0.0,
            direction_x=component,
            direction_y=component
        )

        self.assertAlmostEqual(
            distance,
            12.0 * math.sqrt(2.0)
        )


    def test_available_distance_outside_bounds(self):

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=100.0,
            y=0.0,
            direction_x=1.0,
            direction_y=0.0
        )

        self.assertEqual(
            distance,
            0.0
        )


    def test_available_distance_zero_direction(self):

        distance = self.resolver.calculate_available_distance(
            bounds=self.city_bounds,
            x=0.0,
            y=0.0,
            direction_x=0.0,
            direction_y=0.0
        )

        self.assertEqual(
            distance,
            0.0
        )


    def test_arrival_respects_environment_boundary(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        layout = replace(
            layout,
            bounds=EnvironmentBounds(
                minimum_x=x - 10.0,
                maximum_x=x + 10.0,
                minimum_y=y - 10.0,
                maximum_y=y + 2.0
            )
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assert_position(
            arrival,
            x,
            y + 2.0,
            z + 1.7
        )


    def test_non_finite_gateway_heading_uses_fallback(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        gateway = layout.gateway_district.parent_gateway

        gateway = replace(

            gateway,

            reserved_plot=None,

            heading=float("nan")
        )

        layout = self.replace_gateway(
            layout,
            gateway
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_repeated_resolution_is_deterministic(self):

        layout = self.create_layout(
            self.create_parent_item()
        )

        first = self.resolve_parent_arrival(
            layout
        )

        second = self.resolve_parent_arrival(
            layout
        )

        self.assertEqual(
            first,
            second
        )


    def test_all_reciprocal_gateway_types(self):

        pairs = (

            (
                GatewayType.CHILD_DIRECTORY,
                GatewayType.PARENT_DIRECTORY
            ),

            (
                GatewayType.PARENT_DIRECTORY,
                GatewayType.CHILD_DIRECTORY
            ),

            (
                GatewayType.DRIVE,
                GatewayType.DRIVE_HUB
            ),

            (
                GatewayType.DRIVE_HUB,
                GatewayType.DRIVE
            )
        )

        for departure_type, expected_type in pairs:

            with self.subTest(
                departure_type=departure_type
            ):

                self.assertEqual(

                    self.resolver.get_reciprocal_gateway_type(
                        departure_type
                    ),

                    expected_type
                )


    def test_location_based_child_transition(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        arrival = self.resolver.resolve_location(

            previous_location=EnvironmentLocation.directory(
                r"C:\Projects"
            ),

            destination_layout=layout,

            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertIs(

            arrival.reciprocal_gateway,

            layout.gateway_district.parent_gateway
        )


    def test_location_based_parent_transition(self):

        layout = self.create_layout(

            self.create_child_item()
        )

        arrival = self.resolver.resolve_location(

            previous_location=EnvironmentLocation.directory(
                r"C:\Projects\Application"
            ),

            destination_layout=layout,

            departure_gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.assertIs(

            arrival.reciprocal_gateway,

            layout.gateway_district.child_gateways[0]
        )


    def test_drive_transition_selects_drive_hub_gateway(self):

        layout = self.create_layout(

            self.create_drive_hub_item(),

            self.create_child_item()
        )

        arrival = self.resolve_drive_root_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertIs(

            arrival.reciprocal_gateway,

            layout.gateway_district.drive_hub_gateway
        )


    def test_drive_hub_transition_selects_correct_drive(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D",

            "E"
        )

        arrival = self.resolve_drive_hub_arrival(

            layout,

            previous_directory_path="D:\\"
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertEqual(

            arrival.reciprocal_gateway.metadata.destination_location,

            EnvironmentLocation.directory("D:\\")
        )


    def test_drive_matching_is_case_insensitive(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D"
        )

        arrival = self.resolve_drive_hub_arrival(

            layout,

            previous_directory_path="d:/"
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertEqual(

            arrival.reciprocal_gateway.metadata.name,

            "D:"
        )


    def test_missing_drive_uses_fallback(self):

        layout = self.create_drive_hub_layout(

            "D",

            "E"
        )

        arrival = self.resolve_drive_hub_arrival(

            layout,

            previous_directory_path="C:\\"
        )

        self.assert_fallback(
            arrival
        )


    def test_empty_drive_hub_uses_fallback(self):

        layout = self.create_drive_hub_layout()

        arrival = self.resolve_drive_hub_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_missing_drive_hub_return_gateway_uses_fallback(self):

        layout = self.create_layout(

            self.create_child_item()
        )

        arrival = self.resolve_drive_root_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_parent_gateway_is_not_drive_hub_reciprocal(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        arrival = self.resolve_drive_root_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_nested_directory_does_not_match_drive_root(self):

        layout = self.create_drive_hub_layout(
            "C"
        )

        arrival = self.resolve_drive_hub_arrival(

            layout,

            previous_directory_path=r"C:\Projects"
        )

        self.assert_fallback(
            arrival
        )


    def test_directory_location_does_not_match_virtual_hub(self):

        layout = self.create_layout(

            self.create_drive_hub_item()
        )

        arrival = self.resolver.resolve_location(

            previous_location=EnvironmentLocation.directory(
                "C:\\"
            ),

            destination_layout=layout,

            departure_gateway_type=GatewayType.DRIVE
        )

        self.assert_fallback(
            arrival
        )


    def test_invalid_previous_location(self):

        layout = self.create_drive_hub_layout(
            "C"
        )

        for location in (

            None,

            "C:\\",

            123
        ):

            with self.subTest(location=location):

                with self.assertRaises(TypeError):

                    self.resolver.resolve_location(

                        previous_location=location,

                        destination_layout=layout,

                        departure_gateway_type=GatewayType.DRIVE_HUB
                    )


    def test_location_based_invalid_destination_layout(self):

        with self.assertRaises(TypeError):

            self.resolver.resolve_location(

                previous_location=EnvironmentLocation.drive_hub(),

                destination_layout=None,

                departure_gateway_type=GatewayType.DRIVE
            )


    def test_location_based_invalid_departure_type(self):

        layout = self.create_drive_hub_layout(
            "C"
        )

        with self.assertRaises(ValueError):

            self.resolver.resolve_location(

                previous_location=EnvironmentLocation.directory(
                    "C:\\"
                ),

                destination_layout=layout,

                departure_gateway_type="invalid"
            )


    def test_legacy_and_location_resolution_are_equivalent(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        legacy_arrival = self.resolve_parent_arrival(
            layout
        )

        location_arrival = self.resolver.resolve_location(

            previous_location=EnvironmentLocation.directory(
                r"C:\Projects"
            ),

            destination_layout=layout,

            departure_gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(

            legacy_arrival,

            location_arrival
        )


    def test_drive_root_arrival_position(self):

        layout = self.create_layout(

            self.create_drive_hub_item()
        )

        gateway = layout.gateway_district.drive_hub_gateway

        x, y, z = gateway.position

        arrival = self.resolve_drive_root_arrival(
            layout
        )

        self.assert_position(

            arrival,

            x,

            y + 3.4,

            z + 1.7
        )


    def test_drive_root_arrival_orientation(self):

        layout = self.create_layout(

            self.create_drive_hub_item()
        )

        arrival = self.resolve_drive_root_arrival(
            layout
        )

        self.assertEqual(

            arrival.orientation,

            (0.0, 0.0, 0.0)
        )


    def test_drive_hub_arrival_distance(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D",

            "E"
        )

        for gateway in layout.placements:

            with self.subTest(
                gateway=gateway.metadata.name
            ):

                arrival = self.resolve_drive_hub_arrival(

                    layout,

                    previous_directory_path=(
                        gateway.metadata.destination_path
                    )
                )

                self.assertFalse(
                    arrival.is_fallback
                )

                gateway_x, gateway_y, _ = gateway.position

                arrival_x, arrival_y, _ = arrival.position

                distance = math.hypot(

                    arrival_x - gateway_x,

                    arrival_y - gateway_y
                )

                self.assertAlmostEqual(

                    distance,

                    3.4,

                    places=6
                )


    def test_drive_hub_arrival_faces_navigation_origin(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D",

            "E",

            "F",

            "G"
        )

        for gateway in layout.placements:

            with self.subTest(
                gateway=gateway.metadata.name
            ):

                arrival = self.resolve_drive_hub_arrival(

                    layout,

                    previous_directory_path=(
                        gateway.metadata.destination_path
                    )
                )

                self.assertFalse(
                    arrival.is_fallback
                )

                arrival_x, arrival_y, _ = arrival.position

                origin_x, origin_y, _ = (
                    layout.navigation_origin
                )

                forward_x, forward_y = (
                    self.resolver.calculate_forward_direction(
                        arrival.orientation[0]
                    )
                )

                alignment = (

                    forward_x * (origin_x - arrival_x)

                    +

                    forward_y * (origin_y - arrival_y)
                )

                self.assertGreater(

                    alignment,

                    0.0
                )


    def test_drive_hub_arrival_inside_environment_bounds(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D",

            "E"
        )

        for gateway in layout.placements:

            with self.subTest(
                gateway=gateway.metadata.name
            ):

                arrival = self.resolve_drive_hub_arrival(

                    layout,

                    previous_directory_path=(
                        gateway.metadata.destination_path
                    )
                )

                self.assertFalse(
                    arrival.is_fallback
                )

                x, y, _ = arrival.position

                self.assertTrue(

                    layout.bounds.contains(
                        x,
                        y
                    )
                )


    def test_drive_hub_arrival_inside_reserved_plot(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D",

            "E",

            "F",

            "G"
        )

        for gateway in layout.placements:

            with self.subTest(
                gateway=gateway.metadata.name
            ):

                arrival = self.resolve_drive_hub_arrival(

                    layout,

                    previous_directory_path=(
                        gateway.metadata.destination_path
                    )
                )

                self.assertFalse(
                    arrival.is_fallback
                )

                x, y, _ = arrival.position

                self.assertTrue(

                    gateway.reserved_plot.contains(
                        x,
                        y
                    )
                )


    def test_drive_hub_arrival_height(self):

        self.resolver = GatewayArrivalResolver(

            arrival_height=2.5
        )

        layout = self.create_drive_hub_layout(
            "C"
        )

        arrival = self.resolve_drive_hub_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertAlmostEqual(

            arrival.position[2],

            2.5
        )


    def test_drive_hub_arrival_is_deterministic(self):

        layout = self.create_drive_hub_layout(

            "C",

            "D",

            "E"
        )

        first = self.resolve_drive_hub_arrival(

            layout,

            previous_directory_path="D:\\"
        )

        second = self.resolve_drive_hub_arrival(

            layout,

            previous_directory_path="D:\\"
        )

        self.assertEqual(

            first,

            second
        )



    def configure_rotated_reserved_plot(
        self,
        layout,
        heading,
        plot_depth
    ):

        gateway = layout.gateway_district.parent_gateway

        plot = OrientedRectangle(

            position=gateway.position,

            width=10.0,

            depth=plot_depth,

            heading=heading
        )

        gateway = replace(

            gateway,

            heading=heading,

            reserved_plot=plot,

            reserved_bounds=plot.bounds
        )

        layout = self.replace_gateway(

            layout,

            gateway
        )

        return layout


    def test_rotated_plot_limits_arrival_clearance(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        layout = self.configure_rotated_reserved_plot(

            layout,

            heading=45.0,

            plot_depth=4.8
        )

        gateway = layout.gateway_district.parent_gateway

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        gateway_x, gateway_y, gateway_z = gateway.position

        component = (

            2.4 / math.sqrt(2.0)
        )

        self.assert_position(

            arrival,

            gateway_x - component,

            gateway_y + component,

            gateway_z + 1.7
        )

        x, y, _ = arrival.position

        self.assertTrue(

            gateway.reserved_plot.contains(
                x,
                y
            )
        )


    def test_rotated_plot_insufficient_clearance(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        layout = self.configure_rotated_reserved_plot(

            layout,

            heading=45.0,

            plot_depth=1.2
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assert_fallback(
            arrival
        )


    def test_rotated_plot_minimum_clearance(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        layout = self.configure_rotated_reserved_plot(

            layout,

            heading=45.0,

            plot_depth=1.8
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        gateway = layout.gateway_district.parent_gateway

        gateway_x, gateway_y, _ = gateway.position

        arrival_x, arrival_y, _ = arrival.position

        distance = math.hypot(

            arrival_x - gateway_x,

            arrival_y - gateway_y
        )

        self.assertAlmostEqual(

            distance,

            0.9,

            places=6
        )


    def test_oriented_plot_clearance_across_headings(self):

        for heading in (

            0.0,

            30.0,

            45.0,

            60.0,

            90.0,

            135.0,

            180.0,

            225.0,

            270.0,

            315.0
        ):

            with self.subTest(heading=heading):

                layout = self.create_layout(

                    self.create_parent_item()
                )

                layout = self.configure_rotated_reserved_plot(

                    layout,

                    heading=heading,

                    plot_depth=4.8
                )

                gateway = layout.gateway_district.parent_gateway

                arrival = self.resolve_parent_arrival(
                    layout
                )

                self.assertFalse(
                    arrival.is_fallback
                )

                gateway_x, gateway_y, _ = gateway.position

                arrival_x, arrival_y, _ = arrival.position

                distance = math.hypot(

                    arrival_x - gateway_x,

                    arrival_y - gateway_y
                )

                self.assertAlmostEqual(

                    distance,

                    2.4,

                    places=6
                )

                self.assertTrue(

                    gateway.reserved_plot.contains(

                        arrival_x,

                        arrival_y
                    )
                )


    def test_oriented_plot_respects_environment_boundary(self):

        layout = self.create_layout(

            self.create_parent_item()
        )

        layout = self.configure_rotated_reserved_plot(

            layout,

            heading=45.0,

            plot_depth=10.0
        )

        gateway = layout.gateway_district.parent_gateway

        x, y, z = gateway.position

        layout = replace(

            layout,

            bounds=EnvironmentBounds(

                minimum_x=x - 10.0,

                maximum_x=x + 10.0,

                minimum_y=y - 10.0,

                maximum_y=y + 1.0
            )
        )

        arrival = self.resolve_parent_arrival(
            layout
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assert_position(

            arrival,

            x - 1.0,

            y + 1.0,

            z + 1.7
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )