import math
import unittest

from dataclasses import FrozenInstanceError

from rendering.file_monolith_geometry import (
    FileMonolithGeometry
)


class FileMonolithGeometryTests(unittest.TestCase):

    def create_geometry(self):

        geometry = FileMonolithGeometry(
            position=(0.0, 0.0, 0.0),
            dimensions=(2.0, 4.0, 6.0)
        )

        return geometry


    def test_position(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.position,
            (0.0, 0.0, 0.0)
        )


    def test_dimensions(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.dimensions,
            (2.0, 4.0, 6.0)
        )


    def test_width(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.width,
            2.0
        )


    def test_depth(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.depth,
            4.0
        )


    def test_height(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.height,
            6.0
        )


    def test_vertex_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.vertex_count,
            8
        )


    def test_face_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.face_count,
            6
        )


    def test_triangle_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.triangle_count,
            12
        )

        self.assertEqual(
            len(geometry.get_triangles()),
            12
        )


    def test_edge_count(self):

        geometry = self.create_geometry()

        self.assertEqual(
            geometry.edge_count,
            12
        )

        self.assertEqual(
            len(geometry.get_edges()),
            12
        )


    def test_corner_coordinates(self):

        geometry = self.create_geometry()

        expected = (

            (-1.0, -2.0, 0.0),

            (1.0, -2.0, 0.0),

            (1.0, 2.0, 0.0),

            (-1.0, 2.0, 0.0),

            (-1.0, -2.0, 6.0),

            (1.0, -2.0, 6.0),

            (1.0, 2.0, 6.0),

            (-1.0, 2.0, 6.0)
        )

        self.assertEqual(
            geometry.corners,
            expected
        )


    def test_translated_corner_coordinates(self):

        geometry = FileMonolithGeometry(
            position=(10.0, 20.0, 30.0),
            dimensions=(2.0, 4.0, 6.0)
        )

        expected = (

            (9.0, 18.0, 30.0),

            (11.0, 18.0, 30.0),

            (11.0, 22.0, 30.0),

            (9.0, 22.0, 30.0),

            (9.0, 18.0, 36.0),

            (11.0, 18.0, 36.0),

            (11.0, 22.0, 36.0),

            (9.0, 22.0, 36.0)
        )

        self.assertEqual(
            geometry.corners,
            expected
        )


    def test_negative_position(self):

        geometry = FileMonolithGeometry(
            position=(-10.0, -20.0, -30.0),
            dimensions=(2.0, 4.0, 6.0)
        )

        self.assertEqual(
            geometry.corners[0],
            (-11.0, -22.0, -30.0)
        )

        self.assertEqual(
            geometry.corners[6],
            (-9.0, -18.0, -24.0)
        )


    def test_fractional_dimensions(self):

        geometry = FileMonolithGeometry(
            position=(0.0, 0.0, 0.0),
            dimensions=(0.5, 0.25, 1.5)
        )

        self.assertEqual(
            geometry.corners[0],
            (-0.25, -0.125, 0.0)
        )

        self.assertEqual(
            geometry.corners[6],
            (0.25, 0.125, 1.5)
        )


    def test_corners_are_unique(self):

        geometry = self.create_geometry()

        self.assertEqual(
            len(set(geometry.corners)),
            8
        )


    def test_corners_are_cached(self):

        geometry = self.create_geometry()

        self.assertIs(
            geometry.corners,
            geometry.corners
        )


    def test_face_names(self):

        geometry = self.create_geometry()

        names = tuple(

            name

            for name, _, _ in geometry.get_faces()
        )

        self.assertEqual(
            names,
            (
                "front",
                "right",
                "back",
                "left",
                "top",
                "bottom"
            )
        )


    def test_face_normals(self):

        geometry = self.create_geometry()

        expected = {

            "front": (0.0, -1.0, 0.0),

            "right": (1.0, 0.0, 0.0),

            "back": (0.0, 1.0, 0.0),

            "left": (-1.0, 0.0, 0.0),

            "top": (0.0, 0.0, 1.0),

            "bottom": (0.0, 0.0, -1.0)
        }

        for name, _, normal in geometry.get_faces():

            with self.subTest(face=name):

                self.assertEqual(
                    normal,
                    expected[name]
                )


    def test_each_face_contains_four_unique_vertices(self):

        geometry = self.create_geometry()

        for name, vertices, _ in geometry.get_faces():

            with self.subTest(face=name):

                self.assertEqual(
                    len(vertices),
                    4
                )

                self.assertEqual(
                    len(set(vertices)),
                    4
                )


    def test_face_vertices_match_corner_indices(self):

        geometry = self.create_geometry()

        faces = geometry.get_faces()

        for index, definition in enumerate(
            geometry.FACES
        ):

            name, indices, normal = definition

            expected_vertices = tuple(

                geometry.corners[corner_index]

                for corner_index in indices
            )

            self.assertEqual(
                faces[index],
                (name, expected_vertices, normal)
            )


    def test_face_vertices_are_coplanar(self):

        geometry = self.create_geometry()

        for name, vertices, normal in geometry.get_faces():

            with self.subTest(face=name):

                projections = tuple(

                    self.dot_product(vertex, normal)

                    for vertex in vertices
                )

                for projection in projections:

                    self.assertAlmostEqual(
                        projection,
                        projections[0]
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


    def test_triangles_match_face_definitions(self):

        geometry = self.create_geometry()

        triangles = geometry.get_triangles()

        for index, definition in enumerate(
            geometry.FACES
        ):

            _, indices, _ = definition

            first, second, third, fourth = indices

            self.assertEqual(
                triangles[index * 2],
                (first, second, third)
            )

            self.assertEqual(
                triangles[index * 2 + 1],
                (first, third, fourth)
            )


    def test_triangle_winding_faces_outward(self):

        geometry = self.create_geometry()

        triangles = geometry.get_triangles()

        for index, definition in enumerate(
            geometry.FACES
        ):

            name, _, expected_normal = definition

            face_triangles = (

                triangles[index * 2],

                triangles[index * 2 + 1]
            )

            for triangle in face_triangles:

                with self.subTest(
                    face=name,
                    triangle=triangle
                ):

                    first, second, third = (

                        geometry.corners[vertex_index]

                        for vertex_index in triangle
                    )

                    first_vector = self.subtract(
                        second,
                        first
                    )

                    second_vector = self.subtract(
                        third,
                        first
                    )

                    normal = self.cross_product(
                        first_vector,
                        second_vector
                    )

                    direction = self.dot_product(
                        normal,
                        expected_normal
                    )

                    self.assertGreater(
                        direction,
                        0.0
                    )


    def test_face_normals_point_away_from_centre(self):

        geometry = self.create_geometry()

        centre = (
            0.0,
            0.0,
            3.0
        )

        for name, vertices, normal in geometry.get_faces():

            with self.subTest(face=name):

                face_centre = tuple(

                    sum(vertex[axis] for vertex in vertices) / 4

                    for axis in range(3)
                )

                outward = self.subtract(
                    face_centre,
                    centre
                )

                direction = self.dot_product(
                    outward,
                    normal
                )

                self.assertGreater(
                    direction,
                    0.0
                )


    def test_total_triangle_surface_area(self):

        geometry = self.create_geometry()

        total_area = 0.0

        for triangle in geometry.get_triangles():

            first, second, third = (

                geometry.corners[index]

                for index in triangle
            )

            first_vector = self.subtract(
                second,
                first
            )

            second_vector = self.subtract(
                third,
                first
            )

            normal = self.cross_product(
                first_vector,
                second_vector
            )

            magnitude = math.sqrt(
                self.dot_product(normal, normal)
            )

            total_area += (
                magnitude / 2
            )

        expected_area = 2 * (

            geometry.width * geometry.depth

            + geometry.width * geometry.height

            + geometry.depth * geometry.height
        )

        self.assertAlmostEqual(
            total_area,
            expected_area
        )


    def test_triangle_mesh_is_closed(self):

        geometry = self.create_geometry()

        edge_counts = {}

        for first, second, third in geometry.get_triangles():

            edges = (

                (first, second),

                (second, third),

                (third, first)
            )

            for edge in edges:

                key = tuple(
                    sorted(edge)
                )

                edge_counts[key] = (

                    edge_counts.get(key, 0)

                    + 1
                )

        for count in edge_counts.values():

            self.assertEqual(
                count,
                2
            )


    def test_edge_indices_are_valid(self):

        geometry = self.create_geometry()

        for first, second in geometry.EDGES:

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


    def test_edges_are_unique(self):

        geometry = self.create_geometry()

        edges = {

            tuple(sorted(edge))

            for edge in geometry.EDGES
        }

        self.assertEqual(
            len(edges),
            12
        )


    def test_each_corner_connects_to_three_edges(self):

        geometry = self.create_geometry()

        connections = {

            index: 0

            for index in range(
                geometry.vertex_count
            )
        }

        for first, second in geometry.EDGES:

            connections[first] += 1

            connections[second] += 1

        for count in connections.values():

            self.assertEqual(
                count,
                3
            )


    def test_edges_are_axis_aligned(self):

        geometry = self.create_geometry()

        for first, second in geometry.get_edges():

            differences = self.subtract(
                second,
                first
            )

            nonzero = sum(

                difference != 0

                for difference in differences
            )

            self.assertEqual(
                nonzero,
                1
            )


    def test_edge_lengths(self):

        geometry = self.create_geometry()

        lengths = sorted(

            math.dist(first, second)

            for first, second in geometry.get_edges()
        )

        expected = (

            [geometry.width] * 4

            + [geometry.depth] * 4

            + [geometry.height] * 4
        )

        self.assertEqual(
            lengths,
            sorted(expected)
        )


    def test_edge_coordinates_match_corner_indices(self):

        geometry = self.create_geometry()

        expected = tuple(

            (
                geometry.corners[first],
                geometry.corners[second]
            )

            for first, second in geometry.EDGES
        )

        self.assertEqual(
            geometry.get_edges(),
            expected
        )


    def test_zero_dimensions_are_rejected(self):

        for axis in range(3):

            dimensions = [2.0, 4.0, 6.0]

            dimensions[axis] = 0.0

            with self.subTest(axis=axis):

                with self.assertRaises(ValueError):

                    FileMonolithGeometry(
                        position=(0.0, 0.0, 0.0),
                        dimensions=dimensions
                    )


    def test_negative_dimensions_are_rejected(self):

        for axis in range(3):

            dimensions = [2.0, 4.0, 6.0]

            dimensions[axis] = -1.0

            with self.subTest(axis=axis):

                with self.assertRaises(ValueError):

                    FileMonolithGeometry(
                        position=(0.0, 0.0, 0.0),
                        dimensions=dimensions
                    )


    def test_nonfinite_dimensions_are_rejected(self):

        for value in (
            math.inf,
            -math.inf,
            math.nan
        ):

            for axis in range(3):

                dimensions = [2.0, 4.0, 6.0]

                dimensions[axis] = value

                with self.subTest(
                    axis=axis,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        FileMonolithGeometry(
                            position=(0.0, 0.0, 0.0),
                            dimensions=dimensions
                        )


    def test_nonfinite_positions_are_rejected(self):

        for value in (
            math.inf,
            -math.inf,
            math.nan
        ):

            for axis in range(3):

                position = [0.0, 0.0, 0.0]

                position[axis] = value

                with self.subTest(
                    axis=axis,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        FileMonolithGeometry(
                            position=position,
                            dimensions=(2.0, 4.0, 6.0)
                        )


    def test_invalid_position_length(self):

        for position in (
            (),
            (0.0,),
            (0.0, 0.0),
            (0.0, 0.0, 0.0, 0.0)
        ):

            with self.subTest(position=position):

                with self.assertRaises(ValueError):

                    FileMonolithGeometry(
                        position=position,
                        dimensions=(2.0, 4.0, 6.0)
                    )


    def test_invalid_dimensions_length(self):

        for dimensions in (
            (),
            (2.0,),
            (2.0, 4.0),
            (2.0, 4.0, 6.0, 8.0)
        ):

            with self.subTest(dimensions=dimensions):

                with self.assertRaises(ValueError):

                    FileMonolithGeometry(
                        position=(0.0, 0.0, 0.0),
                        dimensions=dimensions
                    )


    def test_corner_coordinate_overflow_is_rejected(self):

        with self.assertRaises(ValueError):

            FileMonolithGeometry(
                position=(0.0, 0.0, 1e308),
                dimensions=(2.0, 4.0, 1e308)
            )


    def test_collapsed_geometry_is_rejected(self):

        with self.assertRaises(ValueError):

            FileMonolithGeometry(
                position=(1e20, 0.0, 0.0),
                dimensions=(2.0, 4.0, 6.0)
            )


    def test_list_inputs_are_converted_to_tuples(self):

        geometry = FileMonolithGeometry(
            position=[0.0, 0.0, 0.0],
            dimensions=[2.0, 4.0, 6.0]
        )

        self.assertIsInstance(
            geometry.position,
            tuple
        )

        self.assertIsInstance(
            geometry.dimensions,
            tuple
        )


    def test_input_mutation_does_not_change_geometry(self):

        position = [0.0, 0.0, 0.0]

        dimensions = [2.0, 4.0, 6.0]

        geometry = FileMonolithGeometry(
            position=position,
            dimensions=dimensions
        )

        position[0] = 100.0

        dimensions[0] = 100.0

        self.assertEqual(
            geometry.position,
            (0.0, 0.0, 0.0)
        )

        self.assertEqual(
            geometry.dimensions,
            (2.0, 4.0, 6.0)
        )

        self.assertEqual(
            geometry.corners[0],
            (-1.0, -2.0, 0.0)
        )


    def test_geometry_is_immutable(self):

        geometry = self.create_geometry()

        with self.assertRaises(FrozenInstanceError):

            geometry.position = (
                10.0,
                20.0,
                30.0
            )


    @staticmethod
    def subtract(
        first,
        second
    ):

        return (

            first[0] - second[0],

            first[1] - second[1],

            first[2] - second[2]
        )


    @staticmethod
    def cross_product(
        first,
        second
    ):

        return (

            first[1] * second[2] - first[2] * second[1],

            first[2] * second[0] - first[0] * second[2],

            first[0] * second[1] - first[1] * second[0]
        )


    @staticmethod
    def dot_product(
        first,
        second
    ):

        return (

            first[0] * second[0]

            + first[1] * second[1]

            + first[2] * second[2]
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )