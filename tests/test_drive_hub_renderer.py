import unittest

from datetime import datetime

from unittest.mock import patch

from panda3d.core import NodePath

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)

from layout.drive_hub_layout_properties import (
    DriveHubLayoutProperties
)

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.drive_type import DriveType

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.gateway_type import GatewayType

from rendering.drive_hub_renderer import DriveHubRenderer

from rendering.drive_hub_infrastructure import (
    DriveHubInfrastructure
)

from rendering.drive_hub_visual_properties import (
    DriveHubVisualProperties
)

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)

from rendering.ground_grid import GroundGrid

from rendering.navigation_plaza import NavigationPlaza

from rendering.directory_gateway import DirectoryGateway

from spatial.gateway_energy_properties import (
    GatewayEnergyProperties
)


class DriveHubRendererTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_render"
        )

        self.layout_engine = DriveHubLayoutEngine()

        self.environment_builder = (
            DriveHubEnvironmentBuilder(

                layout_engine=self.layout_engine
            )
        )

        self.renderer = DriveHubRenderer(
            parent=self.parent
        )


    def tearDown(self):

        self.renderer.destroy()

        self.parent.removeNode()


    def create_snapshot(
        self,
        count
    ):

        drives = []

        for index in range(count):

            letter = chr(
                ord("A") + index
            )

            drive = DriveMetadata(

                letter=letter,

                drive_type=DriveType.FIXED
            )

            drives.append(
                drive
            )

        snapshot = DriveSnapshot(

            enumerated_at=datetime.now(),

            drives=tuple(drives)
        )

        return snapshot


    def create_layout(
        self,
        count
    ):

        snapshot = self.create_snapshot(
            count
        )

        layout = self.environment_builder.build(
            snapshot
        )

        return layout


    def materialise(
        self,
        count
    ):

        layout = self.create_layout(
            count
        )

        self.renderer.create(
            layout
        )

        return layout


    def assert_vector(
        self,
        actual,
        expected
    ):

        for index in range(3):

            self.assertAlmostEqual(

                actual[index],

                expected[index],

                places=4
            )


    def assert_heading(
        self,
        actual,
        expected
    ):

        difference = (

            (actual - expected + 180.0)

            % 360.0

            - 180.0
        )

        self.assertAlmostEqual(

            difference,

            0.0,

            places=4
        )


    def assert_destroyed(self):

        self.assertFalse(
            self.renderer.is_materialised
        )

        self.assertIsNone(
            self.renderer.layout
        )

        self.assertIsNone(
            self.renderer.node
        )

        self.assertIsNone(
            self.renderer.ground_grid
        )

        self.assertIsNone(
            self.renderer.drive_hub_infrastructure
        )

        self.assertIsNone(
            self.renderer.navigation_plaza
        )

        self.assertIsNone(
            self.renderer.drive_gateways_node
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            0
        )

        self.assertEqual(

            self.renderer.get_drive_gateways(),

            ()
        )


    def test_default_configuration(self):

        self.assertEqual(

            self.renderer.grid_spacing,

            1.0
        )

        self.assertEqual(

            self.renderer.grid_major_interval,

            5
        )

        self.assertIsInstance(

            self.renderer.infrastructure_properties,

            InfrastructureVisualProperties
        )

        self.assertIsInstance(

            self.renderer.gateway_energy_properties,

            GatewayEnergyProperties
        )

        self.assertIsInstance(

            self.renderer.hub_visual_properties,

            DriveHubVisualProperties
        )


    def test_initial_state(self):

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_invalid_grid_spacing(self):

        for value in (

            0.0,

            -1.0,

            float("nan"),

            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubRenderer(

                        parent=self.parent,

                        grid_spacing=value
                    )


    def test_invalid_grid_major_interval(self):

        for value in (

            0,

            -1,

            1.5,

            True,

            float("nan")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    DriveHubRenderer(

                        parent=self.parent,

                        grid_major_interval=value
                    )


    def test_invalid_infrastructure_properties(self):

        with self.assertRaises(TypeError):

            DriveHubRenderer(

                parent=self.parent,

                infrastructure_properties="invalid"
            )


    def test_invalid_energy_properties(self):

        with self.assertRaises(TypeError):

            DriveHubRenderer(

                parent=self.parent,

                gateway_energy_properties="invalid"
            )


    def test_invalid_hub_visual_properties(self):

        with self.assertRaises(TypeError):

            DriveHubRenderer(

                parent=self.parent,

                hub_visual_properties="invalid"
            )


    def test_invalid_layout(self):

        with self.assertRaises(TypeError):

            self.renderer.create(
                None
            )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_empty_hub_materialisation(self):

        layout = self.materialise(
            0
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertIs(

            self.renderer.layout,

            layout
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            0
        )

        self.assertIsInstance(

            self.renderer.ground_grid,

            GroundGrid
        )

        self.assertIsInstance(

            self.renderer.navigation_plaza,

            NavigationPlaza
        )

        self.assertIsInstance(

            self.renderer.drive_hub_infrastructure,

            DriveHubInfrastructure
        )


    def test_single_drive_materialisation(self):

        self.materialise(
            1
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            1
        )

        gateway = self.renderer.drive_gateways[0]

        self.assertIsInstance(

            gateway,

            DirectoryGateway
        )


    def test_multiple_drive_materialisation(self):

        self.materialise(
            6
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            6
        )

        self.assertEqual(

            self.renderer.drive_gateways_node.getNumChildren(),

            6
        )


    def test_maximum_drive_materialisation(self):

        self.materialise(
            26
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            26
        )

        self.assertEqual(

            self.renderer.drive_hub_infrastructure.pathway_count,

            26
        )


    def test_layout_reference_preserved(self):

        layout = self.materialise(
            3
        )

        self.assertIs(

            self.renderer.layout,

            layout
        )


    def test_environment_node_name(self):

        self.materialise(
            3
        )

        self.assertEqual(

            self.renderer.node.getName(),

            "drive_hub_environment"
        )


    def test_gateway_container_name(self):

        self.materialise(
            3
        )

        self.assertEqual(

            self.renderer.drive_gateways_node.getName(),

            "drive_gateways"
        )


    def test_scene_graph_structure(self):

        self.materialise(
            3
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )

        self.assertEqual(

            self.renderer.node.getNumChildren(),

            4
        )

        expected_names = {

            "ground_grid",

            "drive_hub_infrastructure",

            "navigation_plaza",

            "drive_gateways"
        }

        actual_names = {

            child.getName()

            for child in self.renderer.node.getChildren()
        }

        self.assertEqual(

            actual_names,

            expected_names
        )


    def test_ground_grid_dimensions(self):

        layout = self.materialise(
            6
        )

        grid = self.renderer.ground_grid

        self.assertAlmostEqual(

            grid.width,

            layout.bounds.width
        )

        self.assertAlmostEqual(

            grid.depth,

            layout.bounds.depth
        )


    def test_ground_grid_position(self):

        layout = self.materialise(
            6
        )

        grid = self.renderer.ground_grid

        self.assert_vector(

            grid.node.getPos(),

            layout.bounds.centre
        )


    def test_custom_grid_configuration(self):

        self.renderer = DriveHubRenderer(

            parent=self.parent,

            grid_spacing=2.0,

            grid_major_interval=10
        )

        self.materialise(
            3
        )

        grid = self.renderer.ground_grid

        self.assertEqual(

            grid.spacing,

            2.0
        )

        self.assertEqual(

            grid.major_interval,

            10
        )


    def test_infrastructure_layout_preserved(self):

        layout = self.materialise(
            6
        )

        infrastructure = (
            self.renderer.drive_hub_infrastructure
        )

        self.assertIs(

            infrastructure.layout,

            layout
        )


    def test_infrastructure_properties_preserved(self):

        infrastructure_properties = (
            InfrastructureVisualProperties()
        )

        hub_properties = (
            DriveHubVisualProperties(
                pathway_width=2.0
            )
        )

        self.renderer = DriveHubRenderer(

            parent=self.parent,

            infrastructure_properties=(
                infrastructure_properties
            ),

            hub_visual_properties=hub_properties
        )

        self.materialise(
            3
        )

        infrastructure = (
            self.renderer.drive_hub_infrastructure
        )

        self.assertIs(

            infrastructure.infrastructure_properties,

            infrastructure_properties
        )

        self.assertIs(

            infrastructure.visual_properties,

            hub_properties
        )


    def test_plaza_radius_matches_layout(self):

        layout = self.materialise(
            6
        )

        properties = (
            self.renderer.navigation_plaza.visual_properties
        )

        self.assertAlmostEqual(

            properties.plaza_radius,

            layout.plaza_radius
        )


    def test_custom_plaza_radius(self):

        self.layout_engine = DriveHubLayoutEngine(

            layout_properties=DriveHubLayoutProperties(

                plaza_radius=12.0
            )
        )

        self.environment_builder = (
            DriveHubEnvironmentBuilder(

                layout_engine=self.layout_engine
            )
        )

        self.materialise(
            6
        )

        properties = (
            self.renderer.navigation_plaza.visual_properties
        )

        self.assertAlmostEqual(

            properties.plaza_radius,

            12.0
        )


    def test_plaza_position_matches_navigation_origin(self):

        layout = self.materialise(
            6
        )

        self.assert_vector(

            self.renderer.navigation_plaza.node.getPos(),

            layout.navigation_origin
        )


    def test_plaza_uses_hub_colours(self):

        hub_properties = DriveHubVisualProperties(

            plaza_surface_colour=(

                0.1,

                0.2,

                0.3,

                1.0
            ),

            plaza_colour=(

                0.7,

                0.4,

                1.0,

                1.0
            )
        )

        self.renderer = DriveHubRenderer(

            parent=self.parent,

            hub_visual_properties=hub_properties
        )

        self.materialise(
            3
        )

        properties = (
            self.renderer.navigation_plaza.visual_properties
        )

        self.assertEqual(

            properties.plaza_surface_colour,

            hub_properties.plaza_surface_colour
        )

        self.assertEqual(

            properties.plaza_colour,

            hub_properties.plaza_colour
        )


    def test_plaza_preserves_shared_configuration(self):

        infrastructure_properties = (
            InfrastructureVisualProperties(

                plaza_segments=128,

                boundary_thickness=2.5,

                surface_z=-0.009,

                marking_z=-0.001
            )
        )

        self.renderer = DriveHubRenderer(

            parent=self.parent,

            infrastructure_properties=(
                infrastructure_properties
            )
        )

        self.materialise(
            3
        )

        properties = (
            self.renderer.navigation_plaza.visual_properties
        )

        self.assertEqual(

            properties.plaza_segments,

            infrastructure_properties.plaza_segments
        )

        self.assertEqual(

            properties.boundary_thickness,

            infrastructure_properties.boundary_thickness
        )

        self.assertEqual(

            properties.surface_z,

            infrastructure_properties.surface_z
        )

        self.assertEqual(

            properties.marking_z,

            infrastructure_properties.marking_z
        )


    def test_original_infrastructure_properties_unchanged(self):

        properties = InfrastructureVisualProperties(

            plaza_radius=3.0
        )

        self.renderer = DriveHubRenderer(

            parent=self.parent,

            infrastructure_properties=properties
        )

        layout = self.materialise(
            3
        )

        self.assertEqual(

            properties.plaza_radius,

            3.0
        )

        self.assertEqual(

            self.renderer.navigation_plaza.visual_properties.plaza_radius,

            layout.plaza_radius
        )

        self.assertIsNot(

            self.renderer.navigation_plaza.visual_properties,

            properties
        )


    def test_gateway_positions_match_layout(self):

        layout = self.materialise(
            7
        )

        for placement, gateway in zip(

            layout.placements,

            self.renderer.drive_gateways
        ):

            self.assert_vector(

                gateway.node.getPos(),

                placement.position
            )


    def test_gateway_headings_match_layout(self):

        layout = self.materialise(
            7
        )

        for placement, gateway in zip(

            layout.placements,

            self.renderer.drive_gateways
        ):

            self.assert_heading(

                gateway.node.getH(),

                placement.heading
            )


    def test_gateway_metadata_preserved(self):

        layout = self.materialise(
            6
        )

        for placement, gateway in zip(

            layout.placements,

            self.renderer.drive_gateways
        ):

            self.assertIs(

                gateway.metadata,

                placement.metadata
            )

            self.assertIsInstance(

                gateway.metadata,

                DriveGatewayMetadata
            )


    def test_gateway_type_preserved(self):

        self.materialise(
            6
        )

        for gateway in self.renderer.drive_gateways:

            self.assertEqual(

                gateway.metadata.gateway_type,

                GatewayType.DRIVE
            )


    def test_gateway_visual_properties_preserved(self):

        layout = self.materialise(
            6
        )

        for placement, gateway in zip(

            layout.placements,

            self.renderer.drive_gateways
        ):

            self.assertIs(

                gateway.visual_properties,

                placement.visual_properties
            )


    def test_gateway_energy_properties_preserved(self):

        properties = GatewayEnergyProperties()

        self.renderer = DriveHubRenderer(

            parent=self.parent,

            gateway_energy_properties=properties
        )

        self.materialise(
            3
        )

        for gateway in self.renderer.drive_gateways:

            self.assertIs(

                gateway.energy_properties,

                properties
            )


    def test_gateway_animation_phases(self):

        with patch.object(

            self.renderer,

            "create_drive_gateway",

            wraps=self.renderer.create_drive_gateway

        ) as create_gateway:

            self.materialise(
                4
            )

        phases = [

            call.kwargs["animation_phase"]

            for call in create_gateway.call_args_list
        ]

        self.assertEqual(

            phases,

            [0.0, 1.5, 3.0, 4.5]
        )


    def test_get_drive_gateways_returns_tuple(self):

        self.materialise(
            3
        )

        gateways = self.renderer.get_drive_gateways()

        self.assertIsInstance(

            gateways,

            tuple
        )

        self.assertEqual(

            len(gateways),

            3
        )


    def test_directory_gateway_interface_compatibility(self):

        self.materialise(
            3
        )

        self.assertEqual(

            self.renderer.directory_gateway_count,

            self.renderer.drive_gateway_count
        )

        self.assertEqual(

            self.renderer.get_directory_gateways(),

            self.renderer.get_drive_gateways()
        )


    def test_file_monolith_count_is_zero(self):

        self.assertEqual(

            self.renderer.file_monolith_count,

            0
        )

        self.materialise(
            6
        )

        self.assertEqual(

            self.renderer.file_monolith_count,

            0
        )


    def test_environment_initially_visible(self):

        self.materialise(
            3
        )

        self.assertFalse(
            self.renderer.node.isHidden()
        )


    def test_hide_environment(self):

        self.materialise(
            3
        )

        self.renderer.hide()

        self.assertTrue(
            self.renderer.node.isHidden()
        )

        self.assertTrue(
            self.renderer.is_materialised
        )


    def test_show_environment(self):

        self.materialise(
            3
        )

        self.renderer.hide()

        self.renderer.show()

        self.assertFalse(
            self.renderer.node.isHidden()
        )


    def test_visibility_operations_before_creation(self):

        self.renderer.hide()

        self.renderer.show()

        self.assertFalse(
            self.renderer.is_materialised
        )


    def test_duplicate_materialisation_rejected(self):

        original_layout = self.materialise(
            3
        )

        original_node = self.renderer.node

        replacement_layout = self.create_layout(
            6
        )

        with self.assertRaises(RuntimeError):

            self.renderer.create(
                replacement_layout
            )

        self.assertIs(

            self.renderer.layout,

            original_layout
        )

        self.assertIs(

            self.renderer.node,

            original_node
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            3
        )


    def test_destroy_removes_scene_graph(self):

        self.materialise(
            6
        )

        self.renderer.destroy()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )

        self.assert_destroyed()


    def test_destroy_releases_component_resources(self):

        self.materialise(
            3
        )

        grid = self.renderer.ground_grid

        infrastructure = (
            self.renderer.drive_hub_infrastructure
        )

        plaza = self.renderer.navigation_plaza

        gateways = self.renderer.get_drive_gateways()

        self.renderer.destroy()

        self.assertIsNone(
            grid.node
        )

        self.assertIsNone(
            infrastructure.node
        )

        self.assertIsNone(
            plaza.node
        )

        for gateway in gateways:

            self.assertIsNone(
                gateway.node
            )


    def test_destroy_is_idempotent(self):

        self.materialise(
            3
        )

        self.renderer.destroy()

        self.renderer.destroy()

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_destroy_before_creation(self):

        self.renderer.destroy()

        self.assert_destroyed()


    def test_recreation_after_destroy(self):

        self.materialise(
            3
        )

        self.renderer.destroy()

        self.materialise(
            6
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            6
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )


    def test_repeated_creation_and_destruction(self):

        for count in (

            0,

            1,

            6,

            2,

            0
        ):

            with self.subTest(count=count):

                self.materialise(
                    count
                )

                self.assertEqual(

                    self.renderer.drive_gateway_count,

                    count
                )

                self.assertEqual(

                    self.parent.getNumChildren(),

                    1
                )

                self.renderer.destroy()

                self.assert_destroyed()

                self.assertEqual(

                    self.parent.getNumChildren(),

                    0
                )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.parent.attachNewNode(
            "unrelated"
        )

        self.materialise(
            3
        )

        self.renderer.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )


    def test_ground_grid_creation_failure(self):

        layout = self.create_layout(
            3
        )

        with patch.object(

            self.renderer,

            "create_ground_grid",

            side_effect=RuntimeError(
                "Grid creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Grid creation failed."
            ):

                self.renderer.create(
                    layout
                )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_infrastructure_creation_failure(self):

        layout = self.create_layout(
            3
        )

        with patch.object(

            self.renderer,

            "create_drive_hub_infrastructure",

            side_effect=RuntimeError(
                "Infrastructure creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Infrastructure creation failed."
            ):

                self.renderer.create(
                    layout
                )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_plaza_creation_failure(self):

        layout = self.create_layout(
            3
        )

        with patch.object(

            self.renderer,

            "create_navigation_plaza",

            side_effect=RuntimeError(
                "Plaza creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Plaza creation failed."
            ):

                self.renderer.create(
                    layout
                )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_gateway_creation_failure(self):

        layout = self.create_layout(
            3
        )

        with patch.object(

            self.renderer,

            "create_drive_gateway",

            side_effect=RuntimeError(
                "Gateway creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Gateway creation failed."
            ):

                self.renderer.create(
                    layout
                )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_partial_gateway_creation_failure(self):

        layout = self.create_layout(
            3
        )

        original_create = (
            self.renderer.create_drive_gateway
        )

        created_gateways = []

        def create_gateway(
            placement,
            animation_phase
        ):

            if created_gateways:

                raise RuntimeError(
                    "Second gateway creation failed."
                )

            gateway = original_create(

                placement=placement,

                animation_phase=animation_phase
            )

            created_gateways.append(
                gateway
            )

            return gateway

        with patch.object(

            self.renderer,

            "create_drive_gateway",

            side_effect=create_gateway
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Second gateway creation failed."
            ):

                self.renderer.create(
                    layout
                )

        self.assertEqual(

            len(created_gateways),

            1
        )

        self.assertIsNone(
            created_gateways[0].node
        )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_partial_scene_node_creation_failure(self):

        layout = self.create_layout(
            3
        )

        def create_gateway(
            placement,
            animation_phase
        ):

            # Simulate a constructor attaching geometry
            # before failing to return its component.

            self.renderer.drive_gateways_node.attachNewNode(
                "partial_gateway"
            )

            raise RuntimeError(
                "Partial gateway creation failed."
            )

        with patch.object(

            self.renderer,

            "create_drive_gateway",

            side_effect=create_gateway
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Partial gateway creation failed."
            ):

                self.renderer.create(
                    layout
                )

        self.assert_destroyed()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_recreation_after_failed_construction(self):

        layout = self.create_layout(
            3
        )

        with patch.object(

            self.renderer,

            "create_navigation_plaza",

            side_effect=RuntimeError(
                "Plaza creation failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                self.renderer.create(
                    layout
                )

        self.assert_destroyed()

        self.renderer.create(
            layout
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(

            self.renderer.drive_gateway_count,

            3
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )