import math
import unittest

from datetime import datetime
from unittest.mock import patch

from panda3d.core import NodePath
from panda3d.core import GeomVertexReader

from models.file_metadata import FileMetadata

from layout.city_block import CityBlock
from layout.city_layout import CityLayout
from layout.file_placement import FilePlacement
from layout.environment_bounds import EnvironmentBounds
from layout.positioned_city_block import PositionedCityBlock

from spatial.file_visual_properties import FileVisualProperties

from rendering.file_monolith_geometry import FileMonolithGeometry
from rendering.city_block_renderer import CityBlockRenderer
from rendering.batched_file_renderer import BatchedFileRenderer

from panda3d.core import Texture

from spatial.file_metadata_policy import FileMetadataPolicy

from rendering.file_metadata_manager import FileMetadataManager


class BatchedFileRendererTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_environment"
        )

        self.addCleanup(
            self.parent.removeNode
        )

        self.timestamp = datetime(
            2026,
            11,
            30,
            10,
            0
        )

        self._metadata_texture_mocks = None


    def create_placement(
        self,
        name,
        position=(0.0, 0.0, 0.0),
        dimensions=(2.0, 4.0, 6.0),
        colour=(0.0, 1.0, 1.0, 1.0)
    ):

        metadata = FileMetadata(
            name=name,
            size_bytes=1024,
            created_at=self.timestamp,
            modified_at=self.timestamp
        )

        width, depth, height = dimensions

        properties = FileVisualProperties(
            width=width,
            depth=depth,
            height=height,
            colour=colour
        )

        placement = FilePlacement(
            metadata=metadata,
            visual_properties=properties,
            position=position
        )

        return placement


    def create_block(
        self,
        block_index,
        position,
        file_count=3,
        grid_x=1,
        grid_y=1
    ):

        placements = []

        for index in range(file_count):

            local_x = (
                -12.0 + (index % 5) * 6.0
            )

            local_y = (
                -12.0 + (index // 5) * 6.0
            )

            placement = self.create_placement(
                name=f"block_{block_index}_file_{index}.txt",
                position=(local_x, local_y, 0.0)
            )

            placements.append(
                placement
            )

        block = CityBlock(
            block_index=block_index,
            width=40.0,
            depth=40.0,
            files=tuple(placements)
        )

        positioned_block = PositionedCityBlock(
            block=block,
            grid_x=grid_x,
            grid_y=grid_y,
            position=position
        )

        return positioned_block


    def create_layout(
        self,
        blocks=None
    ):

        if blocks is None:

            blocks = (

                self.create_block(
                    block_index=0,
                    position=(24.0, 24.0, 0.0),
                    file_count=3,
                    grid_x=1,
                    grid_y=1
                ),

                self.create_block(
                    block_index=1,
                    position=(-24.0, 24.0, 0.0),
                    file_count=5,
                    grid_x=-1,
                    grid_y=1
                ),

                self.create_block(
                    block_index=2,
                    position=(-24.0, -24.0, 0.0),
                    file_count=2,
                    grid_x=-1,
                    grid_y=-1
                )
            )

        bounds = EnvironmentBounds(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-52.0,
            maximum_y=52.0
        )

        layout = CityLayout(
            blocks=tuple(blocks),
            streets=(),
            bounds=bounds,
            ring_count=1
        )

        return layout


    def create_renderer(
        self,
        layout=None,
        **kwargs
    ):

        if layout is None:

            layout = self.create_layout()

        renderer = BatchedFileRenderer(
            parent=self.parent,
            city_layout=layout,
            **kwargs
        )

        self.addCleanup(
            renderer.destroy
        )

        return renderer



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
        layout=None,
        **kwargs
    ):

        self.mock_metadata_textures()

        renderer = self.create_renderer(

            layout=layout,

            enable_dynamic_metadata=True,

            **kwargs
        )

        return renderer


    def create_metadata_camera(
        self,
        position=(12.0, 12.0, 3.0)
    ):

        camera = self.parent.attachNewNode(
            "metadata_test_camera"
        )

        camera.setPos(
            *position
        )

        self.addCleanup(
            camera.removeNode
        )

        return camera


    def read_environment_vertices(
        self,
        node
    ):

        geometry = node.node().getGeom(
            0
        )

        vertex_data = geometry.getVertexData()

        reader = GeomVertexReader(
            vertex_data,
            "vertex"
        )

        vertices = []

        while not reader.isAtEnd():

            vertex = reader.getData3f()

            environment_vertex = self.parent.getRelativePoint(
                node,
                vertex
            )

            vertices.append(
                tuple(environment_vertex)
            )

        return tuple(
            vertices
        )


    def get_expected_environment_vertices(
        self,
        layout
    ):

        vertices = []

        placements = layout.get_world_file_placements()

        for placement in placements:

            geometry = FileMonolithGeometry(
                position=placement.position,
                dimensions=placement.visual_properties.dimensions
            )

            vertices.extend(
                geometry.corners
            )

        return tuple(
            vertices
        )


    def assert_vertices_equal(
        self,
        actual,
        expected
    ):

        self.assertEqual(
            len(actual),
            len(expected)
        )

        for actual_vertex, expected_vertex in zip(
            actual,
            expected
        ):

            for actual_value, expected_value in zip(
                actual_vertex,
                expected_vertex
            ):

                self.assertAlmostEqual(
                    actual_value,
                    expected_value,
                    places=5
                )


    def test_renderer_is_materialised(self):

        renderer = self.create_renderer()

        self.assertTrue(
            renderer.is_materialised
        )


    def test_renderer_is_initially_visible(self):

        renderer = self.create_renderer()

        self.assertTrue(
            renderer.is_visible
        )


    def test_original_layout_is_preserved(self):

        layout = self.create_layout()

        renderer = self.create_renderer(
            layout
        )

        self.assertIs(
            renderer.city_layout,
            layout
        )


    def test_node_name(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.node.getName(),
            "batched_file_renderer"
        )


    def test_node_parent(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.node.getParent(),
            self.parent
        )


    def test_block_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.block_count,
            3
        )


    def test_file_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.file_count,
            10
        )


    def test_block_renderer_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.block_renderer_count,
            3
        )


    def test_materialised_file_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.materialised_file_count,
            10
        )


    def test_visible_block_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.visible_block_count,
            3
        )


    def test_block_renderer_types(self):

        renderer = self.create_renderer()

        for block_renderer in renderer.get_block_renderers():

            self.assertIsInstance(
                block_renderer,
                CityBlockRenderer
            )


    def test_block_renderer_parents(self):

        renderer = self.create_renderer()

        for block_renderer in renderer.get_block_renderers():

            self.assertEqual(
                block_renderer.node.getParent(),
                renderer.node
            )


    def test_original_positioned_blocks_are_preserved(self):

        renderer = self.create_renderer()

        for block in renderer.city_layout.blocks:

            block_renderer = renderer.get_block_renderer(
                block.block_index
            )

            self.assertIs(
                block_renderer.positioned_block,
                block
            )


    def test_block_renderer_lookup(self):

        renderer = self.create_renderer()

        block_renderer = renderer.get_block_renderer(
            1
        )

        self.assertEqual(
            block_renderer.block_index,
            1
        )

        self.assertEqual(
            block_renderer.file_count,
            5
        )


    def test_unknown_block_renderer_lookup(self):

        renderer = self.create_renderer()

        self.assertIsNone(
            renderer.get_block_renderer(999)
        )


    def test_block_renderer_order(self):

        renderer = self.create_renderer()

        indices = tuple(

            block_renderer.block_index

            for block_renderer in renderer.get_block_renderers()
        )

        self.assertEqual(
            indices,
            (0, 1, 2)
        )


    def test_block_renderer_collection_is_immutable(self):

        renderer = self.create_renderer()

        self.assertIsInstance(
            renderer.get_block_renderers(),
            tuple
        )


    def test_nonsequential_block_indices(self):

        blocks = (

            self.create_block(
                block_index=15,
                position=(24.0, 24.0, 0.0)
            ),

            self.create_block(
                block_index=3,
                position=(-24.0, 24.0, 0.0)
            ),

            self.create_block(
                block_index=99,
                position=(-24.0, -24.0, 0.0)
            )
        )

        layout = self.create_layout(
            blocks
        )

        renderer = self.create_renderer(
            layout
        )

        indices = tuple(

            block_renderer.block_index

            for block_renderer in renderer.get_block_renderers()
        )

        self.assertEqual(
            indices,
            (15, 3, 99)
        )

        self.assertEqual(
            renderer.get_block_renderer(99).block_index,
            99
        )


    def test_surface_vertex_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.surface_vertex_count,
            80
        )


    def test_edge_vertex_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.edge_vertex_count,
            80
        )


    def test_triangle_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.triangle_count,
            120
        )


    def test_edge_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.edge_count,
            120
        )


    def test_geometry_node_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )


    def test_actual_geometry_node_count(self):

        renderer = self.create_renderer()

        geometry_nodes = renderer.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry_nodes.getNumPaths(),
            6
        )


    def test_actual_surface_vertex_count(self):

        renderer = self.create_renderer()

        count = 0

        for block_renderer in renderer.get_block_renderers():

            node = block_renderer.file_batch.surface_node

            geometry = node.node().getGeom(
                0
            )

            vertex_data = geometry.getVertexData()

            count += vertex_data.getNumRows()

        self.assertEqual(
            count,
            renderer.surface_vertex_count
        )


    def test_actual_edge_vertex_count(self):

        renderer = self.create_renderer()

        count = 0

        for block_renderer in renderer.get_block_renderers():

            node = block_renderer.file_batch.edge_node

            geometry = node.node().getGeom(
                0
            )

            vertex_data = geometry.getVertexData()

            count += vertex_data.getNumRows()

        self.assertEqual(
            count,
            renderer.edge_vertex_count
        )


    def test_actual_triangle_count(self):

        renderer = self.create_renderer()

        count = 0

        for block_renderer in renderer.get_block_renderers():

            node = block_renderer.file_batch.surface_node

            geometry = node.node().getGeom(
                0
            )

            primitive = geometry.getPrimitive(
                0
            )

            count += primitive.getNumPrimitives()

        self.assertEqual(
            count,
            renderer.triangle_count
        )


    def test_actual_edge_count(self):

        renderer = self.create_renderer()

        count = 0

        for block_renderer in renderer.get_block_renderers():

            node = block_renderer.file_batch.edge_node

            geometry = node.node().getGeom(
                0
            )

            primitive = geometry.getPrimitive(
                0
            )

            count += primitive.getNumPrimitives()

        self.assertEqual(
            count,
            renderer.edge_count
        )


    def test_all_surface_vertices_match_logical_layout(self):

        renderer = self.create_renderer()

        expected = self.get_expected_environment_vertices(
            renderer.city_layout
        )

        actual = []

        for block_renderer in renderer.get_block_renderers():

            vertices = self.read_environment_vertices(
                block_renderer.file_batch.surface_node
            )

            actual.extend(
                vertices
            )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_all_edge_vertices_match_logical_layout(self):

        renderer = self.create_renderer()

        expected = self.get_expected_environment_vertices(
            renderer.city_layout
        )

        actual = []

        for block_renderer in renderer.get_block_renderers():

            vertices = self.read_environment_vertices(
                block_renderer.file_batch.edge_node
            )

            actual.extend(
                vertices
            )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_world_placement_conversion_is_not_required(self):

        layout = self.create_layout()

        with patch.object(
            PositionedCityBlock,
            "get_world_file_placements",
            side_effect=AssertionError(
                "World placement conversion is not required."
            )
        ):

            renderer = self.create_renderer(
                layout
            )

        self.assertTrue(
            renderer.is_materialised
        )


    def test_original_file_placements_are_reused(self):

        renderer = self.create_renderer()

        for block_renderer in renderer.get_block_renderers():

            self.assertIs(
                block_renderer.file_batch.placements,
                block_renderer.block.files
            )


    def test_custom_surface_brightness(self):

        renderer = self.create_renderer(
            surface_brightness=0.25
        )

        for block_renderer in renderer.get_block_renderers():

            self.assertEqual(
                block_renderer.surface_brightness,
                0.25
            )

            self.assertEqual(
                block_renderer.file_batch.surface_brightness,
                0.25
            )


    def test_custom_edge_thickness(self):

        renderer = self.create_renderer(
            edge_thickness=3.5
        )

        for block_renderer in renderer.get_block_renderers():

            self.assertEqual(
                block_renderer.edge_thickness,
                3.5
            )

            self.assertAlmostEqual(
                block_renderer.file_batch.edge_node
                .getRenderModeThickness(),
                3.5
            )


    def test_empty_layout(self):

        layout = self.create_layout(
            blocks=()
        )

        renderer = self.create_renderer(
            layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.block_count,
            0
        )

        self.assertEqual(
            renderer.file_count,
            0
        )

        self.assertEqual(
            renderer.block_renderer_count,
            0
        )

        self.assertEqual(
            renderer.materialised_file_count,
            0
        )

        self.assertEqual(
            renderer.visible_block_count,
            0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.surface_vertex_count,
            0
        )

        self.assertEqual(
            renderer.edge_vertex_count,
            0
        )

        self.assertEqual(
            renderer.triangle_count,
            0
        )

        self.assertEqual(
            renderer.edge_count,
            0
        )


    def test_layout_with_empty_block(self):

        blocks = (

            self.create_block(
                block_index=0,
                position=(24.0, 24.0, 0.0),
                file_count=3
            ),

            self.create_block(
                block_index=1,
                position=(-24.0, 24.0, 0.0),
                file_count=0
            )
        )

        layout = self.create_layout(
            blocks
        )

        renderer = self.create_renderer(
            layout
        )

        self.assertEqual(
            renderer.block_renderer_count,
            2
        )

        self.assertEqual(
            renderer.file_count,
            3
        )

        self.assertEqual(
            renderer.geometry_node_count,
            2
        )

        self.assertTrue(
            renderer.get_block_renderer(1).is_materialised
        )


    def test_hide(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertFalse(
            renderer.is_visible
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertTrue(
            renderer.node.isHidden()
        )


    def test_show(self):

        renderer = self.create_renderer()

        renderer.hide()

        renderer.show()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_block_count,
            3
        )


    def test_hide_affects_all_blocks(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertEqual(
            renderer.visible_block_count,
            0
        )

        for block_renderer in renderer.get_block_renderers():

            self.assertFalse(
                block_renderer.is_visible
            )


    def test_hide_preserves_geometry(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )

        self.assertEqual(
            renderer.materialised_file_count,
            10
        )


    def test_individual_block_visibility(self):

        renderer = self.create_renderer()

        block_renderer = renderer.get_block_renderer(
            1
        )

        block_renderer.hide()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_block_count,
            2
        )

        self.assertTrue(
            renderer.get_block_renderer(0).is_visible
        )

        self.assertTrue(
            renderer.get_block_renderer(2).is_visible
        )


    def test_environment_visibility_preserves_hidden_blocks(self):

        renderer = self.create_renderer()

        block_renderer = renderer.get_block_renderer(
            1
        )

        block_renderer.hide()

        renderer.hide()

        renderer.show()

        self.assertFalse(
            block_renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_block_count,
            2
        )


    def test_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertFalse(
            renderer.is_visible
        )

        self.assertIsNone(
            renderer.node
        )

        self.assertEqual(
            renderer.block_renderer_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroy_releases_all_block_renderers(self):

        renderer = self.create_renderer()

        blocks = renderer.get_block_renderers()

        renderer.destroy()

        for block_renderer in blocks:

            self.assertFalse(
                block_renderer.is_materialised
            )

            self.assertEqual(
                block_renderer.geometry_node_count,
                0
            )


    def test_destroy_preserves_logical_layout(self):

        renderer = self.create_renderer()

        layout = renderer.city_layout

        renderer.destroy()

        self.assertIs(
            renderer.city_layout,
            layout
        )

        self.assertEqual(
            renderer.block_count,
            3
        )

        self.assertEqual(
            renderer.file_count,
            10
        )


    def test_destroy_resets_rendering_statistics(self):

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertEqual(
            renderer.block_renderer_count,
            0
        )

        self.assertEqual(
            renderer.materialised_file_count,
            0
        )

        self.assertEqual(
            renderer.visible_block_count,
            0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.surface_vertex_count,
            0
        )

        self.assertEqual(
            renderer.edge_vertex_count,
            0
        )

        self.assertEqual(
            renderer.triangle_count,
            0
        )

        self.assertEqual(
            renderer.edge_count,
            0
        )


    def test_destroy_clears_block_lookup(self):

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertIsNone(
            renderer.get_block_renderer(0)
        )

        self.assertEqual(
            renderer.get_block_renderers(),
            ()
        )


    def test_destroy_is_idempotent(self):

        renderer = self.create_renderer()

        renderer.destroy()

        renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_visibility_methods_after_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        renderer.show()

        renderer.hide()

        self.assertFalse(
            renderer.is_visible
        )


    def test_recreate_after_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        renderer.create()

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.block_renderer_count,
            3
        )

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_recreation_replaces_existing_blocks(self):

        renderer = self.create_renderer()

        original_blocks = renderer.get_block_renderers()

        renderer.create()

        new_blocks = renderer.get_block_renderers()

        for original, replacement in zip(
            original_blocks,
            new_blocks
        ):

            self.assertIsNot(
                original,
                replacement
            )

            self.assertFalse(
                original.is_materialised
            )

            self.assertTrue(
                replacement.is_materialised
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_recreation_preserves_rendering_properties(self):

        renderer = self.create_renderer(
            surface_brightness=0.25,
            edge_thickness=3.5
        )

        renderer.create()

        for block_renderer in renderer.get_block_renderers():

            self.assertEqual(
                block_renderer.surface_brightness,
                0.25
            )

            self.assertEqual(
                block_renderer.edge_thickness,
                3.5
            )


    def test_recreation_restores_default_visibility(self):

        renderer = self.create_renderer()

        renderer.get_block_renderer(1).hide()

        renderer.hide()

        renderer.create()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_block_count,
            3
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.parent.attachNewNode(
            "unrelated"
        )

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_multiple_renderers_are_independent(self):

        first = self.create_renderer()

        second = self.create_renderer()

        first.hide()

        self.assertFalse(
            first.is_visible
        )

        self.assertTrue(
            second.is_visible
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(
            second.geometry_node_count,
            6
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_invalid_layout_type(self):

        with self.assertRaises(TypeError):

            self.create_renderer(
                layout="invalid"
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_duplicate_block_indices(self):

        blocks = (

            self.create_block(
                block_index=0,
                position=(24.0, 24.0, 0.0)
            ),

            self.create_block(
                block_index=0,
                position=(-24.0, 24.0, 0.0)
            )
        )

        layout = self.create_layout(
            blocks
        )

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate city block index"
        ):

            self.create_renderer(
                layout
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_surface_brightness(self):

        for value in (

            -0.1,

            1.1,

            math.inf,

            -math.inf,

            math.nan
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_renderer(
                        surface_brightness=value
                    )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_edge_thickness(self):

        for value in (

            0.0,

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_renderer(
                        edge_thickness=value
                    )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_empty_layout_validates_rendering_properties(self):

        layout = self.create_layout(
            blocks=()
        )

        with self.assertRaises(ValueError):

            self.create_renderer(
                layout,
                surface_brightness=-1.0
            )

        with self.assertRaises(ValueError):

            self.create_renderer(
                layout,
                edge_thickness=0.0
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_first_block_creation_failure(self):

        with patch(
            "rendering.batched_file_renderer.CityBlockRenderer",
            side_effect=RuntimeError(
                "Simulated block creation failure."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated block creation failure."
            ):

                self.create_renderer()

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_partial_creation_failure_releases_previous_blocks(self):

        created_blocks = []

        original = (
            BatchedFileRenderer.create_block_renderer
        )

        def create_block_renderer(
            instance,
            positioned_block
        ):

            if positioned_block.block_index == 2:

                raise RuntimeError(
                    "Simulated third block failure."
                )

            block_renderer = original(
                instance,
                positioned_block
            )

            created_blocks.append(
                block_renderer
            )

            return block_renderer

        with patch.object(
            BatchedFileRenderer,
            "create_block_renderer",
            new=create_block_renderer
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated third block failure."
            ):

                self.create_renderer()

        self.assertEqual(
            len(created_blocks),
            2
        )

        for block_renderer in created_blocks:

            self.assertFalse(
                block_renderer.is_materialised
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failed_recreation_leaves_no_geometry(self):

        renderer = self.create_renderer()

        original_blocks = renderer.get_block_renderers()

        with patch.object(
            renderer,
            "create_block_renderer",
            side_effect=RuntimeError(
                "Simulated recreation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create()

        for block_renderer in original_blocks:

            self.assertFalse(
                block_renderer.is_materialised
            )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.block_renderer_count,
            0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroy_continues_after_block_failure(self):

        renderer = self.create_renderer()

        blocks = renderer.get_block_renderers()

        first = blocks[0]

        self.addCleanup(
            first.destroy
        )

        with patch.object(
            first,
            "destroy",
            side_effect=RuntimeError(
                "Simulated block destruction failure."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated block destruction failure."
            ):

                renderer.destroy()

        for block_renderer in blocks[1:]:

            self.assertFalse(
                block_renderer.is_materialised
            )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.node
        )

        self.assertEqual(
            renderer.block_renderer_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroyed_individual_block_affects_materialisation(self):

        renderer = self.create_renderer()

        block_renderer = renderer.get_block_renderer(
            1
        )

        block_renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.materialised_file_count,
            5
        )

        self.assertEqual(
            renderer.geometry_node_count,
            4
        )


    def test_geometry_node_count_scales_with_blocks(self):

        blocks = []

        for index in range(20):

            block = self.create_block(
                block_index=index,
                position=(24.0 + index * 48.0, 24.0, 0.0),
                file_count=25,
                grid_x=index + 1,
                grid_y=1
            )

            blocks.append(
                block
            )

        bounds = EnvironmentBounds(
            minimum_x=-4.0,
            maximum_x=980.0,
            minimum_y=-4.0,
            maximum_y=52.0
        )

        layout = CityLayout(
            blocks=tuple(blocks),
            streets=(),
            bounds=bounds,
            ring_count=20
        )

        renderer = self.create_renderer(
            layout
        )

        self.assertEqual(
            renderer.file_count,
            500
        )

        self.assertEqual(
            renderer.block_renderer_count,
            20
        )

        self.assertEqual(
            renderer.geometry_node_count,
            40
        )

        self.assertEqual(
            renderer.surface_vertex_count,
            4000
        )

        self.assertEqual(
            renderer.edge_vertex_count,
            4000
        )

        self.assertEqual(
            renderer.triangle_count,
            6000
        )

        self.assertEqual(
            renderer.edge_count,
            6000
        )

        geometry_nodes = renderer.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry_nodes.getNumPaths(),
            40
        )


    def test_dynamic_metadata_disabled_by_default(self):

        renderer = self.create_renderer()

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


    def test_custom_file_metadata_policy(self):

        policy = FileMetadataPolicy(

            activation_distance=10.0,

            release_distance=20.0
        )

        renderer = self.create_dynamic_renderer(
            file_metadata_policy=policy
        )

        self.assertIs(

            renderer.file_metadata_policy,

            policy
        )

        self.assertIs(

            renderer.file_metadata_manager.policy,

            policy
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
                        enable_dynamic_metadata=value
                    )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_file_metadata_policy(self):

        with self.assertRaises(TypeError):

            self.create_renderer(
                file_metadata_policy={}
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_enabled_file_metadata_policy(self):

        with self.assertRaises(TypeError):

            self.create_renderer(

                enable_dynamic_metadata=True,

                file_metadata_policy={}
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_dynamic_metadata_creates_manager(self):

        renderer = self.create_dynamic_renderer()

        self.assertTrue(
            renderer.uses_dynamic_file_metadata
        )

        self.assertIsInstance(

            renderer.file_metadata_manager,

            FileMetadataManager
        )

        self.assertIs(

            renderer.file_metadata_manager.file_renderer,

            renderer
        )


    def test_dynamic_metadata_is_initially_empty(self):

        vertical_mock, top_mock = (
            self.mock_metadata_textures()
        )

        renderer = self.create_renderer(
            enable_dynamic_metadata=True
        )

        self.assertEqual(
            renderer.resident_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            0
        )

        self.assertEqual(
            renderer.visible_metadata_count,
            0
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            0
        )

        self.assertEqual(
            renderer.metadata_geometry_node_count,
            0
        )

        vertical_mock.assert_not_called()

        top_mock.assert_not_called()


    def test_manager_created_after_blocks(self):

        original = (
            BatchedFileRenderer.create_file_metadata_manager
        )

        def create_manager(instance):

            self.assertTrue(
                instance.is_materialised
            )

            self.assertEqual(

                instance.block_renderer_count,

                instance.block_count
            )

            return original(
                instance
            )

        with patch.object(

            BatchedFileRenderer,

            "create_file_metadata_manager",

            new=create_manager
        ):

            renderer = self.create_dynamic_renderer()

        self.assertIsNotNone(
            renderer.file_metadata_manager
        )


    def test_manager_creation_is_idempotent(self):

        renderer = self.create_dynamic_renderer()

        original_manager = (
            renderer.file_metadata_manager
        )

        renderer.create_file_metadata_manager()

        self.assertIs(

            renderer.file_metadata_manager,

            original_manager
        )


    def test_disabled_manager_creation_is_ignored(self):

        renderer = self.create_renderer()

        renderer.create_file_metadata_manager()

        self.assertIsNone(
            renderer.file_metadata_manager
        )


    def test_dynamic_metadata_with_empty_layout(self):

        layout = self.create_layout(
            blocks=()
        )

        renderer = self.create_dynamic_renderer(
            layout=layout
        )

        camera = self.create_metadata_camera()

        selection = renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.file_metadata_manager.file_count,
            0
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_disabled_metadata_update_is_ignored(self):

        renderer = self.create_renderer()

        result = renderer.update_file_metadata(

            camera=None,

            current_time=0.0
        )

        self.assertIsNone(
            result
        )


    def test_dynamic_metadata_update_creates_surface(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        selection = renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(

            selection.creation_file_ids,

            ((0, 0),)
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            1
        )

        self.assertEqual(
            renderer.resident_metadata_count,
            1
        )

        self.assertEqual(
            renderer.visible_metadata_count,
            1
        )


    def test_metadata_update_uses_renderer_coordinates(self):

        renderer = self.create_dynamic_renderer()

        renderer.node.setPos(
            100.0,
            200.0,
            50.0
        )

        camera = self.create_metadata_camera(
            position=(112.0, 212.0, 53.0)
        )

        manager = renderer.file_metadata_manager

        with patch.object(

            manager,

            "update",

            wraps=manager.update
        ) as update:

            renderer.update_file_metadata(

                camera=camera,

                current_time=0.0
            )

        update.assert_called_once_with(

            camera_position=(12.0, 12.0, 3.0),

            current_time=0.0
        )

        self.assertEqual(

            manager.get_materialised_file_ids(),

            ((0, 0),)
        )


    def test_metadata_update_with_rotated_renderer(self):

        renderer = self.create_dynamic_renderer()

        renderer.node.setPos(
            100.0,
            200.0,
            50.0
        )

        renderer.node.setH(
            90.0
        )

        camera = self.create_metadata_camera()

        camera.setPos(

            renderer.node,

            12.0,

            12.0,

            3.0
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(

            renderer.file_metadata_manager
            .get_materialised_file_ids(),

            ((0, 0),)
        )


    def test_metadata_update_with_transformed_parent(self):

        self.parent.setPos(
            100.0,
            200.0,
            50.0
        )

        self.parent.setH(
            45.0
        )

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(

            renderer.file_metadata_manager
            .get_materialised_file_ids(),

            ((0, 0),)
        )


    def test_metadata_update_respects_interval(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        selection = renderer.update_file_metadata(

            camera=camera,

            current_time=0.05
        )

        self.assertIsNone(
            selection
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            1
        )

        self.assertEqual(
            renderer.metadata_statistics.skipped_updates,
            1
        )


    def test_metadata_released_after_camera_movement(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        camera.setPos(
            1000.0,
            1000.0,
            1000.0
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.1
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            0
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            0
        )

        self.assertEqual(
            renderer.metadata_statistics.successful_releases,
            1
        )


    def test_disabled_metadata_statistics(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.resident_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            0
        )

        self.assertEqual(
            renderer.visible_metadata_count,
            0
        )

        self.assertEqual(
            renderer.metadata_geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.metadata_vertex_count,
            0
        )

        self.assertEqual(
            renderer.metadata_triangle_count,
            0
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            0
        )

        self.assertIsNone(
            renderer.metadata_statistics
        )


    def test_dynamic_metadata_geometry_statistics(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.metadata_geometry_node_count,
            2
        )

        self.assertEqual(
            renderer.metadata_vertex_count,
            20
        )

        self.assertEqual(
            renderer.metadata_triangle_count,
            10
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            2
        )


    def test_metadata_does_not_change_batch_statistics(self):

        renderer = self.create_dynamic_renderer()

        original_counts = (

            renderer.geometry_node_count,

            renderer.surface_vertex_count,

            renderer.edge_vertex_count,

            renderer.triangle_count,

            renderer.edge_count
        )

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        current_counts = (

            renderer.geometry_node_count,

            renderer.surface_vertex_count,

            renderer.edge_vertex_count,

            renderer.triangle_count,

            renderer.edge_count
        )

        self.assertEqual(
            current_counts,
            original_counts
        )


    def test_total_geometry_without_metadata(self):

        renderer = self.create_renderer()

        self.assertEqual(

            renderer.total_geometry_node_count,

            renderer.geometry_node_count
        )


    def test_total_geometry_with_metadata(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )

        self.assertEqual(
            renderer.metadata_geometry_node_count,
            2
        )

        self.assertEqual(
            renderer.total_geometry_node_count,
            8
        )


    def test_total_geometry_matches_scene_graph(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        for index in range(3):

            renderer.update_file_metadata(

                camera=camera,

                current_time=index * 0.1
            )

            geometry_nodes = renderer.node.findAllMatches(
                "**/+GeomNode"
            )

            self.assertEqual(

                geometry_nodes.getNumPaths(),

                renderer.total_geometry_node_count
            )

        camera.setPos(
            1000.0,
            1000.0,
            1000.0
        )

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.3
        )

        geometry_nodes = renderer.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(

            geometry_nodes.getNumPaths(),

            renderer.total_geometry_node_count
        )

        self.assertEqual(
            renderer.total_geometry_node_count,
            6
        )


    def test_metadata_statistics_are_snapshots(self):

        renderer = self.create_dynamic_renderer()

        statistics = renderer.metadata_statistics

        statistics.successful_creations = 100

        self.assertEqual(

            renderer.metadata_statistics.successful_creations,

            0
        )


    def test_metadata_residency_limit(self):

        policy = FileMetadataPolicy(

            maximum_materialised_metadata=2,

            maximum_releases_per_update=2
        )

        renderer = self.create_dynamic_renderer(
            file_metadata_policy=policy
        )

        camera = self.create_metadata_camera()

        for index in range(10):

            renderer.update_file_metadata(

                camera=camera,

                current_time=index * 0.1
            )

            self.assertLessEqual(
                renderer.resident_metadata_count,
                2
            )

        self.assertEqual(
            renderer.materialised_metadata_count,
            2
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            4
        )


    def test_hidden_renderer_skips_metadata_updates(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.hide()

        manager = renderer.file_metadata_manager

        with patch.object(

            manager,

            "update",

            wraps=manager.update
        ) as update:

            selection = renderer.update_file_metadata(

                camera=camera,

                current_time=0.0
            )

        update.assert_not_called()

        self.assertIsNone(
            selection
        )

        self.assertEqual(
            renderer.resident_metadata_count,
            0
        )


    def test_hidden_parent_skips_metadata_updates(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        self.parent.hide()

        selection = renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertIsNone(
            selection
        )

        self.assertEqual(
            renderer.resident_metadata_count,
            0
        )


    def test_hide_preserves_materialised_metadata(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.hide()

        self.assertEqual(
            renderer.materialised_metadata_count,
            1
        )

        self.assertEqual(
            renderer.visible_metadata_count,
            0
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            2
        )


    def test_show_restores_metadata_visibility(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.hide()

        renderer.show()

        self.assertEqual(
            renderer.visible_metadata_count,
            1
        )

        self.assertEqual(
            renderer.metadata_statistics.successful_creations,
            1
        )


    def test_metadata_updates_resume_after_show(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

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
            renderer.metadata_statistics.completed_updates,
            2
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            2
        )


    def test_hidden_block_metadata_visibility_is_preserved(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        block = renderer.get_block_renderer(
            0
        )

        block.hide()

        renderer.hide()

        renderer.show()

        self.assertEqual(
            renderer.materialised_metadata_count,
            1
        )

        self.assertEqual(
            renderer.visible_metadata_count,
            0
        )

        block.show()

        self.assertEqual(
            renderer.visible_metadata_count,
            1
        )


    def test_destroy_releases_metadata_manager(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        manager = renderer.file_metadata_manager

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertIsNone(
            renderer.file_metadata_manager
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


    def test_destroy_metadata_before_city_blocks(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        manager = renderer.file_metadata_manager

        blocks = renderer.get_block_renderers()

        original_destroy = manager.destroy

        def destroy_manager():

            for block in blocks:

                self.assertTrue(
                    block.is_materialised
                )

            original_destroy()

        with patch.object(

            manager,

            "destroy",

            side_effect=destroy_manager
        ) as destroy:

            renderer.destroy()

        destroy.assert_called_once()

        self.assertTrue(
            manager.is_destroyed
        )

        for block in blocks:

            self.assertFalse(
                block.is_materialised
            )


    def test_destroy_resets_metadata_statistics(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        renderer.destroy()

        self.assertEqual(
            renderer.resident_metadata_count,
            0
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            0
        )

        self.assertEqual(
            renderer.visible_metadata_count,
            0
        )

        self.assertEqual(
            renderer.metadata_geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.metadata_vertex_count,
            0
        )

        self.assertEqual(
            renderer.metadata_triangle_count,
            0
        )

        self.assertEqual(
            renderer.metadata_texture_count,
            0
        )

        self.assertEqual(
            renderer.total_geometry_node_count,
            0
        )

        self.assertIsNone(
            renderer.metadata_statistics
        )


    def test_dynamic_renderer_destroy_is_idempotent(self):

        renderer = self.create_dynamic_renderer()

        manager = renderer.file_metadata_manager

        renderer.destroy()

        statistics = manager.statistics

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(

            manager.statistics,

            statistics
        )


    def test_metadata_update_after_destroy_is_ignored(self):

        renderer = self.create_dynamic_renderer()

        renderer.destroy()

        selection = renderer.update_file_metadata(

            camera=None,

            current_time=0.0
        )

        self.assertIsNone(
            selection
        )


    def test_recreation_replaces_metadata_manager(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        original_manager = (
            renderer.file_metadata_manager
        )

        original_index = (
            original_manager.spatial_index
        )

        original_surface = (
            original_manager.get_metadata_surface((0, 0))
        )

        renderer.create()

        replacement_manager = (
            renderer.file_metadata_manager
        )

        self.assertTrue(
            original_manager.is_destroyed
        )

        self.assertFalse(
            original_surface.is_materialised
        )

        self.assertIsNot(

            replacement_manager,

            original_manager
        )

        self.assertIsNot(

            replacement_manager.spatial_index,

            original_index
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            0
        )

        self.assertEqual(
            renderer.metadata_statistics.completed_updates,
            0
        )


    def test_recreation_preserves_metadata_configuration(self):

        policy = FileMetadataPolicy(

            activation_distance=10.0,

            release_distance=20.0
        )

        renderer = self.create_dynamic_renderer(
            file_metadata_policy=policy
        )

        renderer.create()

        self.assertTrue(
            renderer.uses_dynamic_file_metadata
        )

        self.assertIs(

            renderer.file_metadata_policy,

            policy
        )

        self.assertIs(

            renderer.file_metadata_manager.policy,

            policy
        )


    def test_metadata_updates_work_after_recreation(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=100.0
        )

        renderer.create()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            renderer.materialised_metadata_count,
            1
        )

        self.assertEqual(
            renderer.metadata_statistics.completed_updates,
            1
        )


    def test_disabled_renderer_recreation_preserves_mode(self):

        renderer = self.create_renderer()

        renderer.create()

        self.assertFalse(
            renderer.uses_dynamic_file_metadata
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )


    def test_metadata_manager_creation_failure(self):

        with patch(

            "rendering.file_metadata_manager.FileMetadataManager",

            side_effect=RuntimeError(
                "Simulated metadata manager creation failure."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Simulated metadata manager creation failure."
            ):

                self.create_renderer(
                    enable_dynamic_metadata=True
                )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failed_manager_creation_releases_blocks(self):

        created_blocks = []

        original = (
            BatchedFileRenderer.create_block_renderer
        )

        def create_block(instance, positioned_block):

            block = original(

                instance,

                positioned_block
            )

            created_blocks.append(
                block
            )

            return block

        with patch.object(

            BatchedFileRenderer,

            "create_block_renderer",

            new=create_block
        ):

            with patch(

                "rendering.file_metadata_manager.FileMetadataManager",

                side_effect=RuntimeError(
                    "Simulated manager failure."
                )
            ):

                with self.assertRaises(RuntimeError):

                    self.create_renderer(
                        enable_dynamic_metadata=True
                    )

        self.assertEqual(
            len(created_blocks),
            3
        )

        for block in created_blocks:

            self.assertFalse(
                block.is_materialised
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failed_metadata_recreation_releases_resources(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        original_manager = (
            renderer.file_metadata_manager
        )

        with patch(

            "rendering.file_metadata_manager.FileMetadataManager",

            side_effect=RuntimeError(
                "Simulated manager recreation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create()

        self.assertTrue(
            original_manager.is_destroyed
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )

        self.assertIsNone(
            renderer.node
        )

        self.assertEqual(
            renderer.block_renderer_count,
            0
        )

        self.assertEqual(
            renderer.total_geometry_node_count,
            0
        )

        self.assertFalse(
            renderer.is_materialised
        )


    def test_failed_manager_destruction_preserves_blocks(self):

        renderer = self.create_dynamic_renderer()

        manager = renderer.file_metadata_manager

        blocks = renderer.get_block_renderers()

        original_node = renderer.node

        with patch.object(

            manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated manager destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        self.assertIs(

            renderer.file_metadata_manager,

            manager
        )

        self.assertIs(

            renderer.node,

            original_node
        )

        for block in blocks:

            self.assertTrue(
                block.is_materialised
            )

        self.assertFalse(
            manager.is_destroyed
        )

        renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertIsNone(
            renderer.node
        )


    def test_failed_surface_destruction_can_be_retried(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        manager = renderer.file_metadata_manager

        surface = manager.get_metadata_surface(
            (0, 0)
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
            renderer.resident_metadata_count,
            1
        )

        self.assertTrue(
            renderer.get_block_renderer(0).is_materialised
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


    def test_metadata_updates_suspended_after_failed_destruction(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        manager = renderer.file_metadata_manager

        with patch.object(

            manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        with patch.object(

            manager,

            "update",

            wraps=manager.update
        ) as update:

            result = renderer.update_file_metadata(

                camera=camera,

                current_time=0.0
            )

        self.assertIsNone(
            result
        )

        update.assert_not_called()


    def test_failed_destruction_prevents_recreation(self):

        renderer = self.create_dynamic_renderer()

        manager = renderer.file_metadata_manager

        original_node = renderer.node

        with patch.object(

            manager,

            "destroy",

            side_effect=RuntimeError(
                "Simulated destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create()

        self.assertIs(

            renderer.file_metadata_manager,

            manager
        )

        self.assertIs(

            renderer.node,

            original_node
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_block_failure_after_metadata_destruction(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        renderer.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        manager = renderer.file_metadata_manager

        blocks = renderer.get_block_renderers()

        first = blocks[0]

        self.addCleanup(
            first.destroy
        )

        with patch.object(

            first,

            "destroy",

            side_effect=RuntimeError(
                "Simulated block destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertIsNone(
            renderer.file_metadata_manager
        )

        self.assertIsNone(
            renderer.node
        )

        for block in blocks[1:]:

            self.assertFalse(
                block.is_materialised
            )

    def test_repeated_dynamic_renderer_recreation(self):

        renderer = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        original_child_count = (
            self.parent.getNumChildren()
        )

        for index in range(10):

            renderer.update_file_metadata(

                camera=camera,

                current_time=0.0
            )

            manager = renderer.file_metadata_manager

            self.assertEqual(
                renderer.materialised_metadata_count,
                1
            )

            renderer.create()

            self.assertTrue(
                manager.is_destroyed
            )

            self.assertEqual(
                manager.resident_metadata_count,
                0
            )

            self.assertEqual(
                renderer.materialised_metadata_count,
                0
            )

            self.assertEqual(
                renderer.total_geometry_node_count,
                6
            )

            self.assertEqual(

                self.parent.getNumChildren(),

                original_child_count
            )


    def test_dynamic_renderers_have_independent_managers(self):

        first = self.create_dynamic_renderer()

        second = self.create_dynamic_renderer()

        camera = self.create_metadata_camera()

        first.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            first.materialised_metadata_count,
            1
        )

        self.assertEqual(
            second.materialised_metadata_count,
            0
        )

        self.assertIsNot(

            first.file_metadata_manager,

            second.file_metadata_manager
        )

        second.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(
            second.materialised_metadata_count,
            1
        )


    def test_dynamic_and_disabled_renderers_are_independent(self):

        first = self.create_dynamic_renderer()

        second = self.create_renderer()

        camera = self.create_metadata_camera()

        first.update_file_metadata(

            camera=camera,

            current_time=0.0
        )

        self.assertEqual(
            first.materialised_metadata_count,
            1
        )

        self.assertIsNone(
            second.file_metadata_manager
        )

        self.assertEqual(
            second.total_geometry_node_count,
            6
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(
            second.total_geometry_node_count,
            6
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )