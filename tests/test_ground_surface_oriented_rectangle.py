import unittest

from panda3d.core import NodePath
from panda3d.core import GeomVertexReader

from layout.environment_bounds import EnvironmentBounds

from layout.oriented_rectangle import OrientedRectangle

from rendering.ground_surface import GroundSurface


class GroundSurfaceOrientedRectangleTests(
    unittest.TestCase
):

    def setUp(self):

        self.parent = NodePath(
            "test_root"
        )

        self.surface = GroundSurface(

            name="test_surface",

            z=-0.008
        )

        self.colour = (
            0.5,
            0.25,
            0.75,
            1.0
        )


    def tearDown(self):

        self.parent.removeNode()


    def create_rectangle(
        self,
        **overrides
    ):

        arguments = {

            "position": (0.0, 0.0, 0.0),

            "width": 6.0,

            "depth": 2.0,

            "heading": 35.0
        }

        arguments.update(
            overrides
        )

        return OrientedRectangle(
            **arguments
        )


    def add_rectangle(
        self,
        **overrides
    ):

        rectangle = self.create_rectangle(
            **overrides
        )

        self.surface.add_oriented_rectangle(

            rectangle=rectangle,

            colour=self.colour
        )

        return rectangle


    def read_vertices(self):

        reader = GeomVertexReader(

            self.surface.vertex_data,

            "vertex"
        )

        vertices = []

        while not reader.isAtEnd():

            vertex = reader.getData3f()

            vertices.append(

                (
                    vertex[0],
                    vertex[1],
                    vertex[2]
                )
            )

        return tuple(
            vertices
        )


    def test_vertex_count(self):

        self.add_rectangle()

        self.assertEqual(

            self.surface.vertex_count,

            4
        )


    def test_triangle_count(self):

        self.add_rectangle()

        self.assertEqual(

            self.surface.triangle_count,

            2
        )


    def test_vertices_match_oriented_corners(self):

        rectangle = self.add_rectangle()

        vertices = self.read_vertices()

        for vertex, corner in zip(

            vertices,

            rectangle.corners
        ):

            self.assertAlmostEqual(

                vertex[0],

                corner[0],

                places=5
            )

            self.assertAlmostEqual(

                vertex[1],

                corner[1],

                places=5
            )


    def test_surface_controls_elevation(self):

        self.add_rectangle(
            position=(10.0, 20.0, 100.0)
        )

        for vertex in self.read_vertices():

            self.assertAlmostEqual(

                vertex[2],

                self.surface.z
            )


    def test_translated_rectangle(self):

        self.add_rectangle(

            position=(10.0, 20.0, 0.0),

            heading=0.0
        )

        vertices = self.read_vertices()

        coordinates = tuple(

            (x, y)

            for x, y, z in vertices
        )

        self.assertEqual(

            coordinates,

            (
                (7.0, 19.0),
                (13.0, 19.0),
                (13.0, 21.0),
                (7.0, 21.0)
            )
        )


    def test_vertex_colours(self):

        self.add_rectangle()

        reader = GeomVertexReader(

            self.surface.vertex_data,

            "color"
        )

        count = 0

        while not reader.isAtEnd():

            colour = reader.getData4f()

            for index in range(4):

                # V3c4 may store quantised colour values.

                self.assertAlmostEqual(

                    colour[index],

                    self.colour[index],

                    delta=1.0 / 255.0
                )

            count += 1

        self.assertEqual(
            count,
            4
        )


    def test_triangle_indices(self):

        self.add_rectangle()

        triangles = self.surface.triangles

        indices = tuple(

            triangles.getVertex(index)

            for index in range(
                triangles.getNumVertices()
            )
        )

        self.assertEqual(

            indices,

            (0, 1, 2, 0, 2, 3)
        )


    def test_triangles_face_upwards(self):

        self.add_rectangle()

        vertices = self.read_vertices()

        for indices in (
            (0, 1, 2),
            (0, 2, 3)
        ):

            first = vertices[indices[0]]

            second = vertices[indices[1]]

            third = vertices[indices[2]]

            first_x = second[0] - first[0]

            first_y = second[1] - first[1]

            second_x = third[0] - first[0]

            second_y = third[1] - first[1]

            normal_z = (

                first_x * second_y

                - first_y * second_x
            )

            self.assertGreater(

                normal_z,

                0.0
            )


    def test_multiple_oriented_rectangles(self):

        self.add_rectangle()

        self.add_rectangle(
            position=(20.0, 20.0, 0.0)
        )

        self.assertEqual(

            self.surface.vertex_count,

            8
        )

        self.assertEqual(

            self.surface.triangle_count,

            4
        )

        triangles = self.surface.triangles

        indices = tuple(

            triangles.getVertex(index)

            for index in range(
                triangles.getNumVertices()
            )
        )

        self.assertEqual(

            indices,

            (
                0, 1, 2,
                0, 2, 3,
                4, 5, 6,
                4, 6, 7
            )
        )


    def test_mixed_surface_geometry(self):

        bounds = EnvironmentBounds(

            minimum_x=-10.0,

            maximum_x=-5.0,

            minimum_y=-10.0,

            maximum_y=-5.0
        )

        self.surface.add_rectangle(

            bounds=bounds,

            colour=self.colour
        )

        self.add_rectangle()

        self.surface.add_circle(

            centre_x=20.0,

            centre_y=20.0,

            radius=3.0,

            segments=16,

            colour=self.colour
        )

        self.assertEqual(

            self.surface.vertex_count,

            25
        )

        self.assertEqual(

            self.surface.triangle_count,

            20
        )


    def test_geometry_node_creation(self):

        self.add_rectangle()

        node = self.surface.create_node(
            self.parent
        )

        self.assertFalse(
            node.isEmpty()
        )

        self.assertEqual(

            node.getParent(),

            self.parent
        )

        self.assertEqual(

            node.node().getNumGeoms(),

            1
        )

        geometry = node.node().getGeom(
            0
        )

        self.assertEqual(

            geometry.getVertexData().getNumRows(),

            4
        )

        primitive = geometry.getPrimitive(
            0
        )

        self.assertEqual(

            primitive.getNumPrimitives(),

            2
        )


    def test_invalid_rectangle_rejected(self):

        with self.assertRaises(TypeError):

            self.surface.add_oriented_rectangle(

                rectangle=object(),

                colour=self.colour
            )

        self.assertEqual(

            self.surface.vertex_count,

            0
        )

        self.assertEqual(

            self.surface.triangle_count,

            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )