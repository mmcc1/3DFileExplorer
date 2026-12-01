import math
import unittest

from dataclasses import replace
from unittest.mock import patch

from panda3d.core import Geom
from panda3d.core import GeomNode
from panda3d.core import GeomLines
from panda3d.core import GeomTriangles
from panda3d.core import GeomVertexReader
from panda3d.core import InternalName
from panda3d.core import NodePath
from panda3d.core import Point3

from layout.gateway_placement import GatewayPlacement

from layout.rotated_rectangle_bounds import (
    RotatedRectangleBounds
)

from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from rendering.batched_gateway_structures import (
    BatchedGatewayStructures
)

from rendering.gateway_structure_geometry import (
    GatewayStructureGeometry
)

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class BatchedGatewayStructuresTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.batches = []


    def tearDown(self):

        for batch in self.batches:

            batch.destroy()

        self.root.removeNode()


    def create_placement(
        self,
        index=0,
        gateway_type=GatewayType.CHILD_DIRECTORY,
        position=(0.0, 0.0, 0.0),
        heading=0.0,
        visual_properties=None
    ):

        if visual_properties is None:

            visual_properties = GatewayVisualProperties(
                gateway_type=gateway_type
            )

        if gateway_type == GatewayType.DRIVE_HUB:

            destination_path = None

        elif gateway_type == GatewayType.DRIVE:

            destination_path = "D:\\"

        else:

            destination_path = (
                f"C:\\Example\\Gateway_{index}"
            )

        metadata = GatewayMetadata(

            name=f"Gateway_{index}",

            destination_path=destination_path,

            gateway_type=gateway_type
        )

        bounds = RotatedRectangleBounds.calculate(

            position=position,

            width=visual_properties.width,

            depth=visual_properties.depth,

            heading=heading
        )

        placement = GatewayPlacement(

            metadata=metadata,

            visual_properties=visual_properties,

            position=position,

            heading=heading,

            reserved_bounds=bounds
        )

        return placement


    def create_placements(
        self,
        count
    ):

        placements = []

        for index in range(count):

            placement = self.create_placement(

                index=index,

                position=(
                    index * 10.0,
                    0.0,
                    0.0
                )
            )

            placements.append(
                placement
            )

        return tuple(
            placements
        )


    def create_batch(
        self,
        placements
    ):

        batch = BatchedGatewayStructures(

            parent=self.root,

            placements=placements
        )

        self.batches.append(
            batch
        )

        return batch


    def get_geometry(
        self,
        node
    ):

        return node.node().getGeom(
            0
        )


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


    def read_primitives(
        self,
        node
    ):

        geometry = self.get_geometry(
            node
        )

        primitive = geometry.getPrimitive(
            0
        )

        primitives = []

        for index in range(
            primitive.getNumPrimitives()
        ):

            start = primitive.getPrimitiveStart(
                index
            )

            end = primitive.getPrimitiveEnd(
                index
            )

            indices = tuple(

                primitive.getVertex(vertex_index)

                for vertex_index in range(start, end)
            )

            primitives.append(
                indices
            )

        return tuple(
            primitives
        )


    def assert_coordinates_equal(
        self,
        actual,
        expected
    ):

        self.assertEqual(
            len(actual),
            len(expected)
        )

        for actual_value, expected_value in zip(
            actual,
            expected
        ):

            self.assertAlmostEqual(

                actual_value,

                expected_value,

                delta=0.0001
            )


    def assert_colour_equal(
        self,
        actual,
        expected
    ):

        self.assertEqual(
            len(actual),
            4
        )

        for actual_value, expected_value in zip(
            actual,
            expected
        ):

            self.assertAlmostEqual(

                actual_value,

                expected_value,

                delta=0.000001
            )


    def test_empty_batch(self):

        batch = self.create_batch(
            ()
        )

        self.assertTrue(
            batch.is_materialised
        )

        self.assertEqual(
            batch.gateway_count,
            0
        )

        self.assertEqual(
            batch.component_count,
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


    def test_single_gateway_counts(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        self.assertEqual(
            batch.gateway_count,
            1
        )

        self.assertEqual(
            batch.component_count,
            3
        )

        self.assertEqual(
            batch.surface_vertex_count,
            24
        )

        self.assertEqual(
            batch.edge_vertex_count,
            24
        )

        self.assertEqual(
            batch.triangle_count,
            36
        )

        self.assertEqual(
            batch.edge_count,
            36
        )

        self.assertEqual(
            batch.geometry_node_count,
            2
        )


    def test_multiple_gateway_counts(self):

        batch = self.create_batch(
            self.create_placements(6)
        )

        self.assertEqual(
            batch.gateway_count,
            6
        )

        self.assertEqual(
            batch.component_count,
            18
        )

        self.assertEqual(
            batch.surface_vertex_count,
            144
        )

        self.assertEqual(
            batch.edge_vertex_count,
            144
        )

        self.assertEqual(
            batch.triangle_count,
            216
        )

        self.assertEqual(
            batch.edge_count,
            216
        )

        self.assertEqual(
            batch.geometry_node_count,
            2
        )


    def test_large_batch_geometry_node_count(self):

        batch = self.create_batch(
            self.create_placements(1000)
        )

        nodes = batch.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            nodes.getNumPaths(),
            2
        )

        self.assertEqual(
            batch.surface_vertex_count,
            24000
        )

        self.assertEqual(
            batch.triangle_count,
            36000
        )


    def test_actual_geometry_node_types(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        self.assertIsInstance(
            batch.surface_node.node(),
            GeomNode
        )

        self.assertIsInstance(
            batch.edge_node.node(),
            GeomNode
        )


    def test_primitive_types(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        surface = self.get_geometry(
            batch.surface_node
        )

        edges = self.get_geometry(
            batch.edge_node
        )

        self.assertIsInstance(

            surface.getPrimitive(0),

            GeomTriangles
        )

        self.assertIsInstance(

            edges.getPrimitive(0),

            GeomLines
        )


    def test_actual_vertex_counts(self):

        batch = self.create_batch(
            self.create_placements(6)
        )

        for node in (

            batch.surface_node,

            batch.edge_node
        ):

            geometry = self.get_geometry(
                node
            )

            vertex_data = geometry.getVertexData()

            self.assertEqual(

                vertex_data.getNumRows(),

                144
            )


    def test_actual_primitive_counts(self):

        batch = self.create_batch(
            self.create_placements(6)
        )

        triangles = self.read_primitives(
            batch.surface_node
        )

        edges = self.read_primitives(
            batch.edge_node
        )

        self.assertEqual(
            len(triangles),
            216
        )

        self.assertEqual(
            len(edges),
            216
        )


    def test_vertex_format(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        for node in (

            batch.surface_node,

            batch.edge_node
        ):

            geometry = self.get_geometry(
                node
            )

            vertex_data = geometry.getVertexData()

            vertex_format = vertex_data.getFormat()

            self.assertEqual(

                vertex_format.getNumArrays(),

                1
            )

            array_format = vertex_format.getArray(
                0
            )

            position = array_format.getColumn(
                InternalName.getVertex()
            )

            colour = array_format.getColumn(
                InternalName.getColor()
            )

            self.assertEqual(

                position.getNumComponents(),

                3
            )

            self.assertEqual(

                position.getNumericType(),

                Geom.NTFloat32
            )

            self.assertEqual(

                colour.getNumComponents(),

                4
            )

            self.assertEqual(

                colour.getNumericType(),

                Geom.NTFloat32
            )

            self.assertEqual(

                colour.getContents(),

                Geom.CColor
            )


    def test_index_types(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        for node in (

            batch.surface_node,

            batch.edge_node
        ):

            geometry = self.get_geometry(
                node
            )

            primitive = geometry.getPrimitive(
                0
            )

            self.assertEqual(

                primitive.getIndexType(),

                Geom.NTUint32
            )


    def test_surface_and_edge_vertices_match(self):

        batch = self.create_batch(
            self.create_placements(6)
        )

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


    def test_vertices_match_gateway_geometry(self):

        placements = (

            self.create_placement(

                index=0,

                position=(10.0, 20.0, 3.0),

                heading=45.0
            ),

            self.create_placement(

                index=1,

                position=(-30.0, 50.0, 5.0),

                heading=270.0
            )
        )

        batch = self.create_batch(
            placements
        )

        actual = self.read_vertices(
            batch.surface_node
        )

        expected = []

        for placement in placements:

            geometry = GatewayStructureGeometry(

                position=placement.position,

                visual_properties=placement.visual_properties,

                heading=placement.heading
            )

            expected.extend(
                geometry.vertices
            )

        self.assertEqual(
            len(actual),
            len(expected)
        )

        for actual_vertex, expected_vertex in zip(
            actual,
            expected
        ):

            self.assert_coordinates_equal(

                actual_vertex,

                expected_vertex
            )


    def test_heading_matches_panda3d_transform(self):

        for heading in (

            0.0,

            37.5,

            90.0,

            180.0,

            270.0,

            -45.0,

            450.0
        ):

            with self.subTest(heading=heading):

                placement = self.create_placement(

                    position=(10.0, -20.0, 5.0),

                    heading=heading
                )

                batch = self.create_batch(
                    (placement,)
                )

                reference = self.root.attachNewNode(
                    "reference_gateway"
                )

                try:

                    reference.setPos(
                        *placement.position
                    )

                    reference.setH(
                        heading
                    )

                    geometry = GatewayStructureGeometry(

                        position=placement.position,

                        visual_properties=placement.visual_properties,

                        heading=heading
                    )

                    actual = self.read_vertices(
                        batch.surface_node
                    )

                    for index, vertex in enumerate(
                        geometry.local_vertices
                    ):

                        expected = self.root.getRelativePoint(

                            reference,

                            Point3(*vertex)
                        )

                        self.assert_coordinates_equal(

                            actual[index],

                            tuple(expected)
                        )

                finally:

                    reference.removeNode()

                    batch.destroy()


    def test_triangle_indices_match_geometry(self):

        placements = self.create_placements(
            3
        )

        batch = self.create_batch(
            placements
        )

        actual = self.read_primitives(
            batch.surface_node
        )

        expected = []

        offset = 0

        for placement in placements:

            geometry = GatewayStructureGeometry(

                position=placement.position,

                visual_properties=placement.visual_properties,

                heading=placement.heading
            )

            for triangle in geometry.get_triangles():

                expected.append(
                    tuple(

                        offset + index

                        for index in triangle
                    )
                )

            offset += geometry.vertex_count

        self.assertEqual(

            actual,

            tuple(expected)
        )


    def test_edge_indices_match_geometry(self):

        placements = self.create_placements(
            3
        )

        batch = self.create_batch(
            placements
        )

        actual = self.read_primitives(
            batch.edge_node
        )

        expected = []

        offset = 0

        for placement in placements:

            geometry = GatewayStructureGeometry(

                position=placement.position,

                visual_properties=placement.visual_properties,

                heading=placement.heading
            )

            for first, second in geometry.get_edges():

                expected.append(
                    (
                        offset + first,
                        offset + second
                    )
                )

            offset += geometry.vertex_count

        self.assertEqual(

            actual,

            tuple(expected)
        )


    def test_primitives_do_not_connect_gateways(self):

        batch = self.create_batch(
            self.create_placements(6)
        )

        for node in (

            batch.surface_node,

            batch.edge_node
        ):

            primitives = self.read_primitives(
                node
            )

            for primitive in primitives:

                gateway_indices = {

                    index // 24

                    for index in primitive
                }

                self.assertEqual(

                    len(gateway_indices),

                    1
                )


    def test_mixed_gateway_colours(self):

        placements = []

        for index, gateway_type in enumerate(
            GatewayType
        ):

            placement = self.create_placement(

                index=index,

                gateway_type=gateway_type,

                position=(
                    index * 10.0,
                    0.0,
                    0.0
                )
            )

            placements.append(
                placement
            )

        batch = self.create_batch(
            placements
        )

        surface_colours = self.read_colours(
            batch.surface_node
        )

        edge_colours = self.read_colours(
            batch.edge_node
        )

        for index, placement in enumerate(
            placements
        ):

            properties = placement.visual_properties

            red, green, blue, alpha = (
                properties.colour
            )

            brightness = properties.surface_brightness

            expected_surface = (

                red * brightness,

                green * brightness,

                blue * brightness,

                alpha
            )

            start = index * 24

            end = start + 24

            for colour in surface_colours[start:end]:

                self.assert_colour_equal(

                    colour,

                    expected_surface
                )

            for colour in edge_colours[start:end]:

                self.assert_colour_equal(

                    colour,

                    properties.colour
                )


    def test_mixed_surface_brightness(self):

        placements = []

        for index, brightness in enumerate(
            (0.0, 0.08, 0.5, 1.0)
        ):

            properties = GatewayVisualProperties(

                gateway_type=GatewayType.CHILD_DIRECTORY,

                surface_brightness=brightness
            )

            placement = self.create_placement(

                index=index,

                visual_properties=properties
            )

            placements.append(
                placement
            )

        batch = self.create_batch(
            placements
        )

        colours = self.read_colours(
            batch.surface_node
        )

        for index, placement in enumerate(
            placements
        ):

            properties = placement.visual_properties

            red, green, blue, alpha = (
                properties.colour
            )

            brightness = properties.surface_brightness

            expected = (

                red * brightness,

                green * brightness,

                blue * brightness,

                alpha
            )

            start = index * 24

            end = start + 24

            for colour in colours[start:end]:

                self.assert_colour_equal(

                    colour,

                    expected
                )


    def test_custom_dimensions(self):

        properties = GatewayVisualProperties(

            gateway_type=GatewayType.CHILD_DIRECTORY,

            width=12.0,

            height=10.0,

            depth=2.0,

            pillar_width=1.5,

            header_height=2.0
        )

        placement = self.create_placement(
            visual_properties=properties
        )

        batch = self.create_batch(
            (placement,)
        )

        vertices = self.read_vertices(
            batch.surface_node
        )

        expected_dimensions = (

            properties.width,

            properties.depth,

            properties.height
        )

        for axis, expected in enumerate(
            expected_dimensions
        ):

            coordinates = [

                vertex[axis]

                for vertex in vertices
            ]

            dimension = (

                max(coordinates)

                - min(coordinates)
            )

            self.assertAlmostEqual(

                dimension,

                expected,

                places=5
            )


    def test_edge_thickness(self):

        properties = GatewayVisualProperties(

            gateway_type=GatewayType.CHILD_DIRECTORY,

            edge_thickness=3.5
        )

        placement = self.create_placement(
            visual_properties=properties
        )

        batch = self.create_batch(
            (placement,)
        )

        self.assertAlmostEqual(

            batch.edge_thickness,

            3.5
        )

        self.assertAlmostEqual(

            batch.edge_node.getRenderModeThickness(),

            3.5
        )


    def test_edge_depth_offset(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        self.assertEqual(

            batch.edge_node.getDepthOffset(),

            1
        )


    def test_placements_are_preserved(self):

        placements = list(
            self.create_placements(3)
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
            batch.gateway_count,
            3
        )


    def test_mixed_edge_thickness_is_rejected(self):

        first = self.create_placement()

        properties = replace(

            first.visual_properties,

            edge_thickness=4.0
        )

        second = replace(

            first,

            visual_properties=properties
        )

        with self.assertRaises(ValueError):

            self.create_batch(
                (first, second)
            )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_invalid_placement(self):

        with self.assertRaises(TypeError):

            self.create_batch(
                ("invalid",)
            )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_mismatched_gateway_type(self):

        placement = self.create_placement()

        properties = replace(

            placement.visual_properties,

            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        invalid = replace(

            placement,

            visual_properties=properties
        )

        with self.assertRaises(ValueError):

            self.create_batch(
                (invalid,)
            )


    def test_non_finite_edge_thickness(self):

        placement = self.create_placement()

        for thickness in (

            math.inf,

            math.nan
        ):

            with self.subTest(thickness=thickness):

                properties = replace(

                    placement.visual_properties,

                    edge_thickness=thickness
                )

                invalid = replace(

                    placement,

                    visual_properties=properties
                )

                with self.assertRaises(ValueError):

                    self.create_batch(
                        (invalid,)
                    )


    def test_non_finite_heading(self):

        placement = self.create_placement()

        invalid = replace(

            placement,

            heading=math.nan
        )

        with self.assertRaises(ValueError):

            self.create_batch(
                (invalid,)
            )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_show_and_hide(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        self.assertTrue(
            batch.is_visible
        )

        batch.hide()

        self.assertFalse(
            batch.is_visible
        )

        self.assertTrue(
            batch.is_materialised
        )

        batch.show()

        self.assertTrue(
            batch.is_visible
        )


    def test_destroy(self):

        batch = self.create_batch(
            self.create_placements(3)
        )

        batch.destroy()

        self.assertFalse(
            batch.is_materialised
        )

        self.assertFalse(
            batch.is_visible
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
            batch.gateway_count,
            3
        )

        self.assertEqual(
            batch.component_count,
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

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_repeated_destroy(self):

        batch = self.create_batch(
            self.create_placements(1)
        )

        batch.destroy()

        batch.destroy()

        self.assertFalse(
            batch.is_materialised
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_recreate_after_destroy(self):

        batch = self.create_batch(
            self.create_placements(3)
        )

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
            batch.surface_vertex_count,
            72
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_repeated_create(self):

        batch = self.create_batch(
            self.create_placements(3)
        )

        for _ in range(5):

            batch.create()

            self.assertEqual(

                self.root.getNumChildren(),

                1
            )

            nodes = self.root.findAllMatches(
                "**/+GeomNode"
            )

            self.assertEqual(

                nodes.getNumPaths(),

                2
            )


    def test_independent_batches(self):

        first = self.create_batch(
            self.create_placements(3)
        )

        second = self.create_batch(
            self.create_placements(6)
        )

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

            self.root.getNumChildren(),

            1
        )


    def test_geometry_creation_failure_cleanup(self):

        with patch.object(

            BatchedGatewayStructures,

            "create_geometry",

            side_effect=RuntimeError(
                "Simulated geometry failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                self.create_batch(
                    self.create_placements(1)
                )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_partial_geometry_creation_failure_cleanup(self):

        original = (
            BatchedGatewayStructures.create_geometry_node
        )

        def create_geometry_node(
            batch,
            name,
            vertex_data,
            primitive
        ):

            if name == "batched_gateway_edges":

                raise RuntimeError(
                    "Simulated edge geometry failure."
                )

            return original(

                batch,

                name,

                vertex_data,

                primitive
            )

        with patch.object(

            BatchedGatewayStructures,

            "create_geometry_node",

            new=create_geometry_node
        ):

            with self.assertRaises(RuntimeError):

                self.create_batch(
                    self.create_placements(1)
                )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )

        nodes = self.root.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(

            nodes.getNumPaths(),

            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )