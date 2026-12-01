import math
import unittest

from datetime import datetime
from unittest.mock import patch

from panda3d.core import Geom
from panda3d.core import GeomNode
from panda3d.core import GeomLines
from panda3d.core import GeomTriangles
from panda3d.core import GeomVertexReader
from panda3d.core import NodePath

from models.file_metadata import FileMetadata

from layout.file_placement import FilePlacement

from spatial.file_visual_properties import (
    FileVisualProperties
)

from rendering.file_monolith_geometry import (
    FileMonolithGeometry
)

from rendering.batched_file_monoliths import (
    BatchedFileMonoliths
)


class BatchedFileMonolithsTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_root"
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


    def create_placements(
        self,
        count=3
    ):

        placements = []

        for index in range(count):

            placement = self.create_placement(
                name=f"file_{index}.txt",
                position=(index * 10.0, 0.0, 0.0)
            )

            placements.append(
                placement
            )

        return tuple(
            placements
        )


    def create_batch(
        self,
        placements=None,
        **kwargs
    ):

        if placements is None:

            placements = self.create_placements()

        batch = BatchedFileMonoliths(
            parent=self.parent,
            placements=placements,
            **kwargs
        )

        self.addCleanup(
            batch.destroy
        )

        return batch


    def get_geometry(
        self,
        node
    ):

        geometry_node = node.node()

        self.assertIsInstance(
            geometry_node,
            GeomNode
        )

        self.assertEqual(
            geometry_node.getNumGeoms(),
            1
        )

        geometry = geometry_node.getGeom(
            0
        )

        return geometry


    def get_primitive(
        self,
        node
    ):

        geometry = self.get_geometry(
            node
        )

        self.assertEqual(
            geometry.getNumPrimitives(),
            1
        )

        primitive = geometry.getPrimitive(
            0
        )

        return primitive


    def read_vertices(
        self,
        node
    ):

        geometry = self.get_geometry(
            node
        )

        vertex_data = geometry.getVertexData()

        reader = GeomVertexReader(
            vertex_data,
            "vertex"
        )

        vertices = []

        while not reader.isAtEnd():

            vertex = reader.getData3f()

            vertices.append(
                tuple(vertex)
            )

        return tuple(
            vertices
        )


    def read_colours(
        self,
        node
    ):

        geometry = self.get_geometry(
            node
        )

        vertex_data = geometry.getVertexData()

        reader = GeomVertexReader(
            vertex_data,
            "color"
        )

        colours = []

        while not reader.isAtEnd():

            colour = reader.getData4f()

            colours.append(
                tuple(colour)
            )

        return tuple(
            colours
        )


    def assert_colour_equal(
        self,
        actual,
        expected
    ):

        for actual_component, expected_component in zip(
            actual,
            expected
        ):

            # V3c4 stores colours using packed
            # eight-bit colour components.

            self.assertAlmostEqual(
                actual_component,
                expected_component,
                delta=(1.0 / 255.0) + 1e-6
            )


    def test_batch_is_materialised(self):

        batch = self.create_batch()

        self.assertTrue(
            batch.is_materialised
        )


    def test_batch_node_name(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.node.getName(),
            "batched_file_monoliths"
        )


    def test_batch_parent(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.node.getParent(),
            self.parent
        )


    def test_file_count(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.file_count,
            3
        )


    def test_placements_are_preserved(self):

        placements = self.create_placements()

        batch = self.create_batch(
            placements
        )

        self.assertEqual(
            batch.placements,
            placements
        )

        for original, stored in zip(
            placements,
            batch.placements
        ):

            self.assertIs(
                original,
                stored
            )


    def test_placements_are_immutable_collection(self):

        placements = list(
            self.create_placements()
        )

        batch = self.create_batch(
            placements
        )

        placements.clear()

        self.assertIsInstance(
            batch.placements,
            tuple
        )

        self.assertEqual(
            batch.file_count,
            3
        )


    def test_generator_placements(self):

        placements = (

            placement

            for placement in self.create_placements()
        )

        batch = self.create_batch(
            placements
        )

        self.assertEqual(
            batch.file_count,
            3
        )


    def test_geometry_node_count(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.geometry_node_count,
            2
        )

        self.assertEqual(
            batch.node.getNumChildren(),
            2
        )


    def test_surface_node_name(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.surface_node.getName(),
            "batched_monolith_surfaces"
        )


    def test_edge_node_name(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.edge_node.getName(),
            "batched_monolith_edges"
        )


    def test_surface_vertex_count(self):

        batch = self.create_batch()

        geometry = self.get_geometry(
            batch.surface_node
        )

        vertex_data = geometry.getVertexData()

        self.assertEqual(
            vertex_data.getNumRows(),
            24
        )

        self.assertEqual(
            batch.surface_vertex_count,
            24
        )


    def test_edge_vertex_count(self):

        batch = self.create_batch()

        geometry = self.get_geometry(
            batch.edge_node
        )

        vertex_data = geometry.getVertexData()

        self.assertEqual(
            vertex_data.getNumRows(),
            24
        )

        self.assertEqual(
            batch.edge_vertex_count,
            24
        )


    def test_surface_primitive_type(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.surface_node
        )

        self.assertIsInstance(
            primitive,
            GeomTriangles
        )


    def test_edge_primitive_type(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.edge_node
        )

        self.assertIsInstance(
            primitive,
            GeomLines
        )


    def test_triangle_count(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.surface_node
        )

        self.assertEqual(
            primitive.getNumPrimitives(),
            36
        )

        self.assertEqual(
            batch.triangle_count,
            36
        )


    def test_edge_count(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.edge_node
        )

        self.assertEqual(
            primitive.getNumPrimitives(),
            36
        )

        self.assertEqual(
            batch.edge_count,
            36
        )


    def test_surface_index_count(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.surface_node
        )

        self.assertEqual(
            primitive.getNumVertices(),
            108
        )


    def test_edge_index_count(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.edge_node
        )

        self.assertEqual(
            primitive.getNumVertices(),
            72
        )


    def test_surface_index_type(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.surface_node
        )

        self.assertEqual(
            primitive.getIndexType(),
            Geom.NTUint32
        )


    def test_edge_index_type(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.edge_node
        )

        self.assertEqual(
            primitive.getIndexType(),
            Geom.NTUint32
        )


    def test_surface_vertices_match_geometry(self):

        placements = (

            self.create_placement(
                position=(10.0, 20.0, 3.0),
                dimensions=(2.0, 4.0, 6.0)
            ),

            self.create_placement(
                position=(-10.0, -20.0, 1.0),
                dimensions=(4.0, 2.0, 8.0)
            )
        )

        batch = self.create_batch(
            placements
        )

        expected = []

        for placement in placements:

            geometry = FileMonolithGeometry(
                position=placement.position,
                dimensions=placement.visual_properties.dimensions
            )

            expected.extend(
                geometry.corners
            )

        vertices = self.read_vertices(
            batch.surface_node
        )

        self.assertEqual(
            vertices,
            tuple(expected)
        )


    def test_edge_vertices_match_surface_vertices(self):

        batch = self.create_batch()

        surface_vertices = self.read_vertices(
            batch.surface_node
        )

        edge_vertices = self.read_vertices(
            batch.edge_node
        )

        self.assertEqual(
            surface_vertices,
            edge_vertices
        )


    def test_surface_indices_match_geometry(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.surface_node
        )

        expected = []

        for index, placement in enumerate(
            batch.placements
        ):

            geometry = FileMonolithGeometry(
                position=placement.position,
                dimensions=placement.visual_properties.dimensions
            )

            offset = index * 8

            for triangle in geometry.get_triangles():

                for vertex_index in triangle:

                    expected.append(
                        offset + vertex_index
                    )

        actual = [

            primitive.getVertex(index)

            for index in range(
                primitive.getNumVertices()
            )
        ]

        self.assertEqual(
            actual,
            expected
        )


    def test_edge_indices_match_geometry(self):

        batch = self.create_batch()

        primitive = self.get_primitive(
            batch.edge_node
        )

        expected = []

        for index in range(
            batch.file_count
        ):

            offset = index * 8

            for first, second in FileMonolithGeometry.EDGES:

                expected.extend(
                    (
                        offset + first,
                        offset + second
                    )
                )

        actual = [

            primitive.getVertex(index)

            for index in range(
                primitive.getNumVertices()
            )
        ]

        self.assertEqual(
            actual,
            expected
        )


    def test_surface_colours(self):

        placements = (

            self.create_placement(
                colour=(1.0, 0.0, 0.0, 1.0)
            ),

            self.create_placement(
                colour=(0.0, 1.0, 0.0, 1.0)
            ),

            self.create_placement(
                colour=(0.0, 0.0, 1.0, 1.0)
            )
        )

        batch = self.create_batch(
            placements
        )

        colours = self.read_colours(
            batch.surface_node
        )

        expected = (

            (0.08, 0.0, 0.0, 1.0),

            (0.0, 0.08, 0.0, 1.0),

            (0.0, 0.0, 0.08, 1.0)
        )

        for index, colour in enumerate(colours):

            self.assert_colour_equal(
                colour,
                expected[index // 8]
            )


    def test_edge_colours(self):

        placements = (

            self.create_placement(
                colour=(1.0, 0.0, 0.0, 1.0)
            ),

            self.create_placement(
                colour=(0.0, 1.0, 0.0, 1.0)
            ),

            self.create_placement(
                colour=(0.0, 0.0, 1.0, 1.0)
            )
        )

        batch = self.create_batch(
            placements
        )

        colours = self.read_colours(
            batch.edge_node
        )

        for index, colour in enumerate(colours):

            expected = (
                placements[index // 8]
                .visual_properties.colour
            )

            self.assert_colour_equal(
                colour,
                expected
            )


    def test_surface_alpha_is_preserved(self):

        placement = self.create_placement(
            colour=(1.0, 0.5, 0.25, 0.5)
        )

        batch = self.create_batch(
            (placement,)
        )

        colours = self.read_colours(
            batch.surface_node
        )

        for colour in colours:

            self.assert_colour_equal(
                colour,
                (0.08, 0.04, 0.02, 0.5)
            )


    def test_custom_surface_brightness(self):

        placement = self.create_placement(
            colour=(1.0, 0.5, 0.0, 1.0)
        )

        batch = self.create_batch(
            (placement,),
            surface_brightness=0.5
        )

        colours = self.read_colours(
            batch.surface_node
        )

        for colour in colours:

            self.assert_colour_equal(
                colour,
                (0.5, 0.25, 0.0, 1.0)
            )


    def test_zero_surface_brightness(self):

        batch = self.create_batch(
            surface_brightness=0.0
        )

        colours = self.read_colours(
            batch.surface_node
        )

        for colour in colours:

            self.assert_colour_equal(
                colour,
                (0.0, 0.0, 0.0, 1.0)
            )


    def test_full_surface_brightness(self):

        batch = self.create_batch(
            surface_brightness=1.0
        )

        self.assertEqual(
            self.read_colours(batch.surface_node),
            self.read_colours(batch.edge_node)
        )


    def test_default_edge_thickness(self):

        batch = self.create_batch()

        self.assertAlmostEqual(
            batch.edge_node.getRenderModeThickness(),
            2.0
        )


    def test_custom_edge_thickness(self):

        batch = self.create_batch(
            edge_thickness=3.5
        )

        self.assertAlmostEqual(
            batch.edge_node.getRenderModeThickness(),
            3.5
        )


    def test_edge_depth_offset(self):

        batch = self.create_batch()

        self.assertEqual(
            batch.edge_node.getDepthOffset(),
            1
        )


    def test_geometry_node_count_does_not_increase(self):

        placements = self.create_placements(
            count=100
        )

        batch = self.create_batch(
            placements
        )

        self.assertEqual(
            batch.geometry_node_count,
            2
        )

        self.assertEqual(
            batch.node.getNumChildren(),
            2
        )

        self.assertEqual(
            batch.surface_vertex_count,
            800
        )

        self.assertEqual(
            batch.triangle_count,
            1200
        )


    def test_empty_batch(self):

        batch = self.create_batch(
            ()
        )

        self.assertTrue(
            batch.is_materialised
        )

        self.assertEqual(
            batch.file_count,
            0
        )

        self.assertEqual(
            batch.geometry_node_count,
            0
        )

        self.assertEqual(
            batch.surface_vertex_count,
            0
        )

        self.assertEqual(
            batch.edge_vertex_count,
            0
        )

        self.assertEqual(
            batch.triangle_count,
            0
        )

        self.assertEqual(
            batch.edge_count,
            0
        )

        self.assertIsNone(
            batch.surface_node
        )

        self.assertIsNone(
            batch.edge_node
        )


    def test_hide(self):

        batch = self.create_batch()

        batch.hide()

        self.assertTrue(
            batch.node.isHidden()
        )

        self.assertTrue(
            batch.is_materialised
        )


    def test_show(self):

        batch = self.create_batch()

        batch.hide()

        batch.show()

        self.assertFalse(
            batch.node.isHidden()
        )


    def test_destroy(self):

        batch = self.create_batch()

        batch.destroy()

        self.assertFalse(
            batch.is_materialised
        )

        self.assertIsNone(
            batch.node
        )

        self.assertIsNone(
            batch.surface_node
        )

        self.assertIsNone(
            batch.edge_node
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroy_resets_geometry_statistics(self):

        batch = self.create_batch()

        batch.destroy()

        self.assertEqual(
            batch.geometry_node_count,
            0
        )

        self.assertEqual(
            batch.surface_vertex_count,
            0
        )

        self.assertEqual(
            batch.edge_vertex_count,
            0
        )

        self.assertEqual(
            batch.triangle_count,
            0
        )

        self.assertEqual(
            batch.edge_count,
            0
        )


    def test_destroy_preserves_placements(self):

        batch = self.create_batch()

        placements = batch.placements

        batch.destroy()

        self.assertIs(
            batch.placements,
            placements
        )

        self.assertEqual(
            batch.file_count,
            3
        )


    def test_destroy_is_idempotent(self):

        batch = self.create_batch()

        batch.destroy()

        batch.destroy()

        self.assertFalse(
            batch.is_materialised
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_visibility_methods_after_destroy(self):

        batch = self.create_batch()

        batch.destroy()

        batch.hide()

        batch.show()

        self.assertFalse(
            batch.is_materialised
        )


    def test_recreate_after_destroy(self):

        batch = self.create_batch()

        batch.destroy()

        batch.create()

        self.assertTrue(
            batch.is_materialised
        )

        self.assertEqual(
            batch.geometry_node_count,
            2
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_create_replaces_existing_geometry(self):

        batch = self.create_batch()

        batch.create()

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )

        self.assertEqual(
            batch.node.getNumChildren(),
            2
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.parent.attachNewNode(
            "unrelated"
        )

        batch = self.create_batch()

        batch.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_multiple_batches_are_independent(self):

        first = self.create_batch()

        second = self.create_batch()

        first.destroy()

        self.assertFalse(
            first.is_materialised
        )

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


    def test_invalid_placement_type(self):

        with self.assertRaises(TypeError):

            self.create_batch(
                ("invalid",)
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_colour_length(self):

        placement = self.create_placement(
            colour=(1.0, 0.0, 0.0)
        )

        with self.assertRaises(ValueError):

            self.create_batch(
                (placement,)
            )


    def test_invalid_colour_components(self):

        for value in (
            -0.1,
            1.1,
            math.inf,
            -math.inf,
            math.nan
        ):

            with self.subTest(value=value):

                placement = self.create_placement(
                    colour=(value, 0.0, 0.0, 1.0)
                )

                with self.assertRaises(ValueError):

                    self.create_batch(
                        (placement,)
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

                    self.create_batch(
                        surface_brightness=value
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

                    self.create_batch(
                        edge_thickness=value
                    )


    def test_invalid_geometry_is_cleaned_up(self):

        placements = (

            self.create_placement(),

            self.create_placement(
                dimensions=(0.0, 2.0, 4.0)
            )
        )

        with self.assertRaises(ValueError):

            self.create_batch(
                placements
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_partial_materialisation_failure(self):

        original = (
            BatchedFileMonoliths.create_geometry_node
        )

        def create_geometry_node(
            instance,
            name,
            vertex_data,
            primitive
        ):

            if name == "batched_monolith_edges":

                raise RuntimeError(
                    "Simulated edge geometry failure."
                )

            return original(
                instance,
                name,
                vertex_data,
                primitive
            )

        with patch.object(
            BatchedFileMonoliths,
            "create_geometry_node",
            new=create_geometry_node
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated edge geometry failure."
            ):

                self.create_batch()

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failed_recreation_leaves_no_geometry(self):

        batch = self.create_batch()

        with patch.object(
            batch,
            "create_geometry",
            side_effect=RuntimeError(
                "Simulated geometry failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                batch.create()

        self.assertFalse(
            batch.is_materialised
        )

        self.assertEqual(
            batch.geometry_node_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )