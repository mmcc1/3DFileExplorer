import math
import unittest

from datetime import datetime
from unittest.mock import patch

from panda3d.core import NodePath
from panda3d.core import GeomVertexReader

from models.file_metadata import FileMetadata

from layout.city_block import CityBlock
from layout.file_placement import FilePlacement
from layout.environment_bounds import EnvironmentBounds
from layout.positioned_city_block import PositionedCityBlock

from spatial.file_visual_properties import FileVisualProperties

from rendering.file_monolith_geometry import FileMonolithGeometry
from rendering.batched_file_monoliths import BatchedFileMonoliths
from rendering.city_block_renderer import CityBlockRenderer


class CityBlockRendererTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_environment"
        )

        self.addCleanup(
            self.parent.removeNode
        )


    def create_placement(
        self,
        name="example.txt",
        position=(0.0, 0.0, 0.0),
        dimensions=(2.0, 4.0, 6.0),
        colour=(0.0, 1.0, 1.0, 1.0)
    ):

        timestamp = datetime.now()

        metadata = FileMetadata(
            name=name,
            size_bytes=1024,
            created_at=timestamp,
            modified_at=timestamp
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


    def create_positioned_block(
        self,
        block_index=0,
        grid_x=1,
        grid_y=2,
        position=(24.0, 72.0, 0.0),
        placements=None
    ):

        if placements is None:

            placements = (

                self.create_placement(
                    name="first.txt",
                    position=(-10.0, 5.0, 0.0)
                ),

                self.create_placement(
                    name="second.pdf",
                    position=(5.0, -10.0, 0.0),
                    dimensions=(4.0, 2.0, 8.0),
                    colour=(1.0, 0.0, 0.0, 1.0)
                ),

                self.create_placement(
                    name="third.py",
                    position=(10.0, 10.0, 0.0),
                    dimensions=(2.0, 2.0, 4.0),
                    colour=(0.0, 1.0, 0.0, 1.0)
                )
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


    def create_renderer(
        self,
        positioned_block=None,
        **kwargs
    ):

        if positioned_block is None:

            positioned_block = (
                self.create_positioned_block()
            )

        renderer = CityBlockRenderer(
            parent=self.parent,
            positioned_block=positioned_block,
            **kwargs
        )

        self.addCleanup(
            renderer.destroy
        )

        return renderer


    def read_vertices(
        self,
        node,
        environment_coordinates=False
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

            if environment_coordinates:

                vertex = self.parent.getRelativePoint(
                    node,
                    vertex
                )

            vertices.append(
                tuple(vertex)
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


    def get_expected_local_vertices(
        self,
        positioned_block
    ):

        vertices = []

        for placement in positioned_block.block.files:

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


    def get_expected_environment_vertices(
        self,
        positioned_block
    ):

        vertices = []

        placements = (
            positioned_block.get_world_file_placements()
        )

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


    def test_positioned_block_is_preserved(self):

        positioned_block = self.create_positioned_block()

        renderer = self.create_renderer(
            positioned_block
        )

        self.assertIs(
            renderer.positioned_block,
            positioned_block
        )


    def test_logical_block_is_preserved(self):

        positioned_block = self.create_positioned_block()

        renderer = self.create_renderer(
            positioned_block
        )

        self.assertIs(
            renderer.block,
            positioned_block.block
        )


    def test_block_index(self):

        positioned_block = self.create_positioned_block(
            block_index=7
        )

        renderer = self.create_renderer(
            positioned_block
        )

        self.assertEqual(
            renderer.block_index,
            7
        )


    def test_grid_coordinates(self):

        positioned_block = self.create_positioned_block(
            grid_x=-2,
            grid_y=3
        )

        renderer = self.create_renderer(
            positioned_block
        )

        self.assertEqual(
            renderer.grid_x,
            -2
        )

        self.assertEqual(
            renderer.grid_y,
            3
        )


    def test_block_position(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.position,
            (24.0, 72.0, 0.0)
        )


    def test_block_bounds(self):

        renderer = self.create_renderer()

        expected = EnvironmentBounds(
            minimum_x=4.0,
            maximum_x=44.0,
            minimum_y=52.0,
            maximum_y=92.0
        )

        self.assertEqual(
            renderer.bounds,
            expected
        )


    def test_file_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.file_count,
            3
        )


    def test_node_name(self):

        positioned_block = self.create_positioned_block(
            block_index=12
        )

        renderer = self.create_renderer(
            positioned_block
        )

        self.assertEqual(
            renderer.node.getName(),
            "city_block_12"
        )


    def test_node_parent(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.node.getParent(),
            self.parent
        )


    def test_node_position(self):

        renderer = self.create_renderer()

        self.assertEqual(
            tuple(renderer.node.getPos()),
            renderer.position
        )


    def test_file_batch_type(self):

        renderer = self.create_renderer()

        self.assertIsInstance(
            renderer.file_batch,
            BatchedFileMonoliths
        )


    def test_file_batch_parent(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.file_batch.node.getParent(),
            renderer.node
        )


    def test_file_batch_has_no_additional_translation(self):

        renderer = self.create_renderer()

        self.assertEqual(
            tuple(renderer.file_batch.node.getPos()),
            (0.0, 0.0, 0.0)
        )


    def test_original_placement_collection_is_reused(self):

        renderer = self.create_renderer()

        self.assertIs(
            renderer.file_batch.placements,
            renderer.block.files
        )


    def test_original_placement_objects_are_reused(self):

        renderer = self.create_renderer()

        for original, stored in zip(
            renderer.block.files,
            renderer.file_batch.placements
        ):

            self.assertIs(
                original,
                stored
            )


    def test_world_placement_conversion_is_not_required(self):

        positioned_block = self.create_positioned_block()

        with patch.object(
            PositionedCityBlock,
            "get_world_file_placements",
            side_effect=AssertionError(
                "World placement conversion is not required."
            )
        ):

            renderer = self.create_renderer(
                positioned_block
            )

        self.assertTrue(
            renderer.is_materialised
        )


    def test_surface_vertices_remain_block_local(self):

        renderer = self.create_renderer()

        expected = self.get_expected_local_vertices(
            renderer.positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.surface_node
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_edge_vertices_remain_block_local(self):

        renderer = self.create_renderer()

        expected = self.get_expected_local_vertices(
            renderer.positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.edge_node
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_environment_surface_vertices(self):

        renderer = self.create_renderer()

        expected = self.get_expected_environment_vertices(
            renderer.positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_environment_edge_vertices(self):

        renderer = self.create_renderer()

        expected = self.get_expected_environment_vertices(
            renderer.positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.edge_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_negative_block_position(self):

        positioned_block = self.create_positioned_block(
            position=(-72.0, -24.0, 0.0)
        )

        renderer = self.create_renderer(
            positioned_block
        )

        expected = self.get_expected_environment_vertices(
            positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_elevated_block_position(self):

        positioned_block = self.create_positioned_block(
            position=(24.0, 72.0, 15.0)
        )

        renderer = self.create_renderer(
            positioned_block
        )

        expected = self.get_expected_environment_vertices(
            positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_fractional_block_position(self):

        positioned_block = self.create_positioned_block(
            position=(24.5, -72.25, 0.125)
        )

        renderer = self.create_renderer(
            positioned_block
        )

        expected = self.get_expected_environment_vertices(
            positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_transformed_environment_parent(self):

        self.parent.setPos(
            100.0,
            200.0,
            50.0
        )

        self.parent.setH(
            30.0
        )

        renderer = self.create_renderer()

        expected = self.get_expected_environment_vertices(
            renderer.positioned_block
        )

        actual = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            actual,
            expected
        )


    def test_surface_vertex_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.surface_vertex_count,
            24
        )


    def test_edge_vertex_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.edge_vertex_count,
            24
        )


    def test_triangle_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.triangle_count,
            36
        )


    def test_edge_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.edge_count,
            36
        )


    def test_geometry_node_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.geometry_node_count,
            2
        )


    def test_actual_geometry_node_count(self):

        renderer = self.create_renderer()

        geometry_nodes = renderer.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry_nodes.getNumPaths(),
            2
        )


    def test_custom_surface_brightness(self):

        renderer = self.create_renderer(
            surface_brightness=0.25
        )

        self.assertEqual(
            renderer.file_batch.surface_brightness,
            0.25
        )


    def test_custom_edge_thickness(self):

        renderer = self.create_renderer(
            edge_thickness=3.5
        )

        self.assertEqual(
            renderer.file_batch.edge_thickness,
            3.5
        )

        self.assertAlmostEqual(
            renderer.file_batch.edge_node.getRenderModeThickness(),
            3.5
        )


    def test_empty_block(self):

        positioned_block = self.create_positioned_block(
            placements=()
        )

        renderer = self.create_renderer(
            positioned_block
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.file_count,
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


    def test_hide(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertFalse(
            renderer.is_visible
        )

        self.assertTrue(
            renderer.node.isHidden()
        )

        self.assertTrue(
            renderer.is_materialised
        )


    def test_show(self):

        renderer = self.create_renderer()

        renderer.hide()

        renderer.show()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertFalse(
            renderer.node.isHidden()
        )


    def test_hidden_file_batch_affects_visibility(self):

        renderer = self.create_renderer()

        renderer.file_batch.hide()

        self.assertFalse(
            renderer.is_visible
        )

        renderer.show()

        self.assertTrue(
            renderer.is_visible
        )


    def test_hide_preserves_geometry(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertEqual(
            renderer.geometry_node_count,
            2
        )

        self.assertEqual(
            renderer.triangle_count,
            36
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

        self.assertIsNone(
            renderer.file_batch
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroy_releases_file_batch(self):

        renderer = self.create_renderer()

        batch = renderer.file_batch

        renderer.destroy()

        self.assertFalse(
            batch.is_materialised
        )

        self.assertEqual(
            batch.geometry_node_count,
            0
        )


    def test_destroy_preserves_logical_block(self):

        renderer = self.create_renderer()

        positioned_block = renderer.positioned_block

        renderer.destroy()

        self.assertIs(
            renderer.positioned_block,
            positioned_block
        )

        self.assertEqual(
            renderer.file_count,
            3
        )

        self.assertEqual(
            renderer.bounds,
            positioned_block.bounds
        )


    def test_destroy_resets_geometry_statistics(self):

        renderer = self.create_renderer()

        renderer.destroy()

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

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.geometry_node_count,
            2
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_recreation_replaces_existing_batch(self):

        renderer = self.create_renderer()

        original_batch = renderer.file_batch

        renderer.create()

        self.assertIsNot(
            renderer.file_batch,
            original_batch
        )

        self.assertFalse(
            original_batch.is_materialised
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_recreation_preserves_coordinates(self):

        renderer = self.create_renderer()

        original = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        renderer.create()

        recreated = self.read_vertices(
            renderer.file_batch.surface_node,
            environment_coordinates=True
        )

        self.assert_vertices_equal(
            recreated,
            original
        )


    def test_recreation_preserves_rendering_properties(self):

        renderer = self.create_renderer(
            surface_brightness=0.25,
            edge_thickness=3.5
        )

        renderer.create()

        self.assertEqual(
            renderer.file_batch.surface_brightness,
            0.25
        )

        self.assertEqual(
            renderer.file_batch.edge_thickness,
            3.5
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


    def test_multiple_blocks_are_independent(self):

        first_block = self.create_positioned_block(
            block_index=0,
            position=(24.0, 24.0, 0.0)
        )

        second_block = self.create_positioned_block(
            block_index=1,
            position=(72.0, 24.0, 0.0)
        )

        first = self.create_renderer(
            first_block
        )

        second = self.create_renderer(
            second_block
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            2
        )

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
            2
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_multiple_blocks_have_distinct_environment_vertices(self):

        first_block = self.create_positioned_block(
            block_index=0,
            position=(24.0, 24.0, 0.0)
        )

        second_block = self.create_positioned_block(
            block_index=1,
            position=(72.0, 24.0, 0.0),
            placements=first_block.block.files
        )

        first = self.create_renderer(
            first_block
        )

        second = self.create_renderer(
            second_block
        )

        first_vertices = self.read_vertices(
            first.file_batch.surface_node,
            environment_coordinates=True
        )

        second_vertices = self.read_vertices(
            second.file_batch.surface_node,
            environment_coordinates=True
        )

        for first_vertex, second_vertex in zip(
            first_vertices,
            second_vertices
        ):

            self.assertAlmostEqual(
                second_vertex[0] - first_vertex[0],
                48.0
            )

            self.assertAlmostEqual(
                second_vertex[1],
                first_vertex[1]
            )

            self.assertAlmostEqual(
                second_vertex[2],
                first_vertex[2]
            )


    def test_invalid_positioned_block_type(self):

        with self.assertRaises(TypeError):

            self.create_renderer(
                positioned_block="invalid"
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_position_length(self):

        for position in (

            (),

            (24.0,),

            (24.0, 72.0),

            (24.0, 72.0, 0.0, 1.0)
        ):

            with self.subTest(position=position):

                positioned_block = self.create_positioned_block(
                    position=position
                )

                with self.assertRaises(ValueError):

                    self.create_renderer(
                        positioned_block
                    )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_nonfinite_block_position(self):

        for value in (

            math.inf,

            -math.inf,

            math.nan
        ):

            for axis in range(3):

                position = [24.0, 72.0, 0.0]

                position[axis] = value

                with self.subTest(
                    axis=axis,
                    value=value
                ):

                    positioned_block = self.create_positioned_block(
                        position=tuple(position)
                    )

                    with self.assertRaises(ValueError):

                        self.create_renderer(
                            positioned_block
                        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_surface_brightness_is_cleaned_up(self):

        with self.assertRaises(ValueError):

            self.create_renderer(
                surface_brightness=-1.0
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_edge_thickness_is_cleaned_up(self):

        with self.assertRaises(ValueError):

            self.create_renderer(
                edge_thickness=0.0
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_file_geometry_is_cleaned_up(self):

        placements = (

            self.create_placement(),

            self.create_placement(
                dimensions=(0.0, 2.0, 4.0)
            )
        )

        positioned_block = self.create_positioned_block(
            placements=placements
        )

        with self.assertRaises(ValueError):

            self.create_renderer(
                positioned_block
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_batch_creation_failure_is_cleaned_up(self):

        with patch(
            "rendering.city_block_renderer.BatchedFileMonoliths",
            side_effect=RuntimeError(
                "Simulated batch creation failure."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated batch creation failure."
            ):

                self.create_renderer()

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failure_after_batch_creation_is_cleaned_up(self):

        original = CityBlockRenderer.create_file_batch

        def create_file_batch(instance):

            original(
                instance
            )

            raise RuntimeError(
                "Simulated post-creation failure."
            )

        with patch.object(
            CityBlockRenderer,
            "create_file_batch",
            new=create_file_batch
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated post-creation failure."
            ):

                self.create_renderer()

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failed_recreation_leaves_no_geometry(self):

        renderer = self.create_renderer()

        original_batch = renderer.file_batch

        with patch.object(
            renderer,
            "create_file_batch",
            side_effect=RuntimeError(
                "Simulated recreation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertFalse(
            original_batch.is_materialised
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_batch_destruction_failure_removes_block_node(self):

        renderer = self.create_renderer()

        batch = renderer.file_batch

        with patch.object(
            batch,
            "destroy",
            side_effect=RuntimeError(
                "Simulated batch destruction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.destroy()

        self.assertIsNone(
            renderer.node
        )

        self.assertIsNone(
            renderer.file_batch
        )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )

        batch.destroy()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )