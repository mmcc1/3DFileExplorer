import unittest

from types import SimpleNamespace

from panda3d.core import NodePath

from layout.environment_bounds import EnvironmentBounds
from layout.city_street import CityStreet
from layout.street_orientation import StreetOrientation

from models.gateway_type import GatewayType

from rendering.ground_surface import GroundSurface
from rendering.city_infrastructure import CityInfrastructure
from rendering.gateway_infrastructure import GatewayInfrastructure
from rendering.navigation_plaza import NavigationPlaza
from rendering.environment_renderer import EnvironmentRenderer

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)


class InfrastructureRenderingTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.properties = (
            InfrastructureVisualProperties()
        )

        self.bounds = EnvironmentBounds(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-52.0,
            maximum_y=52.0
        )

        self.north_south_street = CityStreet(
            street_index=0,
            orientation=StreetOrientation.NORTH_SOUTH,
            bounds=EnvironmentBounds(
                minimum_x=-4.0,
                maximum_x=4.0,
                minimum_y=-52.0,
                maximum_y=52.0
            )
        )

        self.east_west_street = CityStreet(
            street_index=0,
            orientation=StreetOrientation.EAST_WEST,
            bounds=EnvironmentBounds(
                minimum_x=-52.0,
                maximum_x=52.0,
                minimum_y=-4.0,
                maximum_y=4.0
            )
        )


    def tearDown(self):

        self.root.removeNode()


    def create_city_layout(self):

        block = SimpleNamespace(
            bounds=EnvironmentBounds(
                minimum_x=4.0,
                maximum_x=44.0,
                minimum_y=4.0,
                maximum_y=44.0
            )
        )

        block.get_world_file_placements = lambda: ()

        city = SimpleNamespace(
            blocks=(block,),
            streets=(
                self.north_south_street,
                self.east_west_street
            ),
            bounds=self.bounds
        )

        return city


    def create_city_infrastructure(self):

        return CityInfrastructure(
            parent=self.root,
            city_layout=self.create_city_layout(),
            visual_properties=self.properties
        )


    def create_gateway_district(self):

        district_bounds = EnvironmentBounds(
            minimum_x=-46.0,
            maximum_x=46.0,
            minimum_y=-100.0,
            maximum_y=-60.0
        )

        corridor_bounds = EnvironmentBounds(
            minimum_x=-4.0,
            maximum_x=4.0,
            minimum_y=-100.0,
            maximum_y=-60.0
        )

        connecting_bounds = EnvironmentBounds(
            minimum_x=-4.0,
            maximum_x=4.0,
            minimum_y=-60.0,
            maximum_y=-52.0
        )

        placement = SimpleNamespace(
            gateway_type=GatewayType.CHILD_DIRECTORY,
            reserved_bounds=EnvironmentBounds(
                minimum_x=4.0,
                maximum_x=14.0,
                minimum_y=-90.0,
                maximum_y=-73.2
            )
        )

        district = SimpleNamespace(
            bounds=district_bounds,
            corridor_bounds=corridor_bounds,
            connecting_street_bounds=connecting_bounds,
            placements=(placement,)
        )

        return district


    def create_environment_layout(
        self,
        include_district=True
    ):

        district = None

        bounds = self.bounds

        if include_district:

            district = self.create_gateway_district()

            district.placements = ()

            bounds = EnvironmentBounds(
                minimum_x=-52.0,
                maximum_x=52.0,
                minimum_y=-100.0,
                maximum_y=52.0
            )

        layout = SimpleNamespace(
            city=self.create_city_layout(),
            gateway_district=district,
            bounds=bounds,
            navigation_origin=(0.0, 0.0, 0.0)
        )

        return layout


    def test_default_visual_properties(self):

        self.assertEqual(
            self.properties.plaza_segments,
            64
        )

        self.assertEqual(
            self.properties.plaza_radius,
            3.0
        )


    def test_invalid_visual_properties(self):

        configurations = (

            {"dash_length": 0},

            {"dash_gap": -1},

            {"plaza_radius": 0},

            {"plaza_segments": 4},

            {"plaza_segments": 8.5},

            {"boundary_thickness": float("nan")},

            {"surface_z": -0.02},

            {"marking_z": 0.01},

            {"surface_z": -0.001}
        )

        for configuration in configurations:

            with self.subTest(configuration=configuration):

                with self.assertRaises(ValueError):

                    InfrastructureVisualProperties(
                        **configuration
                    )


    def test_rectangle_geometry(self):

        surface = GroundSurface(
            name="test_surface",
            z=-0.008
        )

        surface.add_rectangle(
            bounds=self.bounds,
            colour=(1.0, 1.0, 1.0, 1.0)
        )

        self.assertEqual(
            surface.vertex_count,
            4
        )

        self.assertEqual(
            surface.triangle_count,
            2
        )


    def test_batched_rectangles(self):

        surface = GroundSurface(
            name="test_surface",
            z=-0.008
        )

        for index in range(100):

            bounds = EnvironmentBounds(
                minimum_x=index * 2,
                maximum_x=index * 2 + 1,
                minimum_y=0.0,
                maximum_y=1.0
            )

            surface.add_rectangle(
                bounds=bounds,
                colour=(1.0, 1.0, 1.0, 1.0)
            )

        self.assertEqual(
            surface.vertex_count,
            400
        )

        self.assertEqual(
            surface.triangle_count,
            200
        )

        surface.create_node(
            self.root
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_circle_geometry(self):

        surface = GroundSurface(
            name="test_circle",
            z=-0.008
        )

        surface.add_circle(
            centre_x=0.0,
            centre_y=0.0,
            radius=3.0,
            segments=64,
            colour=(1.0, 1.0, 1.0, 1.0)
        )

        self.assertEqual(
            surface.vertex_count,
            65
        )

        self.assertEqual(
            surface.triangle_count,
            64
        )


    def test_city_infrastructure_creation(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        self.assertEqual(
            infrastructure.node.getNumChildren(),
            5
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_city_infrastructure_destruction(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        infrastructure.destroy()

        self.assertIsNone(
            infrastructure.node
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_city_infrastructure_recreation(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        infrastructure.create()

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )

        self.assertEqual(
            infrastructure.node.getNumChildren(),
            5
        )


    def test_north_south_street_sections(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        sections = infrastructure.get_street_sections(
            self.north_south_street
        )

        self.assertEqual(
            len(sections),
            2
        )

        self.assertEqual(
            sections[0].maximum_y,
            -4.0
        )

        self.assertEqual(
            sections[1].minimum_y,
            4.0
        )


    def test_east_west_street_sections(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        sections = infrastructure.get_street_sections(
            self.east_west_street
        )

        self.assertEqual(
            len(sections),
            2
        )

        self.assertEqual(
            sections[0].maximum_x,
            -4.0
        )

        self.assertEqual(
            sections[1].minimum_x,
            4.0
        )


    def test_multiple_interval_subtractions(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        intervals = [
            (0.0, 100.0)
        ]

        intervals = infrastructure.subtract_interval(
            intervals,
            20.0,
            30.0
        )

        intervals = infrastructure.subtract_interval(
            intervals,
            60.0,
            70.0
        )

        self.assertEqual(
            intervals,
            [
                (0.0, 20.0),
                (30.0, 60.0),
                (70.0, 100.0)
            ]
        )


    def test_complete_interval_subtraction(self):

        infrastructure = (
            self.create_city_infrastructure()
        )

        intervals = infrastructure.subtract_interval(
            [(0.0, 10.0)],
            -5.0,
            15.0
        )

        self.assertEqual(
            intervals,
            []
        )


    def test_empty_city_infrastructure(self):

        city = SimpleNamespace(
            blocks=(),
            streets=()
        )

        infrastructure = CityInfrastructure(
            parent=self.root,
            city_layout=city,
            visual_properties=self.properties
        )

        self.assertEqual(
            infrastructure.node.getNumChildren(),
            0
        )


    def test_gateway_infrastructure_creation(self):

        infrastructure = GatewayInfrastructure(
            parent=self.root,
            district=self.create_gateway_district(),
            visual_properties=self.properties
        )

        self.assertEqual(
            infrastructure.node.getNumChildren(),
            2
        )


    def test_gateway_plot_colours(self):

        infrastructure = GatewayInfrastructure(
            parent=self.root,
            district=self.create_gateway_district(),
            visual_properties=self.properties
        )

        configurations = (

            (
                GatewayType.CHILD_DIRECTORY,
                self.properties.gateway_plot_colour
            ),

            (
                GatewayType.PARENT_DIRECTORY,
                self.properties.parent_plot_colour
            ),

            (
                GatewayType.DRIVE,
                self.properties.drive_plot_colour
            )
        )

        for gateway_type, expected_colour in configurations:

            with self.subTest(gateway_type=gateway_type):

                colour = infrastructure.get_plot_colour(
                    gateway_type
                )

                self.assertEqual(
                    colour,
                    expected_colour
                )


    def test_gateway_infrastructure_destruction(self):

        infrastructure = GatewayInfrastructure(
            parent=self.root,
            district=self.create_gateway_district(),
            visual_properties=self.properties
        )

        infrastructure.destroy()

        self.assertIsNone(
            infrastructure.node
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_navigation_plaza_creation(self):

        plaza = NavigationPlaza(
            parent=self.root,
            position=(0.0, 0.0, 0.0),
            visual_properties=self.properties
        )

        self.assertEqual(
            plaza.node.getNumChildren(),
            2
        )


    def test_navigation_plaza_position(self):

        plaza = NavigationPlaza(
            parent=self.root,
            position=(12.0, -24.0, 0.0),
            visual_properties=self.properties
        )

        position = plaza.node.getPos()

        self.assertAlmostEqual(
            position.x,
            12.0
        )

        self.assertAlmostEqual(
            position.y,
            -24.0
        )


    def test_navigation_plaza_destruction(self):

        plaza = NavigationPlaza(
            parent=self.root,
            position=(0.0, 0.0, 0.0),
            visual_properties=self.properties
        )

        plaza.destroy()

        self.assertIsNone(
            plaza.node
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_complete_environment_infrastructure(self):

        renderer = EnvironmentRenderer(
            parent=self.root
        )

        try:

            renderer.create(
                self.create_environment_layout()
            )

            self.assertIsNotNone(
                renderer.city_infrastructure
            )

            self.assertIsNotNone(
                renderer.gateway_infrastructure
            )

            self.assertIsNotNone(
                renderer.navigation_plaza
            )

            self.assertEqual(
                renderer.node.getNumChildren(),
                6
            )

        finally:

            renderer.destroy()


    def test_environment_without_gateway_district(self):

        renderer = EnvironmentRenderer(
            parent=self.root
        )

        try:

            renderer.create(
                self.create_environment_layout(
                    include_district=False
                )
            )

            self.assertIsNone(
                renderer.gateway_infrastructure
            )

            self.assertEqual(
                renderer.node.getNumChildren(),
                5
            )

        finally:

            renderer.destroy()


    def test_complete_environment_destruction(self):

        renderer = EnvironmentRenderer(
            parent=self.root
        )

        renderer.create(
            self.create_environment_layout()
        )

        renderer.destroy()

        self.assertIsNone(
            renderer.city_infrastructure
        )

        self.assertIsNone(
            renderer.gateway_infrastructure
        )

        self.assertIsNone(
            renderer.navigation_plaza
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_infrastructure_failure_cleanup(self):

        renderer = EnvironmentRenderer(
            parent=self.root
        )

        layout = self.create_environment_layout()

        layout.city = None

        with self.assertRaises(AttributeError):

            renderer.create(
                layout
            )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.ground_grid
        )

        self.assertIsNone(
            renderer.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )