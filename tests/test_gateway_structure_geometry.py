import math
import unittest

from dataclasses import FrozenInstanceError
from dataclasses import replace

from models.gateway_type import GatewayType

from rendering.file_monolith_geometry import (
    FileMonolithGeometry
)

from rendering.gateway_structure_geometry import (
    GatewayStructureGeometry
)

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class GatewayStructureGeometryTests(unittest.TestCase):

    def setUp(self):

        self.properties = GatewayVisualProperties(
            gateway_type=GatewayType.CHILD_DIRECTORY
        )


    def create_geometry(
        self,
        position=(0.0, 0.0, 0.0),
        heading=0.0,
        visual_properties=None
    ):

        if visual_properties is None:

            visual_properties = self.properties

        geometry = GatewayStructureGeometry(

            position=position,

            visual_properties=visual_properties,

            heading=heading
        )

        return geometry


    def assert_vertex_equal(
        self,
        actual,
        expected
    ):

        self.assertEqual(
            len(actual),
            3
        )

        for actual_value, expected_value in zip(
            actual,
            expected
        ):

            self.assertAlmostEqual(
                actual_value,
                expected_value,
                places=9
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

            self.assert_vertex_equal(
                actual_vertex,
                expected_vertex
            )


    def test_component_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.component_count,
            3
        )


    def test_component_types(self):

        geometry = self.create_geometry()

        for component in geometry.components:

            self.assertIsInstance(
                component,
                FileMonolithGeometry
            )


    def test_component_order(self):

        geometry = self.create_geometry()

        self.assertIs(
            geometry.components[0],
            geometry.left_pillar
        )

        self.assertIs(
            geometry.components[1],
            geometry.right_pillar
        )

        self.assertIs(
            geometry.components[2],
            geometry.header
        )


    def test_visual_properties_are_preserved(self):

        geometry = self.create_geometry()

        self.assertIs(
            geometry.visual_properties,
            self.properties
        )


    def test_left_pillar_position(self):

        geometry = self.create_geometry()

        self.assert_vertex_equal(

            geometry.left_pillar.position,

            (
                -self.properties.pillar_offset,
                0.0,
                0.0
            )
        )


    def test_right_pillar_position(self):

        geometry = self.create_geometry()

        self.assert_vertex_equal(

            geometry.right_pillar.position,

            (
                self.properties.pillar_offset,
                0.0,
                0.0
            )
        )


    def test_header_position(self):

        geometry = self.create_geometry()

        self.assert_vertex_equal(

            geometry.header.position,

            (
                0.0,
                0.0,
                self.properties.entrance_height
            )
        )


    def test_pillar_dimensions(self):

        geometry = self.create_geometry()

        self.assertEqual(

            geometry.left_pillar.dimensions,

            self.properties.pillar_dimensions
        )

        self.assertEqual(

            geometry.right_pillar.dimensions,

            self.properties.pillar_dimensions
        )


    def test_header_dimensions(self):

        geometry = self.create_geometry()

        self.assertEqual(

            geometry.header.dimensions,

            self.properties.header_dimensions
        )


    def test_vertex_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.vertex_count,
            24
        )

        self.assertEqual(
            len(geometry.local_vertices),
            24
        )


    def test_face_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.face_count,
            18
        )


    def test_triangle_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.triangle_count,
            36
        )

        self.assertEqual(
            len(geometry.get_triangles()),
            36
        )


    def test_edge_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.edge_count,
            36
        )

        self.assertEqual(
            len(geometry.get_edges()),
            36
        )


    def test_local_vertices_match_components(self):

        geometry = self.create_geometry()

        expected = []

        for component in geometry.components:

            expected.extend(
                component.corners
            )

        self.assertEqual(

            geometry.local_vertices,

            tuple(expected)
        )


    def test_default_vertices_match_local_vertices(self):

        geometry = self.create_geometry()

        self.assertEqual(

            geometry.vertices,

            geometry.local_vertices
        )


    def test_translated_vertices(self):

        position = (
            10.0,
            -20.0,
            3.0
        )

        geometry = self.create_geometry(
            position=position
        )

        expected = []

        for x, y, z in geometry.local_vertices:

            expected.append(
                (
                    x + position[0],
                    y + position[1],
                    z + position[2]
                )
            )

        self.assert_vertices_equal(

            geometry.vertices,

            expected
        )


    def test_heading_90_degrees(self):

        geometry = self.create_geometry(
            heading=90.0
        )

        expected = []

        for x, y, z in geometry.local_vertices:

            expected.append(
                (-y, x, z)
            )

        self.assert_vertices_equal(

            geometry.vertices,

            expected
        )


    def test_heading_180_degrees(self):

        geometry = self.create_geometry(
            heading=180.0
        )

        expected = []

        for x, y, z in geometry.local_vertices:

            expected.append(
                (-x, -y, z)
            )

        self.assert_vertices_equal(

            geometry.vertices,

            expected
        )


    def test_heading_270_degrees(self):

        geometry = self.create_geometry(
            heading=270.0
        )

        expected = []

        for x, y, z in geometry.local_vertices:

            expected.append(
                (y, -x, z)
            )

        self.assert_vertices_equal(

            geometry.vertices,

            expected
        )


    def test_negative_heading(self):

        negative = self.create_geometry(
            heading=-90.0
        )

        positive = self.create_geometry(
            heading=270.0
        )

        self.assert_vertices_equal(

            negative.vertices,

            positive.vertices
        )


    def test_heading_above_360_degrees(self):

        wrapped = self.create_geometry(
            heading=450.0
        )

        normal = self.create_geometry(
            heading=90.0
        )

        self.assert_vertices_equal(

            wrapped.vertices,

            normal.vertices
        )


    def test_full_rotation(self):

        geometry = self.create_geometry(
            heading=360.0
        )

        self.assert_vertices_equal(

            geometry.vertices,

            geometry.local_vertices
        )


    def test_arbitrary_heading(self):

        geometry = self.create_geometry(
            heading=45.0
        )

        factor = math.sqrt(2.0) / 2.0

        expected = []

        for x, y, z in geometry.local_vertices:

            expected.append(
                (
                    (x - y) * factor,
                    (x + y) * factor,
                    z
                )
            )

        self.assert_vertices_equal(

            geometry.vertices,

            expected
        )


    def test_rotation_and_translation(self):

        position = (
            -25.0,
            15.0,
            4.0
        )

        geometry = self.create_geometry(

            position=position,

            heading=90.0
        )

        expected = []

        for x, y, z in geometry.local_vertices:

            expected.append(
                (
                    -y + position[0],
                    x + position[1],
                    z + position[2]
                )
            )

        self.assert_vertices_equal(

            geometry.vertices,

            expected
        )


    def test_rotation_preserves_local_geometry(self):

        original = self.create_geometry()

        transformed = self.create_geometry(

            position=(10.0, 20.0, 30.0),

            heading=135.0
        )

        self.assertEqual(

            original.local_vertices,

            transformed.local_vertices
        )


    def test_default_structure_width(self):

        geometry = self.create_geometry()

        coordinates = [

            vertex[0]

            for vertex in geometry.vertices
        ]

        width = (
            max(coordinates)
            - min(coordinates)
        )

        self.assertAlmostEqual(

            width,

            self.properties.width
        )


    def test_default_structure_depth(self):

        geometry = self.create_geometry()

        coordinates = [

            vertex[1]

            for vertex in geometry.vertices
        ]

        depth = (
            max(coordinates)
            - min(coordinates)
        )

        self.assertAlmostEqual(

            depth,

            self.properties.depth
        )


    def test_default_structure_height(self):

        geometry = self.create_geometry()

        coordinates = [

            vertex[2]

            for vertex in geometry.vertices
        ]

        height = (
            max(coordinates)
            - min(coordinates)
        )

        self.assertAlmostEqual(

            height,

            self.properties.height
        )


    def test_entrance_width(self):

        geometry = self.create_geometry()

        left_inner_edge = max(

            vertex[0]

            for vertex in geometry.left_pillar.corners
        )

        right_inner_edge = min(

            vertex[0]

            for vertex in geometry.right_pillar.corners
        )

        entrance_width = (
            right_inner_edge
            - left_inner_edge
        )

        self.assertAlmostEqual(

            entrance_width,

            self.properties.entrance_width
        )


    def test_entrance_height(self):

        geometry = self.create_geometry()

        header_bottom = min(

            vertex[2]

            for vertex in geometry.header.corners
        )

        self.assertAlmostEqual(

            header_bottom,

            self.properties.entrance_height
        )


    def test_pillars_meet_header(self):

        geometry = self.create_geometry()

        header_bottom = min(

            vertex[2]

            for vertex in geometry.header.corners
        )

        for pillar in (

            geometry.left_pillar,

            geometry.right_pillar
        ):

            pillar_top = max(

                vertex[2]

                for vertex in pillar.corners
            )

            self.assertAlmostEqual(

                pillar_top,

                header_bottom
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

        geometry = self.create_geometry(
            visual_properties=properties
        )

        self.assertEqual(

            geometry.left_pillar.dimensions,

            (1.5, 2.0, 8.0)
        )

        self.assertEqual(

            geometry.right_pillar.dimensions,

            (1.5, 2.0, 8.0)
        )

        self.assertEqual(

            geometry.header.dimensions,

            (12.0, 2.0, 2.0)
        )

        self.assert_vertex_equal(

            geometry.left_pillar.position,

            (-5.25, 0.0, 0.0)
        )

        self.assert_vertex_equal(

            geometry.right_pillar.position,

            (5.25, 0.0, 0.0)
        )

        self.assert_vertex_equal(

            geometry.header.position,

            (0.0, 0.0, 8.0)
        )


    def test_all_gateway_types(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                properties = GatewayVisualProperties(
                    gateway_type=gateway_type
                )

                geometry = self.create_geometry(
                    visual_properties=properties
                )

                self.assertEqual(
                    geometry.vertex_count,
                    24
                )

                self.assertEqual(
                    geometry.triangle_count,
                    36
                )

                self.assertEqual(
                    geometry.edge_count,
                    36
                )


    def test_triangle_indices_are_valid(self):

        geometry = self.create_geometry()

        for triangle in geometry.get_triangles():

            self.assertEqual(
                len(triangle),
                3
            )

            self.assertEqual(
                len(set(triangle)),
                3
            )

            for index in triangle:

                self.assertGreaterEqual(
                    index,
                    0
                )

                self.assertLess(
                    index,
                    geometry.vertex_count
                )


    def test_edge_indices_are_valid(self):

        geometry = self.create_geometry()

        for first, second in geometry.get_edges():

            self.assertNotEqual(
                first,
                second
            )

            for index in (first, second):

                self.assertGreaterEqual(
                    index,
                    0
                )

                self.assertLess(
                    index,
                    geometry.vertex_count
                )


    def test_triangle_indices_match_components(self):

        geometry = self.create_geometry()

        expected = []

        offset = 0

        for component in geometry.components:

            for triangle in component.get_triangles():

                expected.append(
                    tuple(
                        offset + index
                        for index in triangle
                    )
                )

            offset += component.vertex_count

        self.assertEqual(

            geometry.get_triangles(),

            tuple(expected)
        )


    def test_edge_indices_match_components(self):

        geometry = self.create_geometry()

        expected = []

        offset = 0

        for component in geometry.components:

            for first, second in component.EDGES:

                expected.append(
                    (
                        offset + first,
                        offset + second
                    )
                )

            offset += component.vertex_count

        self.assertEqual(

            geometry.get_edges(),

            tuple(expected)
        )


    def test_triangles_do_not_connect_components(self):

        geometry = self.create_geometry()

        for triangle in geometry.get_triangles():

            component_indices = {

                index // 8

                for index in triangle
            }

            self.assertEqual(
                len(component_indices),
                1
            )


    def test_edges_do_not_connect_components(self):

        geometry = self.create_geometry()

        for first, second in geometry.get_edges():

            self.assertEqual(

                first // 8,

                second // 8
            )


    def test_edges_are_unique(self):

        geometry = self.create_geometry()

        edges = {

            tuple(sorted(edge))

            for edge in geometry.get_edges()
        }

        self.assertEqual(

            len(edges),

            geometry.edge_count
        )


    def test_rotation_preserves_edge_lengths(self):

        geometry = self.create_geometry(

            position=(100.0, -50.0, 10.0),

            heading=37.5
        )

        for first, second in geometry.get_edges():

            local_length = math.dist(

                geometry.local_vertices[first],

                geometry.local_vertices[second]
            )

            transformed_length = math.dist(

                geometry.vertices[first],

                geometry.vertices[second]
            )

            self.assertAlmostEqual(

                transformed_length,

                local_length,

                places=9
            )


    def test_triangle_winding_is_outward(self):

        for heading in (

            0.0,

            45.0,

            90.0,

            180.0,

            270.0
        ):

            with self.subTest(heading=heading):

                geometry = self.create_geometry(

                    position=(10.0, -20.0, 3.0),

                    heading=heading
                )

                vertices = geometry.vertices

                for first, second, third in geometry.get_triangles():

                    a = vertices[first]

                    b = vertices[second]

                    c = vertices[third]

                    ab = tuple(

                        b[index] - a[index]

                        for index in range(3)
                    )

                    ac = tuple(

                        c[index] - a[index]

                        for index in range(3)
                    )

                    normal = (

                        ab[1] * ac[2] - ab[2] * ac[1],

                        ab[2] * ac[0] - ab[0] * ac[2],

                        ab[0] * ac[1] - ab[1] * ac[0]
                    )

                    component_index = first // 8

                    start = component_index * 8

                    component_vertices = vertices[
                        start:start + 8
                    ]

                    centre = tuple(

                        sum(
                            vertex[index]
                            for vertex in component_vertices
                        ) / 8

                        for index in range(3)
                    )

                    outward = tuple(

                        a[index] - centre[index]

                        for index in range(3)
                    )

                    dot_product = sum(

                        normal[index] * outward[index]

                        for index in range(3)
                    )

                    self.assertGreater(
                        dot_product,
                        0.0
                    )


    def test_cached_vertices(self):

        geometry = self.create_geometry()

        self.assertIs(

            geometry.vertices,

            geometry.vertices
        )

        self.assertIs(

            geometry.local_vertices,

            geometry.local_vertices
        )


    def test_cached_indices(self):

        geometry = self.create_geometry()

        self.assertIs(

            geometry.get_triangles(),

            geometry.get_triangles()
        )

        self.assertIs(

            geometry.get_edges(),

            geometry.get_edges()
        )


    def test_position_is_normalised_to_tuple(self):

        position = [
            10.0,
            20.0,
            30.0
        ]

        geometry = self.create_geometry(
            position=position
        )

        position[0] = 999.0

        self.assertEqual(

            geometry.position,

            (10.0, 20.0, 30.0)
        )


    def test_geometry_is_immutable(self):

        geometry = self.create_geometry()

        with self.assertRaises(FrozenInstanceError):

            geometry.heading = 90.0


    def test_invalid_visual_properties(self):

        with self.assertRaises(TypeError):

            self.create_geometry(
                visual_properties="invalid"
            )


    def test_invalid_position_length(self):

        for position in (

            (0.0, 0.0),

            (0.0, 0.0, 0.0, 0.0),

            ()
        ):

            with self.subTest(position=position):

                with self.assertRaises(ValueError):

                    self.create_geometry(
                        position=position
                    )


    def test_non_finite_position(self):

        for value in (

            math.inf,

            -math.inf,

            math.nan
        ):

            for index in range(3):

                position = [
                    0.0,
                    0.0,
                    0.0
                ]

                position[index] = value

                with self.subTest(position=position):

                    with self.assertRaises(ValueError):

                        self.create_geometry(
                            position=position
                        )


    def test_non_finite_heading(self):

        for heading in (

            math.inf,

            -math.inf,

            math.nan
        ):

            with self.subTest(heading=heading):

                with self.assertRaises(ValueError):

                    self.create_geometry(
                        heading=heading
                    )


    def test_non_finite_dimensions(self):

        for value in (

            math.inf,

            math.nan
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    properties = replace(

                        self.properties,

                        depth=value
                    )

                    self.create_geometry(
                        visual_properties=properties
                    )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )