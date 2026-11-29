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


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )