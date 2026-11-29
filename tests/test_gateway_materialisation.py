import unittest

from unittest.mock import patch

from panda3d.core import NodePath

from layout.city_layout_properties import CityLayoutProperties
from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine

from layout.gateway_layout_properties import GatewayLayoutProperties
from layout.gateway_layout_item import GatewayLayoutItem
from layout.gateway_district_planner import GatewayDistrictPlanner

from layout.environment_layout_engine import EnvironmentLayoutEngine

from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver
from spatial.gateway_visual_properties import GatewayVisualProperties
from spatial.gateway_energy_properties import GatewayEnergyProperties

from rendering.environment_renderer import EnvironmentRenderer


class GatewayMaterialisationTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.renderer = EnvironmentRenderer(
            parent=self.root
        )

        city_properties = CityLayoutProperties()

        visual_resolver = FileVisualResolver(
            size_scaler=FileSizeScaler(),
            type_palette=FileTypePalette()
        )

        block_packer = CityBlockPacker(
            layout_properties=city_properties,
            file_visual_resolver=visual_resolver
        )

        city_engine = CityLayoutEngine(
            layout_properties=city_properties,
            block_packer=block_packer
        )

        district_planner = GatewayDistrictPlanner(
            layout_properties=GatewayLayoutProperties()
        )

        self.layout_engine = EnvironmentLayoutEngine(
            city_layout_engine=city_engine,
            gateway_district_planner=district_planner
        )


    def tearDown(self):

        self.renderer.destroy()

        self.root.removeNode()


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


    def create_test_gateways(self):

        items = (

            self.create_gateway_item(
                name="Projects",
                destination_path=r"C:\Projects",
                gateway_type=GatewayType.PARENT_DIRECTORY
            ),

            self.create_gateway_item(
                name="Documents",
                destination_path=r"C:\Projects\Example\Documents",
                gateway_type=GatewayType.CHILD_DIRECTORY
            ),

            self.create_gateway_item(
                name="Images",
                destination_path=r"C:\Projects\Example\Images",
                gateway_type=GatewayType.CHILD_DIRECTORY
            ),

            self.create_gateway_item(
                name="D:\\",
                destination_path="D:\\",
                gateway_type=GatewayType.DRIVE
            )
        )

        return items


    def create_layout(
        self,
        gateway_items
    ):

        layout = self.layout_engine.create_layout(
            files=(),
            gateway_items=gateway_items
        )

        return layout


    def materialise_test_gateways(self):

        items = self.create_test_gateways()

        layout = self.create_layout(
            items
        )

        self.renderer.create(
            layout
        )

        return layout


    def test_empty_environment(self):

        layout = self.create_layout(
            ()
        )

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            0
        )

        self.assertIsNotNone(
            self.renderer.directory_gateways_node
        )

        self.assertEqual(
            self.renderer.directory_gateways_node.getNumChildren(),
            0
        )


    def test_single_gateway(self):

        item = self.create_gateway_item(
            name="Documents",
            destination_path=r"C:\Documents",
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        layout = self.create_layout(
            (item,)
        )

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            1
        )


    def test_multiple_gateways(self):

        layout = self.materialise_test_gateways()

        self.assertEqual(
            self.renderer.directory_gateway_count,
            layout.gateway_count
        )

        self.assertEqual(
            self.renderer.directory_gateways_node.getNumChildren(),
            layout.gateway_count
        )


    def test_gateway_metadata_preserved(self):

        layout = self.materialise_test_gateways()

        placements = (
            layout.get_gateway_placements()
        )

        for gateway, placement in zip(
            self.renderer.directory_gateways,
            placements
        ):

            self.assertEqual(
                gateway.metadata,
                placement.metadata
            )


    def test_gateway_visual_properties_preserved(self):

        layout = self.materialise_test_gateways()

        placements = (
            layout.get_gateway_placements()
        )

        for gateway, placement in zip(
            self.renderer.directory_gateways,
            placements
        ):

            self.assertEqual(
                gateway.visual_properties,
                placement.visual_properties
            )


    def test_gateway_world_positions(self):

        layout = self.materialise_test_gateways()

        placements = (
            layout.get_gateway_placements()
        )

        for gateway, placement in zip(
            self.renderer.directory_gateways,
            placements
        ):

            position = gateway.node.getPos(
                self.root
            )

            for actual, expected in zip(
                position,
                placement.position
            ):

                self.assertAlmostEqual(
                    actual,
                    expected,
                    places=4
                )


    def test_gateway_headings(self):

        layout = self.materialise_test_gateways()

        placements = (
            layout.get_gateway_placements()
        )

        for gateway, placement in zip(
            self.renderer.directory_gateways,
            placements
        ):

            heading = gateway.node.getH(
                self.root
            )

            self.assertAlmostEqual(
                heading,
                placement.heading
            )


    def test_gateway_parent(self):

        self.materialise_test_gateways()

        for gateway in self.renderer.directory_gateways:

            self.assertEqual(
                gateway.node.getParent(),
                self.renderer.directory_gateways_node
            )


    def test_gateway_group_parent(self):

        self.materialise_test_gateways()

        self.assertEqual(
            self.renderer.directory_gateways_node.getParent(),
            self.renderer.node
        )


    def test_gateway_frame_components(self):

        self.materialise_test_gateways()

        for gateway in self.renderer.directory_gateways:

            self.assertIsNotNone(
                gateway.left_pillar
            )

            self.assertIsNotNone(
                gateway.right_pillar
            )

            self.assertIsNotNone(
                gateway.header
            )


    def test_gateway_signage_created(self):

        self.materialise_test_gateways()

        for gateway in self.renderer.directory_gateways:

            self.assertIsNotNone(
                gateway.signage
            )


    def test_gateway_energy_fields_created(self):

        self.materialise_test_gateways()

        for gateway in self.renderer.directory_gateways:

            self.assertIsNotNone(
                gateway.energy_field
            )

            self.assertIsNotNone(
                gateway.energy_field.field_node
            )


    def test_shared_energy_properties(self):

        self.materialise_test_gateways()

        for gateway in self.renderer.directory_gateways:

            self.assertIs(
                gateway.energy_properties,
                self.renderer.gateway_energy_properties
            )


    def test_distinct_animation_phases(self):

        self.materialise_test_gateways()

        phases = [

            gateway.animation_phase

            for gateway in self.renderer.directory_gateways
        ]

        self.assertEqual(
            phases,
            [0.0, 1.5, 3.0, 4.5]
        )


    def test_disabled_energy_fields(self):

        renderer = EnvironmentRenderer(
            parent=self.root,
            gateway_energy_properties=GatewayEnergyProperties(
                enabled=False
            )
        )

        try:

            layout = self.create_layout(
                self.create_test_gateways()
            )

            renderer.create(
                layout
            )

            for gateway in renderer.directory_gateways:

                self.assertIsNotNone(
                    gateway.energy_field
                )

                self.assertIsNone(
                    gateway.energy_field.field_node
                )

        finally:

            renderer.destroy()


    def test_gateway_provider(self):

        self.materialise_test_gateways()

        gateways = (
            self.renderer.get_directory_gateways()
        )

        self.assertIsInstance(
            gateways,
            tuple
        )

        self.assertEqual(
            gateways,
            tuple(self.renderer.directory_gateways)
        )


    def test_environment_visibility(self):

        self.materialise_test_gateways()

        self.renderer.hide()

        for gateway in self.renderer.directory_gateways:

            self.assertTrue(
                gateway.node.isHidden()
            )

        self.renderer.show()

        for gateway in self.renderer.directory_gateways:

            self.assertFalse(
                gateway.node.isHidden()
            )


    def test_gateway_destruction(self):

        self.materialise_test_gateways()

        gateways = tuple(
            self.renderer.directory_gateways
        )

        energy_fields = tuple(

            gateway.energy_field

            for gateway in gateways
        )

        self.renderer.destroy()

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

            self.assertIsNone(
                gateway.left_pillar
            )

            self.assertIsNone(
                gateway.right_pillar
            )

            self.assertIsNone(
                gateway.header
            )

        for energy_field in energy_fields:

            self.assertIsNone(
                energy_field.node
            )

            self.assertIsNone(
                energy_field.field_node
            )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            0
        )

        self.assertIsNone(
            self.renderer.directory_gateways_node
        )

        self.assertEqual(
            self.renderer.get_directory_gateways(),
            ()
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_environment_recreation(self):

        layout = self.materialise_test_gateways()

        original_gateways = tuple(
            self.renderer.directory_gateways
        )

        self.renderer.destroy()

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            layout.gateway_count
        )

        for gateway in original_gateways:

            self.assertIsNone(
                gateway.node
            )

            self.assertNotIn(
                gateway,
                self.renderer.directory_gateways
            )


    def test_independent_environments(self):

        layout = self.materialise_test_gateways()

        second_renderer = EnvironmentRenderer(
            parent=self.root
        )

        try:

            second_renderer.create(
                layout
            )

            self.renderer.destroy()

            self.assertTrue(
                second_renderer.is_materialised
            )

            self.assertEqual(
                second_renderer.directory_gateway_count,
                layout.gateway_count
            )

            for gateway in second_renderer.directory_gateways:

                self.assertIsNotNone(
                    gateway.node
                )

        finally:

            second_renderer.destroy()


    def test_failed_materialisation_cleanup(self):

        layout = self.create_layout(
            self.create_test_gateways()
        )

        created_gateways = []

        original_create = (
            self.renderer.create_directory_gateway
        )

        def create_with_failure(
            placement,
            animation_phase
        ):

            if created_gateways:

                raise RuntimeError(
                    "Simulated gateway creation failure."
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
            "create_directory_gateway",
            side_effect=create_with_failure
        ):

            with self.assertRaises(RuntimeError):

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

        self.assertIsNone(
            created_gateways[0].signage
        )

        self.assertIsNone(
            created_gateways[0].energy_field
        )

        self.assertFalse(
            self.renderer.is_materialised
        )

        self.assertEqual(
            self.renderer.directory_gateway_count,
            0
        )

        self.assertIsNone(
            self.renderer.directory_gateways_node
        )

        self.assertIsNone(
            self.renderer.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )