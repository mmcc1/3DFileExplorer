import unittest

from types import SimpleNamespace

from panda3d.core import NodePath

from layout.environment_bounds import EnvironmentBounds

from rendering.environment_renderer import EnvironmentRenderer

from layout.gateway_district_planner import (
    GatewayDistrictPlanner
)

from layout.gateway_layout_properties import (
    GatewayLayoutProperties
)

from layout.gateway_layout_item import GatewayLayoutItem

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from models.environment_location import EnvironmentLocation

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.gateway_infrastructure import (
    GatewayInfrastructure
)

from unittest.mock import patch

from base_explorer_app import BaseExplorerApp

from filesystem.synthetic_filesystem import SyntheticFilesystem

from rendering.file_rendering_mode import FileRenderingMode

from rendering.batched_file_renderer import BatchedFileRenderer

from rendering.directory_gateway import DirectoryGateway

from rendering.gateway_structure_renderer import (
    GatewayStructureRenderer
)

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from spatial.gateway_energy_properties import (
    GatewayEnergyProperties
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)

from rendering.gateway_signage_manager import (
    GatewaySignageManager
)

from spatial.gateway_signage_policy import (
    GatewaySignagePolicy
)

from panda3d.core import Texture

from spatial.file_metadata_policy import (
    FileMetadataPolicy
)

from rendering.file_metadata_manager import (
    FileMetadataManager
)


class EnvironmentRendererTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.renderer = EnvironmentRenderer(
            parent=self.root
        )

        bounds = EnvironmentBounds(
            minimum_x=-50.0,
            maximum_x=50.0,
            minimum_y=-150.0,
            maximum_y=50.0
        )

        city = SimpleNamespace(
            blocks=(),
            streets=(),
            bounds=bounds
        )

        self.layout = SimpleNamespace(
            bounds=bounds,
            city=city,
            gateway_district=None,
            navigation_origin=(0.0, 0.0, 0.0)
        )


    def tearDown(self):

        self.renderer.destroy()

        self.root.removeNode()


    def create_gateway_item(
        self,
        gateway_type,
        name,
        destination_path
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


    def create_drive_hub_item(self):

        return self.create_gateway_item(

            gateway_type=GatewayType.DRIVE_HUB,

            name="Drive Hub",

            destination_path=None
        )


    def create_child_item(self):

        return self.create_gateway_item(

            gateway_type=GatewayType.CHILD_DIRECTORY,

            name="Documents",

            destination_path=r"C:\Documents"
        )


    def create_parent_item(self):

        return self.create_gateway_item(

            gateway_type=GatewayType.PARENT_DIRECTORY,

            name="C:",

            destination_path="C:\\"
        )


    def configure_gateway_district(
        self,
        gateway_items
    ):

        planner = GatewayDistrictPlanner(

            layout_properties=GatewayLayoutProperties()
        )

        district = planner.create_district(

            city_bounds=self.layout.city.bounds,

            gateway_items=gateway_items
        )

        city_bounds = self.layout.city.bounds

        self.layout.gateway_district = district

        self.layout.bounds = EnvironmentBounds(

            minimum_x=min(

                city_bounds.minimum_x,

                district.bounds.minimum_x
            ),

            maximum_x=max(

                city_bounds.maximum_x,

                district.bounds.maximum_x
            ),

            minimum_y=min(

                city_bounds.minimum_y,

                district.bounds.minimum_y
            ),

            maximum_y=max(

                city_bounds.maximum_y,

                district.bounds.maximum_y
            )
        )

        return district


    def test_initial_state(self):

        self.assertFalse(
            self.renderer.is_materialised
        )

        self.assertIsNone(
            self.renderer.layout
        )

        self.assertIsNone(
            self.renderer.ground_grid
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )

        self.assertIsNone(
            self.renderer.file_monoliths_node
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            0
        )

        self.assertIsNone(
            self.renderer.directory_gateways_node
        )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            0
        )


    def test_create_environment(self):

        self.renderer.create(
            self.layout
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertIs(
            self.renderer.layout,
            self.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_grid_dimensions(self):

        self.renderer.create(
            self.layout
        )

        grid = self.renderer.ground_grid

        self.assertAlmostEqual(
            grid.width,
            100.0
        )

        self.assertAlmostEqual(
            grid.depth,
            200.0
        )


    def test_grid_position(self):

        self.renderer.create(
            self.layout
        )

        position = (
            self.renderer.ground_grid.node.getPos(
                self.root
            )
        )

        self.assertAlmostEqual(
            position.getX(),
            0.0
        )

        self.assertAlmostEqual(
            position.getY(),
            -50.0
        )

        self.assertAlmostEqual(
            position.getZ(),
            0.0
        )


    def test_grid_parent(self):

        self.renderer.create(
            self.layout
        )

        grid_parent = (
            self.renderer.ground_grid.node.getParent()
        )

        self.assertEqual(
            grid_parent,
            self.renderer.node
        )


    def test_destroy_environment(self):

        self.renderer.create(
            self.layout
        )

        self.renderer.destroy()

        self.assertFalse(
            self.renderer.is_materialised
        )

        self.assertIsNone(
            self.renderer.node
        )

        self.assertIsNone(
            self.renderer.layout
        )

        self.assertIsNone(
            self.renderer.ground_grid
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )

        self.assertIsNone(
            self.renderer.file_monoliths_node
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            0
        )

        self.assertIsNone(
            self.renderer.directory_gateways_node
        )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            0
        )


    def test_repeated_destruction(self):

        self.renderer.create(
            self.layout
        )

        self.renderer.destroy()

        self.renderer.destroy()

        self.assertFalse(
            self.renderer.is_materialised
        )


    def test_recreate_environment(self):

        self.renderer.create(
            self.layout
        )

        self.renderer.destroy()

        self.renderer.create(
            self.layout
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_duplicate_creation_rejected(self):

        self.renderer.create(
            self.layout
        )

        with self.assertRaises(RuntimeError):

            self.renderer.create(
                self.layout
            )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_hide_environment(self):

        self.renderer.create(
            self.layout
        )

        self.renderer.hide()

        self.assertTrue(
            self.renderer.node.isHidden()
        )


    def test_show_environment(self):

        self.renderer.create(
            self.layout
        )

        self.renderer.hide()

        self.renderer.show()

        self.assertFalse(
            self.renderer.node.isHidden()
        )


    def test_independent_environments(self):

        second_renderer = EnvironmentRenderer(
            parent=self.root
        )

        try:

            self.renderer.create(
                self.layout
            )

            second_renderer.create(
                self.layout
            )

            self.assertEqual(
                self.root.getNumChildren(),
                2
            )

            self.renderer.destroy()

            self.assertTrue(
                second_renderer.is_materialised
            )

            self.assertEqual(
                self.root.getNumChildren(),
                1
            )

        finally:

            second_renderer.destroy()


    def test_failed_creation_cleanup(self):

        invalid_bounds = SimpleNamespace(
            width=0.0,
            depth=100.0,
            centre=(0.0, 0.0, 0.0)
        )

        invalid_layout = SimpleNamespace(
            bounds=invalid_bounds
        )

        with self.assertRaises(ValueError):

            self.renderer.create(
                invalid_layout
            )

        self.assertFalse(
            self.renderer.is_materialised
        )

        self.assertIsNone(
            self.renderer.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_invalid_grid_spacing(self):

        with self.assertRaises(ValueError):

            EnvironmentRenderer(
                parent=self.root,
                grid_spacing=0.0
            )


    def test_invalid_major_interval(self):

        with self.assertRaises(ValueError):

            EnvironmentRenderer(
                parent=self.root,
                grid_major_interval=0
            )


    def test_no_gateway_infrastructure_without_district(self):

        self.renderer.create(
            self.layout
        )

        self.assertIsNone(
            self.renderer.gateway_infrastructure
        )

        self.assertEqual(

            self.renderer.directory_gateway_count,

            0
        )


    def test_drive_hub_only_environment(self):

        self.configure_gateway_district(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.renderer.create(
            self.layout
        )

        self.assertTrue(
            self.renderer.is_materialised
        )

        self.assertEqual(

            self.renderer.directory_gateway_count,

            1
        )

        self.assertEqual(

            self.renderer.file_monolith_count,

            0
        )

        self.assertIsInstance(

            self.renderer.gateway_infrastructure,

            GatewayInfrastructure
        )


    def test_drive_hub_gateway_metadata_preserved(self):

        item = self.create_drive_hub_item()

        self.configure_gateway_district(

            gateway_items=(item,)
        )

        self.renderer.create(
            self.layout
        )

        gateway = self.renderer.get_directory_gateways()[0]

        self.assertIs(

            gateway.metadata,

            item.metadata
        )

        self.assertIsNone(
            gateway.metadata.destination_path
        )

        self.assertEqual(

            gateway.metadata.destination_location,

            EnvironmentLocation.drive_hub()
        )


    def test_drive_hub_and_child_gateways(self):

        self.configure_gateway_district(

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_child_item()
            )
        )

        self.renderer.create(
            self.layout
        )

        gateways = self.renderer.get_directory_gateways()

        self.assertEqual(

            len(gateways),

            2
        )

        gateway_types = {

            gateway.metadata.gateway_type

            for gateway in gateways
        }

        self.assertEqual(

            gateway_types,

            {

                GatewayType.DRIVE_HUB,

                GatewayType.CHILD_DIRECTORY
            }
        )


    def test_parent_and_child_gateways(self):

        self.configure_gateway_district(

            gateway_items=(

                self.create_parent_item(),

                self.create_child_item()
            )
        )

        self.renderer.create(
            self.layout
        )

        gateways = self.renderer.get_directory_gateways()

        self.assertEqual(

            len(gateways),

            2
        )

        gateway_types = {

            gateway.metadata.gateway_type

            for gateway in gateways
        }

        self.assertEqual(

            gateway_types,

            {

                GatewayType.PARENT_DIRECTORY,

                GatewayType.CHILD_DIRECTORY
            }
        )


    def test_gateway_infrastructure_district_preserved(self):

        district = self.configure_gateway_district(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.renderer.create(
            self.layout
        )

        infrastructure = (
            self.renderer.gateway_infrastructure
        )

        self.assertIs(

            infrastructure.district,

            district
        )

        self.assertIs(

            infrastructure.visual_properties,

            self.renderer.infrastructure_properties
        )


    def test_gateway_infrastructure_parent(self):

        self.configure_gateway_district(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.renderer.create(
            self.layout
        )

        infrastructure = (
            self.renderer.gateway_infrastructure
        )

        self.assertEqual(

            infrastructure.node.getParent(),

            self.renderer.node
        )


    def test_destroy_populated_gateway_district(self):

        self.configure_gateway_district(

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_child_item()
            )
        )

        self.renderer.create(
            self.layout
        )

        infrastructure = (
            self.renderer.gateway_infrastructure
        )

        infrastructure_node = infrastructure.node

        self.renderer.destroy()

        self.assertIsNone(
            self.renderer.gateway_infrastructure
        )

        self.assertIsNone(
            infrastructure.node
        )

        self.assertTrue(
            infrastructure_node.isEmpty()
        )

        self.assertEqual(

            self.renderer.directory_gateway_count,

            0
        )

        self.assertEqual(

            self.renderer.get_directory_gateways(),

            ()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_recreate_populated_gateway_district(self):

        self.configure_gateway_district(

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_child_item()
            )
        )

        self.renderer.create(
            self.layout
        )

        previous_infrastructure = (
            self.renderer.gateway_infrastructure
        )

        self.renderer.destroy()

        self.renderer.create(
            self.layout
        )

        self.assertIsNot(

            self.renderer.gateway_infrastructure,

            previous_infrastructure
        )

        self.assertIsNone(
            previous_infrastructure.node
        )

        self.assertEqual(

            self.renderer.directory_gateway_count,

            2
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_hide_and_show_gateway_infrastructure(self):

        self.configure_gateway_district(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.renderer.create(
            self.layout
        )

        infrastructure = (
            self.renderer.gateway_infrastructure
        )

        self.renderer.hide()

        self.assertTrue(
            infrastructure.node.isHidden()
        )

        self.renderer.show()

        self.assertFalse(
            infrastructure.node.isHidden()
        )



class EnvironmentRendererFileRenderingTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "file_rendering_test_root"
        )

        self.layout_engine = (
            BaseExplorerApp.create_layout_engine(
                None
            )
        )

        self.filesystem = SyntheticFilesystem(
            seed=42
        )

        self.files = self.filesystem.create_files(
            20
        )

        self.layout = self.layout_engine.create_layout(
            files=self.files,
            gateway_items=()
        )

        self.renderers = []

        self._metadata_texture_mocks = None


    def tearDown(self):

        try:

            for renderer in reversed(
                self.renderers
            ):

                renderer.destroy()

        finally:

            self.root.removeNode()


    def create_renderer(
        self,
        **configuration
    ):

        renderer = EnvironmentRenderer(
            parent=self.root,
            **configuration
        )

        self.renderers.append(
            renderer
        )

        return renderer


    def create_batched_renderer(self):

        return self.create_renderer(
            file_rendering_mode=FileRenderingMode.BATCHED
        )



    @staticmethod
    def create_test_metadata_texture(
        texture_generator
    ):

        texture = Texture(
            "test_file_metadata_texture"
        )

        texture.setup2dTexture(

            2,

            2,

            Texture.T_unsigned_byte,

            Texture.F_rgb8
        )

        texture.setRamImageAs(

            bytes([255] * 12),

            "RGB"
        )

        return texture


    def mock_metadata_textures(self):

        if self._metadata_texture_mocks is not None:

            return self._metadata_texture_mocks

        vertical_patch = patch(

            "rendering.file_metadata_surface."
            "FileMetadataTexture.create_vertical_texture",

            autospec=True,

            side_effect=self.create_test_metadata_texture
        )

        top_patch = patch(

            "rendering.file_metadata_surface."
            "FileMetadataTexture.create_top_texture",

            autospec=True,

            side_effect=self.create_test_metadata_texture
        )

        vertical_mock = vertical_patch.start()

        self.addCleanup(
            vertical_patch.stop
        )

        top_mock = top_patch.start()

        self.addCleanup(
            top_patch.stop
        )

        self._metadata_texture_mocks = (

            vertical_mock,

            top_mock
        )

        return self._metadata_texture_mocks


    def create_dynamic_renderer(
        self,
        **configuration
    ):

        self.mock_metadata_textures()

        renderer = self.create_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            enable_dynamic_metadata=True,

            **configuration
        )

        return renderer


    def create_metadata_camera(
        self,
        renderer
    ):

        block = renderer.layout.city.blocks[0]

        placement = block.get_world_file_placements()[0]

        x, y, z = placement.position

        height = placement.visual_properties.height

        camera = self.root.attachNewNode(
            "metadata_test_camera"
        )

        camera.setPos(

            renderer.node,

            x,

            y,

            z + height / 2.0
        )

        self.addCleanup(
            camera.removeNode
        )

        return camera


    def create_combined_dynamic_renderer(self):

        gateways = self.filesystem.create_gateways(

            count=5,

            include_parent=True,

            include_drive=False
        )

        layout = self.layout_engine.create_layout(

            files=self.files,

            gateway_items=gateways
        )

        renderer = self.create_dynamic_renderer(

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )

        renderer.create(
            layout
        )

        return renderer


    def test_dynamic_metadata_environments_are_independent(self):

        first = self.create_dynamic_renderer()

        second = self.create_dynamic_renderer()

        first.create(
            self.layout
        )

        second.create(
            self.layout
        )

        first_camera = self.create_metadata_camera(
            first
        )

        second_camera = self.create_metadata_camera(
            second
        )

        first.update_file_metadata(

            camera=first_camera,

            current_time=0.0
        )

        self.assertEqual(
            first.materialised_file_metadata_count,
            1
        )

        self.assertEqual(
            second.materialised_file_metadata_count,
            0
        )

        self.assertIsNot(

            first.file_metadata_manager,

            second.file_metadata_manager
        )

        second.update_file_metadata(

            camera=second_camera,

            current_time=0.0
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(
            second.materialised_file_metadata_count,
            1
        )


    def test_dynamic_and_untextured_environments_are_independent(self):

        first = self.create_dynamic_renderer()

        second = self.create_batched_renderer()

        first.create(
            self.layout
        )

        second.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            first
        )

        first.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            first.materialised_file_metadata_count,
            1
        )

        self.assertEqual(
            second.materialised_file_metadata_count,
            0
        )

        self.assertIsNone(
            second.file_metadata_manager
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(

            second.file_monolith_count,

            len(self.files)
        )


    def test_combined_dynamic_managers_created(self):

        renderer = self.create_combined_dynamic_renderer()

        self.assertTrue(
            renderer.uses_dynamic_file_metadata
        )

        self.assertTrue(
            renderer.uses_dynamic_gateway_signage
        )

        self.assertIsInstance(

            renderer.file_metadata_manager,

            FileMetadataManager
        )

        self.assertIsInstance(

            renderer.gateway_signage_manager,

            GatewaySignageManager
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_file_metadata_update_independent_of_gateway_signage(self):

        renderer = self.create_combined_dynamic_renderer()

        camera = self.create_metadata_camera(
            renderer
        )

        signage_manager = (
            renderer.gateway_signage_manager
        )

        with patch.object(

            signage_manager,

            "update",

            wraps=signage_manager.update
        ) as update:

            renderer.update_file_metadata(

                camera=camera,

                current_time=0.0
            )

        update.assert_not_called()

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_gateway_signage_update_independent_of_file_metadata(self):

        renderer = self.create_combined_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        camera = self.root.attachNewNode(
            "gateway_metadata_test_camera"
        )

        self.addCleanup(
            camera.removeNode
        )

        camera.setPos(

            renderer.directory_gateways_node,

            *gateway.position
        )

        metadata_manager = (
            renderer.file_metadata_manager
        )

        with patch.object(

            metadata_manager,

            "update",

            wraps=metadata_manager.update
        ) as update:

            renderer.update_gateway_signage(

                camera=camera,

                current_time=0.0
            )

        update.assert_not_called()

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            1
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )


    def test_both_dynamic_resource_types_materialised(self):

        renderer = self.create_combined_dynamic_renderer()

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        gateway = renderer.get_directory_gateways()[0]

        camera.setPos(

            renderer.directory_gateways_node,

            *gateway.position
        )

        renderer.update_gateway_signage(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            1
        )


    def test_combined_dynamic_environment_destruction(self):

        renderer = self.create_combined_dynamic_renderer()

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        gateway = renderer.get_directory_gateways()[0]

        camera.setPos(

            renderer.directory_gateways_node,

            *gateway.position
        )

        renderer.update_gateway_signage(

            camera=camera,

            current_time=0.0
        )

        metadata_manager = (
            renderer.file_metadata_manager
        )

        signage_manager = (
            renderer.gateway_signage_manager
        )

        renderer.destroy()

        self.assertTrue(
            metadata_manager.is_destroyed
        )

        self.assertTrue(
            signage_manager.is_destroyed
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )

        self.assertFalse(
            renderer.is_materialised
        )


    def test_failed_metadata_destruction_preserves_gateway_resources(self):

        renderer = self.create_combined_dynamic_renderer()

        metadata_manager = (
            renderer.file_metadata_manager
        )

        signage_manager = (
            renderer.gateway_signage_manager
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        gateway_count = renderer.directory_gateway_count

        with patch.object(

            metadata_manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated metadata destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        self.assertIs(

            renderer.gateway_signage_manager,

            signage_manager
        )

        self.assertFalse(
            signage_manager.is_destroyed
        )

        self.assertTrue(
            structure_renderer.is_materialised
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            gateway_count
        )

        renderer.destroy()

        self.assertTrue(
            metadata_manager.is_destroyed
        )

        self.assertTrue(
            signage_manager.is_destroyed
        )


    def test_failed_destruction_suspends_both_dynamic_updates(self):

        renderer = self.create_combined_dynamic_renderer()

        metadata_manager = (
            renderer.file_metadata_manager
        )

        signage_manager = (
            renderer.gateway_signage_manager
        )

        with patch.object(

            metadata_manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated metadata destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        with patch.object(

            metadata_manager,

            "update",

            wraps=metadata_manager.update
        ) as metadata_update:

            with patch.object(

                signage_manager,

                "update",

                wraps=signage_manager.update
            ) as signage_update:

                metadata_result = (
                    renderer.update_file_metadata(

                        camera=None,

                        current_time=0.0
                    )
                )

                signage_result = (
                    renderer.update_gateway_signage(

                        camera=None,

                        current_time=0.0
                    )
                )

        metadata_update.assert_not_called()

        signage_update.assert_not_called()

        self.assertIsNone(
            metadata_result
        )

        self.assertIsNone(
            signage_result
        )


    def test_default_rendering_mode(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.file_rendering_mode,
            FileRenderingMode.INDIVIDUAL
        )

        self.assertFalse(
            renderer.uses_batched_file_rendering
        )

        self.assertTrue(
            renderer.include_metadata_textures
        )


    def test_batched_rendering_defaults(self):

        renderer = self.create_batched_renderer()

        self.assertTrue(
            renderer.uses_batched_file_rendering
        )

        self.assertFalse(
            renderer.include_metadata_textures
        )


    def test_individual_untextured_configuration(self):

        renderer = self.create_renderer(
            include_metadata_textures=False
        )

        self.assertFalse(
            renderer.uses_batched_file_rendering
        )

        self.assertFalse(
            renderer.include_metadata_textures
        )


    def test_invalid_rendering_mode(self):

        with self.assertRaises(ValueError):

            self.create_renderer(
                file_rendering_mode="batched"
            )


    def test_invalid_metadata_configuration(self):

        with self.assertRaises(ValueError):

            self.create_renderer(
                include_metadata_textures="false"
            )


    def test_batched_metadata_textures_rejected(self):

        with self.assertRaises(ValueError):

            self.create_renderer(
                file_rendering_mode=FileRenderingMode.BATCHED,
                include_metadata_textures=True
            )


    def test_initial_batched_state(self):

        renderer = self.create_batched_renderer()

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_geometry_root
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertFalse(
            renderer.is_materialised
        )


    def test_individual_textured_rendering(self):

        renderer = self.create_renderer()

        renderer.create(
            self.layout
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(self.files)
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIs(
            renderer.file_geometry_root,
            renderer.file_monoliths_node
        )

        for monolith in renderer.file_monoliths:

            self.assertIsNotNone(
                monolith.metadata
            )

            self.assertIsNotNone(
                monolith.vertical_texture
            )

            self.assertIsNotNone(
                monolith.top_texture
            )


    def test_individual_untextured_rendering(self):

        renderer = self.create_renderer(
            include_metadata_textures=False
        )

        renderer.create(
            self.layout
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(self.files)
        )

        for monolith in renderer.file_monoliths:

            self.assertIsNone(
                monolith.metadata
            )

            self.assertIsNone(
                monolith.vertical_texture
            )

            self.assertIsNone(
                monolith.top_texture
            )


    def test_batched_environment_creation(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertIsInstance(
            renderer.batched_file_renderer,
            BatchedFileRenderer
        )

        self.assertTrue(
            renderer.batched_file_renderer.is_materialised
        )

        self.assertIs(
            renderer.batched_file_renderer.city_layout,
            self.layout.city
        )


    def test_batched_file_count(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(self.files)
        )

        self.assertEqual(
            renderer.batched_file_renderer.materialised_file_count,
            len(self.files)
        )


    def test_batched_renderer_does_not_create_individual_monoliths(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertEqual(
            len(renderer.file_monoliths),
            0
        )

        self.assertIsNone(
            renderer.file_monoliths_node
        )


    def test_batched_geometry_root(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertIs(
            renderer.file_geometry_root,
            renderer.batched_file_renderer.node
        )

        self.assertEqual(
            renderer.file_geometry_root.getParent(),
            renderer.node
        )


    def test_batched_geometry_node_count(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        geometry_nodes = (
            renderer.file_geometry_root.findAllMatches(
                "**/+GeomNode"
            )
        )

        expected_count = (
            self.layout.city.block_count * 2
        )

        self.assertEqual(
            geometry_nodes.getNumPaths(),
            expected_count
        )

        self.assertEqual(
            renderer.batched_file_renderer.geometry_node_count,
            expected_count
        )


    def test_empty_batched_environment(self):

        layout = self.layout_engine.create_layout(
            files=(),
            gateway_items=()
        )

        renderer = self.create_batched_renderer()

        renderer.create(
            layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertEqual(
            renderer.batched_file_renderer.block_count,
            0
        )

        self.assertEqual(
            renderer.batched_file_renderer.geometry_node_count,
            0
        )

        self.assertIsNotNone(
            renderer.file_geometry_root
        )


    def test_hide_and_show_batched_environment(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        renderer.hide()

        self.assertTrue(
            renderer.file_geometry_root.isHidden()
        )

        renderer.show()

        self.assertFalse(
            renderer.file_geometry_root.isHidden()
        )


    def test_batched_environment_destruction(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        batch = renderer.batched_file_renderer

        renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertFalse(
            batch.is_materialised
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_geometry_root
        )

        self.assertIsNone(
            renderer.layout
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_repeated_batched_environment_destruction(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        renderer.destroy()

        renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_batched_environment_recreation(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        previous_batch = renderer.batched_file_renderer

        renderer.destroy()

        renderer.create(
            self.layout
        )

        self.assertIsNot(
            renderer.batched_file_renderer,
            previous_batch
        )

        self.assertFalse(
            previous_batch.is_materialised
        )

        self.assertTrue(
            renderer.batched_file_renderer.is_materialised
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(self.files)
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_duplicate_batched_creation_rejected(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        batch = renderer.batched_file_renderer

        with self.assertRaises(RuntimeError):

            renderer.create(
                self.layout
            )

        self.assertIs(
            renderer.batched_file_renderer,
            batch
        )

        self.assertTrue(
            batch.is_materialised
        )


    def test_independent_rendering_modes(self):

        individual = self.create_renderer(
            include_metadata_textures=False
        )

        batched = self.create_batched_renderer()

        individual.create(
            self.layout
        )

        batched.create(
            self.layout
        )

        self.assertEqual(
            individual.file_monolith_count,
            batched.file_monolith_count
        )

        self.assertEqual(
            self.root.getNumChildren(),
            2
        )

        individual.destroy()

        self.assertTrue(
            batched.is_materialised
        )

        self.assertEqual(
            batched.file_monolith_count,
            len(self.files)
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_batched_creation_failure_cleanup(self):

        renderer = self.create_batched_renderer()

        with patch(
            "rendering.environment_renderer.BatchedFileRenderer",
            side_effect=RuntimeError(
                "Simulated batch creation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_geometry_root
        )

        self.assertIsNone(
            renderer.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_failure_after_batch_creation_cleanup(self):

        renderer = self.create_batched_renderer()

        with patch.object(
            renderer,
            "create_directory_gateways",
            side_effect=RuntimeError(
                "Simulated gateway creation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_geometry_root
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_batched_environment_with_gateways(self):

        gateways = self.filesystem.create_gateways(
            count=5,
            include_parent=True,
            include_drive=False
        )

        layout = self.layout_engine.create_layout(
            files=self.files,
            gateway_items=gateways
        )

        renderer = self.create_batched_renderer()

        renderer.create(
            layout
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(self.files)
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            len(gateways)
        )

        self.assertEqual(
            len(renderer.get_directory_gateways()),
            len(gateways)
        )

        self.assertIsNotNone(
            renderer.gateway_infrastructure
        )

        self.assertTrue(
            renderer.batched_file_renderer.is_materialised
        )


    def test_individual_and_batched_geometry_comparison(self):

        individual = self.create_renderer(
            include_metadata_textures=False
        )

        batched = self.create_batched_renderer()

        individual.create(
            self.layout
        )

        batched.create(
            self.layout
        )

        individual_geometry = (
            individual.file_geometry_root.findAllMatches(
                "**/+GeomNode"
            )
        )

        batched_geometry = (
            batched.file_geometry_root.findAllMatches(
                "**/+GeomNode"
            )
        )

        self.assertEqual(
            individual_geometry.getNumPaths(),
            len(self.files) * 4
        )

        self.assertEqual(
            batched_geometry.getNumPaths(),
            self.layout.city.block_count * 2
        )

        self.assertLess(
            batched_geometry.getNumPaths(),
            individual_geometry.getNumPaths()
        )



    def test_dynamic_file_metadata_disabled_by_default(self):

        renderer = self.create_renderer()

        self.assertFalse(
            renderer.uses_dynamic_file_metadata
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )


    def test_batched_dynamic_metadata_disabled_by_default(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertFalse(
            renderer.uses_dynamic_file_metadata
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )


    def test_default_file_metadata_policy(self):

        renderer = self.create_renderer()

        self.assertEqual(

            renderer.file_metadata_policy,

            FileMetadataPolicy()
        )


    def test_dynamic_metadata_configuration(self):

        renderer = self.create_dynamic_renderer()

        self.assertTrue(
            renderer.uses_batched_file_rendering
        )

        self.assertTrue(
            renderer.uses_dynamic_file_metadata
        )

        self.assertFalse(
            renderer.include_metadata_textures
        )


    def test_invalid_dynamic_metadata_configuration(self):

        values = (

            None,

            0,

            1,

            "true",

            "false"
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_renderer(

                        file_rendering_mode=(
                            FileRenderingMode.BATCHED
                        ),

                        enable_dynamic_metadata=value
                    )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_individual_dynamic_metadata_rejected(self):

        for include_textures in (None, True, False):

            with self.subTest(
                include_textures=include_textures
            ):

                with self.assertRaises(ValueError):

                    self.create_renderer(

                        file_rendering_mode=(
                            FileRenderingMode.INDIVIDUAL
                        ),

                        include_metadata_textures=(
                            include_textures
                        ),

                        enable_dynamic_metadata=True
                    )


    def test_dynamic_and_eager_file_metadata_rejected(self):

        with self.assertRaises(ValueError):

            self.create_renderer(

                file_rendering_mode=FileRenderingMode.BATCHED,

                include_metadata_textures=True,

                enable_dynamic_metadata=True
            )


    def test_invalid_file_metadata_policy(self):

        with self.assertRaises(TypeError):

            self.create_renderer(
                file_metadata_policy={}
            )


    def test_invalid_enabled_file_metadata_policy(self):

        with self.assertRaises(TypeError):

            self.create_dynamic_renderer(
                file_metadata_policy={}
            )


    def test_file_metadata_policy_propagation(self):

        policy = FileMetadataPolicy(

            activation_distance=15.0,

            release_distance=25.0
        )

        renderer = self.create_dynamic_renderer(
            file_metadata_policy=policy
        )

        renderer.create(
            self.layout
        )

        self.assertIs(

            renderer.file_metadata_policy,

            policy
        )

        self.assertIs(

            renderer.batched_file_renderer.file_metadata_policy,

            policy
        )

        self.assertIs(

            renderer.file_metadata_manager.policy,

            policy
        )



    def test_dynamic_file_metadata_manager_creation(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        self.assertIsInstance(

            renderer.file_metadata_manager,

            FileMetadataManager
        )

        self.assertIs(

            renderer.file_metadata_manager,

            renderer.batched_file_renderer.file_metadata_manager
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(

            renderer.file_monolith_count,

            len(self.files)
        )


    def test_dynamic_file_metadata_initially_empty(self):

        renderer = self.create_dynamic_renderer()

        vertical_mock, top_mock = (
            self.mock_metadata_textures()
        )

        renderer.create(
            self.layout
        )

        self.assertEqual(
            renderer.resident_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.visible_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_texture_count,
            0
        )

        vertical_mock.assert_not_called()

        top_mock.assert_not_called()


    def test_empty_dynamic_metadata_environment(self):

        layout = self.layout_engine.create_layout(

            files=(),

            gateway_items=()
        )

        renderer = self.create_dynamic_renderer()

        renderer.create(
            layout
        )

        selection = renderer.update_file_metadata(

            camera=self.root,

            current_time=0.0
        )

        self.assertIsNotNone(
            renderer.file_metadata_manager
        )

        self.assertFalse(
            selection.has_changes
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )


    def test_disabled_file_metadata_update(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        result = renderer.update_file_metadata(

            camera=None,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )


    def test_file_metadata_update_before_creation(self):

        renderer = self.create_dynamic_renderer()

        result = renderer.update_file_metadata(

            camera=None,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )


    def test_file_metadata_update_delegation(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        batch = renderer.batched_file_renderer

        with patch.object(

            batch,

            "update_file_metadata",

            wraps=batch.update_file_metadata
        ) as update:

            selection = renderer.update_file_metadata(

                camera=camera,

                current_time=0.0
            )

        update.assert_called_once_with(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            selection.creation_count,
            1
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )


    def test_file_metadata_update_with_transformed_environment(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        renderer.node.setPos(

            1000.0,

            2000.0,

            500.0
        )

        renderer.node.setH(
            90.0
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )


    def test_file_metadata_release_after_movement(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        camera.setPos(

            1000000.0,

            1000000.0,

            1000000.0
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.1
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_texture_count,
            0
        )

        self.assertEqual(

            renderer.file_metadata_statistics.successful_releases,

            1
        )


    def test_disabled_file_metadata_statistics(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertEqual(
            renderer.resident_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.visible_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_vertex_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_triangle_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_texture_count,
            0
        )

        self.assertIsNone(
            renderer.file_metadata_statistics
        )


    def test_dynamic_file_metadata_statistics(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.resident_file_metadata_count,
            1
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )

        self.assertEqual(
            renderer.visible_file_metadata_count,
            1
        )

        self.assertEqual(
            renderer.file_metadata_geometry_node_count,
            2
        )

        self.assertEqual(
            renderer.file_metadata_vertex_count,
            20
        )

        self.assertEqual(
            renderer.file_metadata_triangle_count,
            10
        )

        self.assertEqual(
            renderer.file_metadata_texture_count,
            2
        )

        self.assertEqual(

            renderer.file_metadata_statistics.successful_creations,

            1
        )


    def test_file_metadata_statistics_are_snapshots(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        statistics = renderer.file_metadata_statistics

        statistics.successful_creations = 100

        self.assertEqual(

            renderer.file_metadata_statistics.successful_creations,

            0
        )


    def test_file_metadata_geometry_accounting(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        batch = renderer.batched_file_renderer

        original_count = batch.geometry_node_count

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        geometry_nodes = (
            renderer.file_geometry_root.findAllMatches(
                "**/+GeomNode"
            )
        )

        expected_count = (

            original_count

            + renderer.file_metadata_geometry_node_count
        )

        self.assertEqual(

            batch.geometry_node_count,

            original_count
        )

        self.assertEqual(

            geometry_nodes.getNumPaths(),

            expected_count
        )

        self.assertEqual(

            batch.total_geometry_node_count,

            expected_count
        )


    def test_file_metadata_preserves_logical_file_count(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(

            renderer.file_monolith_count,

            len(self.files)
        )

        self.assertEqual(
            len(renderer.file_monoliths),
            0
        )

        self.assertIsNone(
            renderer.file_monoliths_node
        )



    def test_hidden_environment_skips_file_metadata_updates(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        renderer.hide()

        batch = renderer.batched_file_renderer

        with patch.object(

            batch,

            "update_file_metadata",

            wraps=batch.update_file_metadata
        ) as update:

            result = renderer.update_file_metadata(

                camera=None,

                current_time=0.0
            )

        update.assert_not_called()

        self.assertIsNone(
            result
        )


    def test_hidden_environment_parent_skips_metadata_updates(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        self.root.hide()

        result = renderer.update_file_metadata(

            camera=None,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )

        self.assertEqual(
            renderer.resident_file_metadata_count,
            0
        )


    def test_hide_preserves_file_metadata_resources(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.hide()

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )

        self.assertEqual(
            renderer.visible_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_texture_count,
            2
        )


    def test_show_restores_file_metadata_visibility(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.hide()

        renderer.show()

        self.assertEqual(
            renderer.visible_file_metadata_count,
            1
        )

        self.assertEqual(

            renderer.file_metadata_statistics.successful_creations,

            1
        )


    def test_file_metadata_updates_resume_after_show(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.hide()

        renderer.update_file_metadata(

            camera=camera,

            current_time=10.0
        )

        renderer.show()

        renderer.update_file_metadata(

            camera=camera,

            current_time=20.0
        )

        self.assertEqual(

            renderer.file_metadata_statistics.completed_updates,

            2
        )



    def test_environment_destruction_releases_file_metadata(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        manager = renderer.file_metadata_manager

        file_id = manager.get_materialised_file_ids()[0]

        surface = manager.get_metadata_surface(
            file_id
        )

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertFalse(
            surface.is_materialised
        )

        self.assertIsNone(
            surface.vertical_texture
        )

        self.assertIsNone(
            surface.top_texture
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertFalse(
            renderer.is_materialised
        )


    def test_environment_destruction_resets_metadata_statistics(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.destroy()

        self.assertEqual(
            renderer.resident_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.visible_file_metadata_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_vertex_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_triangle_count,
            0
        )

        self.assertEqual(
            renderer.file_metadata_texture_count,
            0
        )

        self.assertIsNone(
            renderer.file_metadata_statistics
        )


    def test_file_metadata_update_after_environment_destruction(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        renderer.destroy()

        result = renderer.update_file_metadata(

            camera=None,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )


    def test_dynamic_metadata_environment_recreation(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=100.0
        )

        previous_manager = (
            renderer.file_metadata_manager
        )

        renderer.destroy()

        renderer.create(
            self.layout
        )

        self.assertTrue(
            previous_manager.is_destroyed
        )

        self.assertIsNot(

            renderer.file_metadata_manager,

            previous_manager
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            0
        )

        self.assertEqual(

            renderer.file_metadata_statistics.completed_updates,

            0
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.materialised_file_metadata_count,
            1
        )


    def test_recreation_preserves_file_metadata_policy(self):

        policy = FileMetadataPolicy(

            activation_distance=10.0,

            release_distance=20.0
        )

        renderer = self.create_dynamic_renderer(
            file_metadata_policy=policy
        )

        renderer.create(
            self.layout
        )

        renderer.destroy()

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.uses_dynamic_file_metadata
        )

        self.assertIs(

            renderer.file_metadata_manager.policy,

            policy
        )


    def test_repeated_dynamic_metadata_environment_destruction(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        manager = renderer.file_metadata_manager

        renderer.destroy()

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_file_metadata_manager_creation_failure_cleanup(self):

        renderer = self.create_dynamic_renderer()

        with patch(

            "rendering.file_metadata_manager.FileMetadataManager",

            side_effect=RuntimeError(
                "Simulated metadata manager creation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )

        self.assertIsNone(
            renderer.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_failure_after_metadata_manager_creation(self):

        renderer = self.create_dynamic_renderer()

        managers = []

        def fail_gateway_creation():

            managers.append(
                renderer.file_metadata_manager
            )

            raise RuntimeError(
                "Simulated gateway creation failure."
            )

        with patch.object(

            renderer,

            "create_directory_gateways",

            side_effect=fail_gateway_creation
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertEqual(
            len(managers),
            1
        )

        self.assertTrue(
            managers[0].is_destroyed
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_failed_metadata_destruction_preserves_batch(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        batch = renderer.batched_file_renderer

        manager = renderer.file_metadata_manager

        original_node = renderer.node

        with patch.object(

            manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated metadata destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        self.assertIs(

            renderer.batched_file_renderer,

            batch
        )

        self.assertIs(

            renderer.file_metadata_manager,

            manager
        )

        self.assertIs(

            renderer.node,

            original_node
        )

        self.assertTrue(
            batch.is_materialised
        )

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertFalse(
            renderer.is_materialised
        )


    def test_failed_surface_destruction_can_be_retried(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        camera = self.create_metadata_camera(
            renderer
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        manager = renderer.file_metadata_manager

        file_id = manager.get_materialised_file_ids()[0]

        surface = manager.get_metadata_surface(
            file_id
        )

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated surface destruction failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                with self.assertRaises(RuntimeError):

                    renderer.destroy()

        self.assertIs(

            renderer.file_metadata_manager,

            manager
        )

        self.assertEqual(
            renderer.resident_file_metadata_count,
            1
        )

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertFalse(
            surface.is_materialised
        )

        self.assertIsNone(
            renderer.node
        )


    def test_failed_destruction_suspends_metadata_updates(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        manager = renderer.file_metadata_manager

        with patch.object(

            manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated metadata destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        batch = renderer.batched_file_renderer

        with patch.object(

            batch,

            "update_file_metadata",

            wraps=batch.update_file_metadata
        ) as update:

            result = renderer.update_file_metadata(

                camera=None,

                current_time=0.0
            )

        update.assert_not_called()

        self.assertIsNone(
            result
        )


    def test_failed_destruction_prevents_environment_recreation(self):

        renderer = self.create_dynamic_renderer()

        renderer.create(
            self.layout
        )

        manager = renderer.file_metadata_manager

        with patch.object(

            manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated metadata destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        with self.assertRaises(RuntimeError):

            renderer.create(
                self.layout
            )

        self.assertIs(

            renderer.file_metadata_manager,

            manager
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


class EnvironmentRendererGatewayRenderingTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "gateway_rendering_test_root"
        )

        self.layout_engine = (
            BaseExplorerApp.create_layout_engine(
                None
            )
        )

        self.filesystem = SyntheticFilesystem(
            seed=42
        )

        self.files = self.filesystem.create_files(
            20
        )

        self.gateway_items = (
            self.filesystem.create_gateways(
                count=12,
                include_parent=True,
                include_drive=False
            )
        )

        self.layout = self.layout_engine.create_layout(
            files=self.files,
            gateway_items=self.gateway_items
        )

        self.renderers = []


    def tearDown(self):

        try:

            for renderer in reversed(
                self.renderers
            ):

                renderer.destroy()

        finally:

            self.root.removeNode()


    def create_renderer(
        self,
        **configuration
    ):

        configuration.setdefault(
            "include_metadata_textures",
            False
        )

        renderer = EnvironmentRenderer(
            parent=self.root,
            **configuration
        )

        self.renderers.append(
            renderer
        )

        return renderer


    def create_batched_renderer(
        self,
        **configuration
    ):

        return self.create_renderer(

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            **configuration
        )


    def get_geometry_count(
        self,
        node
    ):

        geometry = node.findAllMatches(
            "**/+GeomNode"
        )

        return geometry.getNumPaths()


    def assert_structure_present(
        self,
        gateway
    ):

        self.assertTrue(
            gateway.include_structure
        )

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )


    def assert_structure_absent(
        self,
        gateway
    ):

        self.assertFalse(
            gateway.include_structure
        )

        self.assertIsNone(
            gateway.left_pillar
        )

        self.assertIsNone(
            gateway.right_pillar
        )

        self.assertIsNone(
            gateway.header
        )


    def assert_environment_released(
        self,
        renderer
    ):

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.node
        )

        self.assertIsNone(
            renderer.layout
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )

        self.assertIsNone(
            renderer.gateway_geometry_root
        )

        self.assertIsNone(
            renderer.directory_gateways_node
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_geometry_root
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            0
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertEqual(
            renderer.get_directory_gateways(),
            ()
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_default_gateway_rendering_mode(self):

        renderer = self.create_renderer()

        self.assertEqual(

            renderer.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )

        self.assertFalse(
            renderer.uses_batched_gateway_structure_rendering
        )


    def test_explicit_individual_gateway_rendering_mode(self):

        renderer = self.create_renderer(

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            )
        )

        self.assertFalse(
            renderer.uses_batched_gateway_structure_rendering
        )


    def test_batched_gateway_rendering_mode(self):

        renderer = self.create_batched_renderer()

        self.assertEqual(

            renderer.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.BATCHED
        )

        self.assertTrue(
            renderer.uses_batched_gateway_structure_rendering
        )


    def test_invalid_gateway_rendering_mode(self):

        values = (

            None,

            "individual",

            "batched",

            True,

            1,

            FileRenderingMode.BATCHED
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_renderer(
                        gateway_structure_rendering_mode=value
                    )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_initial_batched_gateway_state(self):

        renderer = self.create_batched_renderer()

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertIsNone(
            renderer.gateway_geometry_root
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            0
        )

        self.assertFalse(
            renderer.is_materialised
        )


    def test_individual_gateway_environment(self):

        renderer = self.create_renderer()

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            self.layout.gateway_count
        )

        for gateway in renderer.get_directory_gateways():

            self.assert_structure_present(
                gateway
            )


    def test_individual_gateway_geometry_count(self):

        renderer = self.create_renderer()

        renderer.create(
            self.layout
        )

        expected_count = (
            self.layout.gateway_count * 16
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            expected_count
        )


    def test_batched_gateway_environment(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertIsInstance(

            renderer.gateway_structure_renderer,

            GatewayStructureRenderer
        )

        self.assertTrue(
            renderer.gateway_structure_renderer.is_materialised
        )


    def test_batched_gateway_district_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        self.assertIs(

            structure_renderer.gateway_district,

            self.layout.gateway_district
        )


    def test_batched_gateway_count(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            self.layout.gateway_count
        )

        self.assertEqual(

            structure_renderer.gateway_count,

            self.layout.gateway_count
        )

        self.assertEqual(

            structure_renderer.materialised_gateway_count,

            self.layout.gateway_count
        )


    def test_batched_gateway_batch_count(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        self.assertEqual(
            structure_renderer.batch_count,
            3
        )

        self.assertEqual(
            structure_renderer.batch_renderer_count,
            3
        )


    def test_batched_gateway_structure_geometry_count(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        expected_count = (
            structure_renderer.batch_count * 2
        )

        self.assertEqual(

            structure_renderer.geometry_node_count,

            expected_count
        )

        self.assertEqual(

            self.get_geometry_count(
                structure_renderer.node
            ),

            expected_count
        )


    def test_batched_gateway_structure_not_duplicated(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        for gateway in renderer.get_directory_gateways():

            self.assert_structure_absent(
                gateway
            )

            self.assertEqual(

                self.get_geometry_count(
                    gateway.node
                ),

                4
            )


    def test_batched_gateway_total_geometry_count(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        expected_count = (

            self.layout.gateway_count * 4

            + structure_renderer.batch_count * 2
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            expected_count
        )

        self.assertEqual(
            expected_count,
            58
        )


    def test_gateway_geometry_root(self):

        for mode in GatewayStructureRenderingMode:

            with self.subTest(mode=mode):

                renderer = self.create_renderer(
                    gateway_structure_rendering_mode=mode
                )

                renderer.create(
                    self.layout
                )

                self.assertIs(

                    renderer.gateway_geometry_root,

                    renderer.directory_gateways_node
                )

                self.assertEqual(

                    renderer.gateway_geometry_root.getParent(),

                    renderer.node
                )

                renderer.destroy()


    def test_structure_renderer_parent(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        self.assertEqual(

            structure_renderer.node.getParent(),

            renderer.directory_gateways_node
        )


    def test_logical_gateway_types_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        gateways = renderer.get_directory_gateways()

        self.assertIsInstance(
            gateways,
            tuple
        )

        for gateway in gateways:

            self.assertIsInstance(
                gateway,
                DirectoryGateway
            )


    def test_logical_gateway_order_and_metadata_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        gateways = renderer.get_directory_gateways()

        placements = (
            self.layout.gateway_district.placements
        )

        self.assertEqual(
            len(gateways),
            len(placements)
        )

        for gateway, placement in zip(
            gateways,
            placements
        ):

            self.assertIs(

                gateway.metadata,

                placement.metadata
            )

            self.assertIs(

                gateway.visual_properties,

                placement.visual_properties
            )


    def test_logical_gateway_transforms_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        gateways = renderer.get_directory_gateways()

        placements = (
            self.layout.gateway_district.placements
        )

        for gateway, placement in zip(
            gateways,
            placements
        ):

            self.assertEqual(

                gateway.position,

                placement.position
            )

            self.assertEqual(

                gateway.heading,

                placement.heading
            )

            for actual, expected in zip(
                gateway.node.getPos(),
                placement.position
            ):

                self.assertAlmostEqual(
                    actual,
                    expected,
                    places=4
                )

            self.assertAlmostEqual(

                gateway.node.getH(),

                placement.heading
            )


    def test_gateway_animation_phases_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        for index, gateway in enumerate(
            renderer.get_directory_gateways()
        ):

            expected_phase = (
                index * 1.5
            )

            self.assertEqual(

                gateway.animation_phase,

                expected_phase
            )

            self.assertEqual(

                gateway.energy_field.animation_phase,

                expected_phase
            )


    def test_gateway_signage_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        for gateway in renderer.get_directory_gateways():

            self.assertIsNotNone(
                gateway.signage
            )

            self.assertEqual(

                gateway.signage.node.getParent(),

                gateway.node
            )

            self.assertEqual(

                self.get_geometry_count(
                    gateway.signage.node
                ),

                3
            )


    def test_gateway_energy_fields_preserved(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        for gateway in renderer.get_directory_gateways():

            self.assertIsNotNone(
                gateway.energy_field
            )

            self.assertEqual(

                gateway.energy_field.node.getParent(),

                gateway.node
            )

            self.assertEqual(

                self.get_geometry_count(
                    gateway.energy_field.node
                ),

                1
            )


    def test_gateway_energy_configuration_preserved(self):

        properties = GatewayEnergyProperties(
            opacity=0.5,
            animation_speed=2.0
        )

        renderer = self.create_batched_renderer(
            gateway_energy_properties=properties
        )

        renderer.create(
            self.layout
        )

        for gateway in renderer.get_directory_gateways():

            self.assertIs(

                gateway.energy_properties,

                properties
            )

            self.assertIs(

                gateway.energy_field.energy_properties,

                properties
            )


    def test_batched_gateways_with_energy_disabled(self):

        properties = GatewayEnergyProperties(
            enabled=False
        )

        renderer = self.create_batched_renderer(
            gateway_energy_properties=properties
        )

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        for gateway in renderer.get_directory_gateways():

            self.assert_structure_absent(
                gateway
            )

            self.assertIsNone(
                gateway.energy_field.node
            )

            self.assertIsNotNone(
                gateway.signage
            )

        expected_count = (

            self.layout.gateway_count * 3

            + structure_renderer.geometry_node_count
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            expected_count
        )


    def test_batched_gateway_environment_without_district(self):

        layout = self.layout_engine.create_layout(
            files=self.files,
            gateway_items=()
        )

        renderer = self.create_batched_renderer()

        renderer.create(
            layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertIsNone(
            renderer.gateway_infrastructure
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            0
        )

        self.assertIsNotNone(
            renderer.gateway_geometry_root
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            0
        )


    def test_batched_gateway_empty_environment(self):

        layout = self.layout_engine.create_layout(
            files=(),
            gateway_items=()
        )

        renderer = self.create_batched_renderer()

        renderer.create(
            layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            0
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )


    def test_batched_gateway_only_environment(self):

        layout = self.layout_engine.create_layout(
            files=(),
            gateway_items=self.gateway_items
        )

        renderer = self.create_batched_renderer()

        renderer.create(
            layout
        )

        self.assertEqual(
            renderer.file_monolith_count,
            0
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            len(self.gateway_items)
        )

        self.assertTrue(
            renderer.gateway_structure_renderer.is_materialised
        )


    def test_hide_and_show_batched_gateway_environment(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        renderer.hide()

        self.assertTrue(
            renderer.gateway_geometry_root.isHidden()
        )

        self.assertFalse(
            structure_renderer.is_visible
        )

        self.assertEqual(
            structure_renderer.visible_batch_count,
            0
        )

        for gateway in renderer.get_directory_gateways():

            self.assertTrue(
                gateway.node.isHidden()
            )

        renderer.show()

        self.assertFalse(
            renderer.gateway_geometry_root.isHidden()
        )

        self.assertTrue(
            structure_renderer.is_visible
        )

        self.assertEqual(

            structure_renderer.visible_batch_count,

            structure_renderer.batch_count
        )

        for gateway in renderer.get_directory_gateways():

            self.assertFalse(
                gateway.node.isHidden()
            )


    def test_environment_visibility_preserves_hidden_batch(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        batch = structure_renderer.get_batches()[0]

        batch.hide()

        renderer.hide()

        renderer.show()

        self.assertFalse(
            batch.is_visible
        )

        self.assertEqual(

            structure_renderer.visible_batch_count,

            structure_renderer.batch_count - 1
        )


    def test_batched_gateway_environment_destruction(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        gateways = renderer.get_directory_gateways()

        batches = structure_renderer.get_batches()

        renderer.destroy()

        self.assert_environment_released(
            renderer
        )

        self.assertFalse(
            structure_renderer.is_materialised
        )

        self.assertIsNone(
            structure_renderer.node
        )

        for batch in batches:

            self.assertFalse(
                batch.is_materialised
            )

        for gateway in gateways:

            self.assertIsNone(
                gateway.node
            )

            self.assertIsNone(
                gateway.signage
            )

            self.assertIsNone(
                gateway.energy_field
            )


    def test_repeated_batched_gateway_destruction(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        renderer.destroy()

        renderer.destroy()

        self.assert_environment_released(
            renderer
        )


    def test_batched_gateway_environment_recreation(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        previous_structure_renderer = (
            renderer.gateway_structure_renderer
        )

        previous_gateways = (
            renderer.get_directory_gateways()
        )

        renderer.destroy()

        renderer.create(
            self.layout
        )

        self.assertIsNot(

            renderer.gateway_structure_renderer,

            previous_structure_renderer
        )

        self.assertFalse(
            previous_structure_renderer.is_materialised
        )

        self.assertTrue(
            renderer.gateway_structure_renderer.is_materialised
        )

        for gateway in previous_gateways:

            self.assertIsNone(
                gateway.node
            )

        self.assertEqual(

            renderer.directory_gateway_count,

            self.layout.gateway_count
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_duplicate_batched_gateway_creation_rejected(self):

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        with self.assertRaises(RuntimeError):

            renderer.create(
                self.layout
            )

        self.assertIs(

            renderer.gateway_structure_renderer,

            structure_renderer
        )

        self.assertTrue(
            structure_renderer.is_materialised
        )


    def test_independent_gateway_rendering_modes(self):

        individual = self.create_renderer()

        batched = self.create_batched_renderer()

        individual.create(
            self.layout
        )

        batched.create(
            self.layout
        )

        self.assertEqual(

            individual.directory_gateway_count,

            batched.directory_gateway_count
        )

        self.assertIsNone(
            individual.gateway_structure_renderer
        )

        self.assertTrue(
            batched.gateway_structure_renderer.is_materialised
        )

        individual.destroy()

        self.assertTrue(
            batched.is_materialised
        )

        self.assertTrue(
            batched.gateway_structure_renderer.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_all_file_and_gateway_rendering_combinations(self):

        for file_mode in FileRenderingMode:

            for gateway_mode in GatewayStructureRenderingMode:

                with self.subTest(
                    file_mode=file_mode,
                    gateway_mode=gateway_mode
                ):

                    renderer = self.create_renderer(

                        file_rendering_mode=file_mode,

                        gateway_structure_rendering_mode=(
                            gateway_mode
                        )
                    )

                    renderer.create(
                        self.layout
                    )

                    self.assertEqual(

                        renderer.file_monolith_count,

                        len(self.files)
                    )

                    self.assertEqual(

                        renderer.directory_gateway_count,

                        len(self.gateway_items)
                    )

                    if file_mode == FileRenderingMode.BATCHED:

                        self.assertIsNotNone(
                            renderer.batched_file_renderer
                        )

                    else:

                        self.assertIsNone(
                            renderer.batched_file_renderer
                        )

                    if gateway_mode == (
                        GatewayStructureRenderingMode.BATCHED
                    ):

                        self.assertIsNotNone(
                            renderer.gateway_structure_renderer
                        )

                        for gateway in (
                            renderer.get_directory_gateways()
                        ):

                            self.assert_structure_absent(
                                gateway
                            )

                    else:

                        self.assertIsNone(
                            renderer.gateway_structure_renderer
                        )

                        for gateway in (
                            renderer.get_directory_gateways()
                        ):

                            self.assert_structure_present(
                                gateway
                            )

                    renderer.destroy()

                    self.assert_environment_released(
                        renderer
                    )


    def test_batched_gateways_preserve_file_metadata_textures(self):

        renderer = self.create_batched_renderer(
            include_metadata_textures=True
        )

        renderer.create(
            self.layout
        )

        self.assertFalse(
            renderer.uses_batched_file_rendering
        )

        self.assertTrue(
            renderer.uses_batched_gateway_structure_rendering
        )

        for monolith in renderer.file_monoliths:

            self.assertIsNotNone(
                monolith.metadata
            )

            self.assertIsNotNone(
                monolith.vertical_texture
            )

            self.assertIsNotNone(
                monolith.top_texture
            )


    def test_gateway_geometry_comparison(self):

        individual = self.create_renderer()

        batched = self.create_batched_renderer()

        individual.create(
            self.layout
        )

        batched.create(
            self.layout
        )

        individual_count = self.get_geometry_count(
            individual.gateway_geometry_root
        )

        batched_count = self.get_geometry_count(
            batched.gateway_geometry_root
        )

        self.assertEqual(
            individual_count,
            208
        )

        self.assertEqual(
            batched_count,
            58
        )

        self.assertLess(
            batched_count,
            individual_count
        )


    def test_structure_renderer_creation_failure_cleanup(self):

        renderer = self.create_batched_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED
        )

        with patch(

            "rendering.environment_renderer."
            "GatewayStructureRenderer",

            side_effect=RuntimeError(
                "Structural renderer creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Structural renderer creation failed."
            ):

                renderer.create(
                    self.layout
                )

        self.assert_environment_released(
            renderer
        )


    def test_failure_after_structure_creation_cleanup(self):

        renderer = self.create_batched_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED
        )

        captured_renderers = []

        def fail_gateway_creation(
            placement,
            animation_phase
        ):

            captured_renderers.append(
                renderer.gateway_structure_renderer
            )

            raise RuntimeError(
                "Logical gateway creation failed."
            )

        with patch.object(

            renderer,

            "create_directory_gateway",

            side_effect=fail_gateway_creation
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Logical gateway creation failed."
            ):

                renderer.create(
                    self.layout
                )

        self.assertEqual(
            len(captured_renderers),
            1
        )

        self.assertFalse(
            captured_renderers[0].is_materialised
        )

        self.assertIsNone(
            captured_renderers[0].node
        )

        self.assert_environment_released(
            renderer
        )


    def test_partial_gateway_creation_failure_cleanup(self):

        renderer = self.create_batched_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED
        )

        original_create_gateway = (
            renderer.create_directory_gateway
        )

        created_gateways = []

        def create_gateway(
            placement,
            animation_phase
        ):

            if len(created_gateways) == 2:

                raise RuntimeError(
                    "Partial gateway creation failed."
                )

            gateway = original_create_gateway(
                placement=placement,
                animation_phase=animation_phase
            )

            created_gateways.append(
                gateway
            )

            return gateway

        with patch.object(

            renderer,

            "create_directory_gateway",

            side_effect=create_gateway
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Partial gateway creation failed."
            ):

                renderer.create(
                    self.layout
                )

        self.assertEqual(
            len(created_gateways),
            2
        )

        for gateway in created_gateways:

            self.assertIsNone(
                gateway.node
            )

            self.assertIsNone(
                gateway.signage
            )

            self.assertIsNone(
                gateway.energy_field
            )

        self.assert_environment_released(
            renderer
        )


    def test_recovery_after_gateway_creation_failure(self):

        renderer = self.create_batched_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED
        )

        with patch.object(

            renderer,

            "create_directory_gateway",

            side_effect=RuntimeError(
                "Gateway creation failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assert_environment_released(
            renderer
        )

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertTrue(
            renderer.gateway_structure_renderer.is_materialised
        )

        self.assertTrue(
            renderer.batched_file_renderer.is_materialised
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            self.layout.gateway_count
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated"
        )

        renderer = self.create_batched_renderer()

        renderer.create(
            self.layout
        )

        renderer.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


class EnvironmentRendererGatewaySignageTests(
    unittest.TestCase
):

    def setUp(self):

        self.root = NodePath(
            "gateway_signage_test_root"
        )

        self.camera = self.root.attachNewNode(
            "test_camera"
        )

        self.layout_engine = (
            BaseExplorerApp.create_layout_engine(
                None
            )
        )

        self.filesystem = SyntheticFilesystem(
            seed=42
        )

        self.files = self.filesystem.create_files(
            20
        )

        self.gateway_items = (
            self.filesystem.create_gateways(
                count=12,
                include_parent=True,
                include_drive=False
            )
        )

        self.layout = self.layout_engine.create_layout(
            files=self.files,
            gateway_items=self.gateway_items
        )

        self.renderers = []


    def tearDown(self):

        try:

            for renderer in reversed(
                self.renderers
            ):

                renderer.destroy()

        finally:

            self.root.removeNode()


    def create_renderer(
        self,
        **configuration
    ):

        configuration.setdefault(
            "include_metadata_textures",
            False
        )

        configuration.setdefault(
            "parent",
            self.root
        )

        renderer = EnvironmentRenderer(
            **configuration
        )

        self.renderers.append(
            renderer
        )

        return renderer


    def create_dynamic_renderer(
        self,
        **configuration
    ):

        configuration.setdefault(

            "gateway_signage_rendering_mode",

            GatewaySignageRenderingMode.DYNAMIC
        )

        return self.create_renderer(
            **configuration
        )


    def create_populated_dynamic_renderer(
        self,
        **configuration
    ):

        renderer = self.create_dynamic_renderer(
            **configuration
        )

        renderer.create(
            self.layout
        )

        return renderer


    def position_camera_at_gateway(
        self,
        renderer,
        gateway
    ):

        self.camera.setPos(

            renderer.directory_gateways_node,

            *gateway.position
        )


    def position_camera_far_away(
        self,
        renderer
    ):

        self.camera.setPos(

            renderer.directory_gateways_node,

            1000000.0,

            1000000.0,

            1000000.0
        )


    def get_geometry_count(
        self,
        node
    ):

        geometry = node.findAllMatches(
            "**/+GeomNode"
        )

        return geometry.getNumPaths()


    def test_default_signage_rendering_mode(self):

        renderer = self.create_renderer()

        self.assertEqual(

            renderer.gateway_signage_rendering_mode,

            GatewaySignageRenderingMode.EAGER
        )

        self.assertFalse(
            renderer.uses_dynamic_gateway_signage
        )


    def test_explicit_dynamic_signage_mode(self):

        renderer = self.create_dynamic_renderer()

        self.assertTrue(
            renderer.uses_dynamic_gateway_signage
        )


    def test_invalid_signage_rendering_mode(self):

        values = (

            None,

            "eager",

            "dynamic",

            True,

            1,

            GatewayStructureRenderingMode.BATCHED
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_renderer(
                        gateway_signage_rendering_mode=value
                    )


    def test_default_signage_policy(self):

        renderer = self.create_renderer()

        self.assertEqual(

            renderer.gateway_signage_policy,

            GatewaySignagePolicy()
        )


    def test_custom_signage_policy_preserved(self):

        policy = GatewaySignagePolicy(

            activation_distance=20.0,

            release_distance=30.0,

            maximum_materialised_signage=4,

            maximum_creations_per_update=1,

            maximum_releases_per_update=2
        )

        renderer = self.create_populated_dynamic_renderer(
            gateway_signage_policy=policy
        )

        self.assertIs(

            renderer.gateway_signage_policy,

            policy
        )

        self.assertIs(

            renderer.gateway_signage_manager.policy,

            policy
        )


    def test_invalid_signage_policy(self):

        values = (

            True,

            1,

            "default",

            object()
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(TypeError):

                    self.create_renderer(
                        gateway_signage_policy=value
                    )


    def test_initial_dynamic_state(self):

        renderer = self.create_dynamic_renderer()

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_eager_signage_preserved(self):

        renderer = self.create_renderer()

        renderer.create(
            self.layout
        )

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            self.layout.gateway_count
        )

        for gateway in renderer.get_directory_gateways():

            self.assertTrue(
                gateway.include_signage
            )

            self.assertTrue(
                gateway.is_signage_materialised
            )


    def test_dynamic_signage_manager_created(self):

        renderer = self.create_populated_dynamic_renderer()

        self.assertIsInstance(

            renderer.gateway_signage_manager,

            GatewaySignageManager
        )


    def test_dynamic_signage_initially_deferred(self):

        renderer = self.create_populated_dynamic_renderer()

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )

        for gateway in renderer.get_directory_gateways():

            self.assertFalse(
                gateway.include_signage
            )

            self.assertFalse(
                gateway.is_signage_materialised
            )

            self.assertIsNone(
                gateway.signage
            )


    def test_dynamic_signage_metadata_preserved(self):

        renderer = self.create_populated_dynamic_renderer()

        gateways = renderer.get_directory_gateways()

        placements = (
            self.layout.gateway_district.placements
        )

        self.assertEqual(
            len(gateways),
            len(placements)
        )

        for gateway, placement in zip(
            gateways,
            placements
        ):

            self.assertIs(
                gateway.metadata,
                placement.metadata
            )

            self.assertEqual(
                gateway.position,
                placement.position
            )

            self.assertEqual(
                gateway.heading,
                placement.heading
            )


    def test_dynamic_signage_preserves_energy_fields(self):

        renderer = self.create_populated_dynamic_renderer()

        for gateway in renderer.get_directory_gateways():

            self.assertIsNotNone(
                gateway.energy_field
            )

            self.assertIsNotNone(
                gateway.energy_field.node
            )


    def test_dynamic_environment_without_gateways(self):

        renderer = self.create_dynamic_renderer()

        layout = self.layout_engine.create_layout(

            files=self.files,

            gateway_items=()
        )

        renderer.create(
            layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_all_rendering_mode_combinations(self):

        for file_mode in FileRenderingMode:

            for structure_mode in GatewayStructureRenderingMode:

                for signage_mode in GatewaySignageRenderingMode:

                    with self.subTest(

                        file_mode=file_mode,

                        structure_mode=structure_mode,

                        signage_mode=signage_mode
                    ):

                        renderer = self.create_renderer(

                            file_rendering_mode=file_mode,

                            gateway_structure_rendering_mode=(
                                structure_mode
                            ),

                            gateway_signage_rendering_mode=(
                                signage_mode
                            )
                        )

                        renderer.create(
                            self.layout
                        )

                        self.assertTrue(
                            renderer.is_materialised
                        )

                        self.assertEqual(

                            renderer.file_monolith_count,

                            len(self.files)
                        )

                        self.assertEqual(

                            renderer.directory_gateway_count,

                            self.layout.gateway_count
                        )

                        if signage_mode == GatewaySignageRenderingMode.DYNAMIC:

                            self.assertIsNotNone(
                                renderer.gateway_signage_manager
                            )

                            self.assertEqual(
                                renderer.materialised_gateway_signage_count,
                                0
                            )

                        else:

                            self.assertIsNone(
                                renderer.gateway_signage_manager
                            )

                            self.assertEqual(

                                renderer.materialised_gateway_signage_count,

                                self.layout.gateway_count
                            )

                        renderer.destroy()


    def test_individual_dynamic_geometry_count(self):

        renderer = self.create_populated_dynamic_renderer()

        expected_count = (
            self.layout.gateway_count * 13
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            expected_count
        )


    def test_batched_dynamic_geometry_count(self):

        renderer = self.create_populated_dynamic_renderer(

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )

        expected_count = (

            renderer.gateway_structure_renderer.geometry_node_count

            + self.layout.gateway_count
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            expected_count
        )


    def test_update_materialises_nearest_signage(self):

        renderer = self.create_populated_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            1
        )


    def test_materialisation_adds_three_geometry_nodes(self):

        renderer = self.create_populated_dynamic_renderer()

        initial_count = self.get_geometry_count(
            renderer.gateway_geometry_root
        )

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.gateway_geometry_root
            ),

            initial_count + 3
        )


    def test_update_releases_distant_signage(self):

        renderer = self.create_populated_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.position_camera_far_away(
            renderer
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=1.0
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_update_interval_preserved(self):

        renderer = self.create_populated_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.position_camera_far_away(
            renderer
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.01
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=1.0
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )


    def test_signage_residency_limit_preserved(self):

        policy = GatewaySignagePolicy(

            activation_distance=10000.0,

            release_distance=20000.0,

            maximum_materialised_signage=4,

            maximum_creations_per_update=1,

            maximum_releases_per_update=2
        )

        renderer = self.create_populated_dynamic_renderer(
            gateway_signage_policy=policy
        )

        for index in range(20):

            renderer.update_gateway_signage(

                camera=self.camera,

                current_time=float(index)
            )

            self.assertLessEqual(

                renderer.materialised_gateway_signage_count,

                policy.maximum_materialised_signage
            )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            4
        )


    def test_update_eager_environment_is_noop(self):

        renderer = self.create_renderer()

        renderer.create(
            self.layout
        )

        result = renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            self.layout.gateway_count
        )


    def test_update_unmaterialised_environment_is_noop(self):

        renderer = self.create_dynamic_renderer()

        result = renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )


    def test_hidden_environment_does_not_update(self):

        renderer = self.create_populated_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.hide()

        with patch.object(

            renderer.gateway_signage_manager,

            "update",

            wraps=renderer.gateway_signage_manager.update

        ) as update:

            renderer.update_gateway_signage(

                camera=self.camera,

                current_time=0.0
            )

            update.assert_not_called()

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_hidden_parent_prevents_updates(self):

        container = self.root.attachNewNode(
            "hidden_environment_container"
        )

        container.hide()

        renderer = self.create_populated_dynamic_renderer(
            parent=container
        )

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )

        container.show()

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=1.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )


    def test_hidden_environment_preserves_residency(self):

        renderer = self.create_populated_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        signage = gateway.signage

        renderer.hide()

        self.position_camera_far_away(
            renderer
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=1.0
        )

        self.assertIs(
            gateway.signage,
            signage
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        renderer.show()

        self.assertTrue(
            gateway.is_signage_visible
        )


    def test_camera_coordinate_conversion(self):

        container = self.root.attachNewNode(
            "transformed_environment_container"
        )

        container.setPos(
            500.0,
            -300.0,
            50.0
        )

        container.setH(
            90.0
        )

        renderer = self.create_populated_dynamic_renderer(
            parent=container
        )

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )


    def test_independent_environment_managers(self):

        first = self.create_populated_dynamic_renderer()

        second = self.create_populated_dynamic_renderer()

        self.assertIsNot(

            first.gateway_signage_manager,

            second.gateway_signage_manager
        )

        gateway = first.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            first,
            gateway
        )

        first.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertEqual(
            first.materialised_gateway_signage_count,
            1
        )

        self.assertEqual(
            second.materialised_gateway_signage_count,
            0
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertIsNotNone(
            second.gateway_signage_manager
        )


    def test_destroy_releases_dynamic_signage(self):

        renderer = self.create_populated_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        signage = gateway.signage

        renderer.destroy()

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertFalse(
            signage.is_materialised
        )

        self.assertFalse(
            gateway.is_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_manager_destroyed_before_gateways(self):

        renderer = self.create_populated_dynamic_renderer()

        gateways = renderer.get_directory_gateways()

        manager = renderer.gateway_signage_manager

        original_destroy = manager.destroy

        def destroy_manager():

            for gateway in gateways:

                self.assertTrue(
                    gateway.is_materialised
                )

            original_destroy()

        with patch.object(

            manager,

            "destroy",

            side_effect=destroy_manager

        ) as destroy:

            renderer.destroy()

            destroy.assert_called_once()


    def test_repeated_dynamic_environment_destruction(self):

        renderer = self.create_populated_dynamic_renderer()

        renderer.destroy()

        renderer.destroy()

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )


    def test_dynamic_environment_recreation(self):

        renderer = self.create_populated_dynamic_renderer()

        previous_manager = (
            renderer.gateway_signage_manager
        )

        renderer.destroy()

        renderer.create(
            self.layout
        )

        self.assertIsNot(

            renderer.gateway_signage_manager,

            previous_manager
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )

        gateway = renderer.get_directory_gateways()[0]

        self.position_camera_at_gateway(
            renderer,
            gateway
        )

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=0.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )


    def test_manager_creation_failure_cleanup(self):

        renderer = self.create_dynamic_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )

        with patch(

            "rendering.environment_renderer.GatewaySignageManager",

            side_effect=RuntimeError(
                "Simulated signage manager creation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.directory_gateways_node
        )

        self.assertIsNone(
            renderer.layout
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            0
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_recovery_after_manager_creation_failure(self):

        renderer = self.create_dynamic_renderer()

        with patch(

            "rendering.environment_renderer.GatewaySignageManager",

            side_effect=RuntimeError(
                "Simulated signage manager creation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertIsInstance(

            renderer.gateway_signage_manager,

            GatewaySignageManager
        )

        self.assertEqual(
            renderer.materialised_gateway_signage_count,
            0
        )

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )