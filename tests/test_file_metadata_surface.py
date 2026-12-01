#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

import unittest

from dataclasses import replace

from datetime import datetime

from unittest.mock import patch

from panda3d.core import GeomVertexReader
from panda3d.core import NodePath
from panda3d.core import Texture
from panda3d.core import Vec3

from layout.file_placement import FilePlacement

from models.file_metadata import FileMetadata

from spatial.file_visual_properties import FileVisualProperties

from rendering.file_metadata_surface import FileMetadataSurface

from rendering.file_monolith_geometry import FileMonolithGeometry

from rendering.batched_file_monoliths import BatchedFileMonoliths


class TestFileMetadataSurface(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.metadata = FileMetadata(
            name="Example.pdf",
            size_bytes=2048,
            created_at=datetime(2026, 1, 1, 10, 30),
            modified_at=datetime(2026, 2, 1, 12, 45)
        )

        self.visual_properties = FileVisualProperties(
            width=2.0,
            depth=3.0,
            height=4.0,
            colour=(0.0, 0.8, 1.0, 1.0)
        )

        self.placement = FilePlacement(
            metadata=self.metadata,
            visual_properties=self.visual_properties,
            position=(10.0, 20.0, 2.0)
        )

        self.surfaces = []

        self.vertical_texture_patcher = patch(
            "rendering.file_metadata_surface."
            "FileMetadataTexture.create_vertical_texture",
            autospec=True
        )

        self.top_texture_patcher = patch(
            "rendering.file_metadata_surface."
            "FileMetadataTexture.create_top_texture",
            autospec=True
        )

        self.vertical_texture_mock = (
            self.vertical_texture_patcher.start()
        )

        self.top_texture_mock = (
            self.top_texture_patcher.start()
        )

        self.vertical_texture_mock.side_effect = (
            self.create_vertical_texture
        )

        self.top_texture_mock.side_effect = (
            self.create_top_texture
        )

        self.addCleanup(
            self.vertical_texture_patcher.stop
        )

        self.addCleanup(
            self.top_texture_patcher.stop
        )


    def tearDown(self):

        for surface in reversed(self.surfaces):

            surface.destroy()

        self.root.removeNode()


    def create_vertical_texture(
        self,
        generator
    ):

        texture = Texture(
            "test_vertical"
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


    def create_top_texture(
        self,
        generator
    ):

        texture = Texture(
            "test_top"
        )

        texture.setup2dTexture(
            2,
            2,
            Texture.T_unsigned_byte,
            Texture.F_rgb8
        )

        texture.setRamImageAs(
            bytes([128] * 12),
            "RGB"
        )

        return texture


    def create_surface(
        self,
        placement=None,
        parent=None,
        **kwargs
    ):

        if placement is None:

            placement = self.placement

        if parent is None:

            parent = self.root

        surface = FileMetadataSurface(
            parent=parent,
            placement=placement,
            **kwargs
        )

        self.surfaces.append(
            surface
        )

        return surface


    def get_geometry(
        self,
        node
    ):

        geometry_node = node.node()

        self.assertEqual(
            geometry_node.getNumGeoms(),
            1
        )

        return geometry_node.getGeom(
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

        return vertices


    def read_normals(
        self,
        node
    ):

        geometry = self.get_geometry(
            node
        )

        reader = GeomVertexReader(
            geometry.getVertexData(),
            "normal"
        )

        normals = []

        while not reader.isAtEnd():

            normal = reader.getData3f()

            normals.append(
                tuple(normal)
            )

        return normals


    def read_texture_coordinates(
        self,
        node
    ):

        geometry = self.get_geometry(
            node
        )

        reader = GeomVertexReader(
            geometry.getVertexData(),
            "texcoord"
        )

        coordinates = []

        while not reader.isAtEnd():

            coordinate = reader.getData2f()

            coordinates.append(
                tuple(coordinate)
            )

        return coordinates


    def assert_position_equal(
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
                places=5
            )


    def test_default_configuration(self):

        surface = self.create_surface()

        self.assertEqual(
            surface.surface_brightness,
            0.08
        )

        self.assertEqual(
            surface.text_brightness,
            0.7
        )

        self.assertEqual(
            surface.surface_offset,
            0.005
        )


    def test_custom_configuration(self):

        surface = self.create_surface(
            surface_brightness=0.15,
            text_brightness=0.9,
            surface_offset=0.01
        )

        self.assertEqual(
            surface.surface_brightness,
            0.15
        )

        self.assertEqual(
            surface.text_brightness,
            0.9
        )

        self.assertEqual(
            surface.surface_offset,
            0.01
        )


    def test_placement_properties(self):

        surface = self.create_surface()

        self.assertIs(
            surface.placement,
            self.placement
        )

        self.assertIs(
            surface.metadata,
            self.metadata
        )

        self.assertEqual(
            surface.position,
            self.placement.position
        )

        self.assertEqual(
            surface.dimensions,
            self.visual_properties.dimensions
        )

        self.assertEqual(
            surface.colour,
            self.visual_properties.colour
        )


    def test_invalid_placement(self):

        with self.assertRaises(TypeError):

            self.create_surface(
                placement="invalid"
            )


    def test_invalid_metadata(self):

        placement = replace(
            self.placement,
            metadata=None
        )

        with self.assertRaises(TypeError):

            self.create_surface(
                placement=placement
            )


    def test_invalid_visual_properties(self):

        placement = replace(
            self.placement,
            visual_properties=None
        )

        with self.assertRaises(TypeError):

            self.create_surface(
                placement=placement
            )


    def test_invalid_surface_brightness(self):

        for value in (
            -0.1,
            1.1,
            float("nan"),
            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_surface(
                        surface_brightness=value
                    )


    def test_invalid_text_brightness(self):

        for value in (
            -0.1,
            1.1,
            float("nan"),
            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_surface(
                        text_brightness=value
                    )


    def test_invalid_surface_offset(self):

        for value in (
            0.0,
            -0.005,
            float("nan"),
            float("inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_surface(
                        surface_offset=value
                    )


    def test_invalid_dimensions(self):

        for width in (
            0.0,
            -1.0,
            float("nan"),
            float("inf")
        ):

            with self.subTest(width=width):

                properties = replace(
                    self.visual_properties,
                    width=width
                )

                placement = replace(
                    self.placement,
                    visual_properties=properties
                )

                with self.assertRaises(ValueError):

                    self.create_surface(
                        placement=placement
                    )


    def test_invalid_position(self):

        for position in (
            (1.0, 2.0),
            (1.0, 2.0, float("nan")),
            (1.0, 2.0, float("inf"))
        ):

            with self.subTest(position=position):

                placement = replace(
                    self.placement,
                    position=position
                )

                with self.assertRaises(ValueError):

                    self.create_surface(
                        placement=placement
                    )


    def test_invalid_colour(self):

        for colour in (
            (1.0, 0.0, 0.0),
            (-0.1, 0.0, 0.0, 1.0),
            (1.1, 0.0, 0.0, 1.0),
            (float("nan"), 0.0, 0.0, 1.0),
            (float("inf"), 0.0, 0.0, 1.0)
        ):

            with self.subTest(colour=colour):

                properties = replace(
                    self.visual_properties,
                    colour=colour
                )

                placement = replace(
                    self.placement,
                    visual_properties=properties
                )

                with self.assertRaises(ValueError):

                    self.create_surface(
                        placement=placement
                    )


    def test_materialised_after_construction(self):

        surface = self.create_surface()

        self.assertTrue(
            surface.is_materialised
        )

        self.assertTrue(
            surface.is_visible
        )


    def test_resource_counts(self):

        surface = self.create_surface()

        self.assertEqual(
            surface.geometry_node_count,
            2
        )

        self.assertEqual(
            surface.vertex_count,
            20
        )

        self.assertEqual(
            surface.triangle_count,
            10
        )

        self.assertEqual(
            surface.texture_count,
            2
        )


    def test_root_position(self):

        surface = self.create_surface()

        self.assert_position_equal(
            tuple(surface.node.getPos()),
            self.placement.position
        )


    def test_parent_translation(self):

        block_node = self.root.attachNewNode(
            "city_block"
        )

        block_node.setPos(
            100.0,
            200.0,
            10.0
        )

        surface = self.create_surface(
            parent=block_node
        )

        self.assert_position_equal(
            tuple(surface.node.getPos(self.root)),
            (110.0, 220.0, 12.0)
        )


    def test_geometry_node_parentage(self):

        surface = self.create_surface()

        self.assertEqual(
            surface.vertical_node.getParent(),
            surface.node
        )

        self.assertEqual(
            surface.top_node.getParent(),
            surface.node
        )


    def test_vertical_geometry_counts(self):

        surface = self.create_surface()

        geometry = self.get_geometry(
            surface.vertical_node
        )

        self.assertEqual(
            geometry.getVertexData().getNumRows(),
            16
        )

        self.assertEqual(
            geometry.getPrimitive(0).getNumPrimitives(),
            8
        )


    def test_top_geometry_counts(self):

        surface = self.create_surface()

        geometry = self.get_geometry(
            surface.top_node
        )

        self.assertEqual(
            geometry.getVertexData().getNumRows(),
            4
        )

        self.assertEqual(
            geometry.getPrimitive(0).getNumPrimitives(),
            2
        )


    def test_vertical_surface_positions(self):

        surface = self.create_surface()

        vertices = self.read_vertices(
            surface.vertical_node
        )

        expected_vertices = [

            (-1.0, -1.505, 0.0),
            (1.0, -1.505, 0.0),
            (1.0, -1.505, 4.0),
            (-1.0, -1.505, 4.0),

            (1.005, -1.5, 0.0),
            (1.005, 1.5, 0.0),
            (1.005, 1.5, 4.0),
            (1.005, -1.5, 4.0),

            (1.0, 1.505, 0.0),
            (-1.0, 1.505, 0.0),
            (-1.0, 1.505, 4.0),
            (1.0, 1.505, 4.0),

            (-1.005, 1.5, 0.0),
            (-1.005, -1.5, 0.0),
            (-1.005, -1.5, 4.0),
            (-1.005, 1.5, 4.0)
        ]

        self.assertEqual(
            len(vertices),
            len(expected_vertices)
        )

        for actual, expected in zip(
            vertices,
            expected_vertices
        ):

            self.assert_position_equal(
                actual,
                expected
            )


    def test_top_surface_positions(self):

        surface = self.create_surface()

        vertices = self.read_vertices(
            surface.top_node
        )

        expected_vertices = [

            (-1.0, -1.5, 4.005),

            (1.0, -1.5, 4.005),

            (1.0, 1.5, 4.005),

            (-1.0, 1.5, 4.005)
        ]

        self.assertEqual(
            len(vertices),
            len(expected_vertices)
        )

        for actual, expected in zip(
            vertices,
            expected_vertices
        ):

            self.assert_position_equal(
                actual,
                expected
            )


    def test_custom_surface_offset(self):

        surface = self.create_surface(
            surface_offset=0.02
        )

        vertices = self.read_vertices(
            surface.top_node
        )

        for vertex in vertices:

            self.assertAlmostEqual(
                vertex[2],
                4.02,
                places=5
            )


    def test_vertical_normals(self):

        surface = self.create_surface()

        normals = self.read_normals(
            surface.vertical_node
        )

        expected_normals = (

            [(0.0, -1.0, 0.0)] * 4

            + [(1.0, 0.0, 0.0)] * 4

            + [(0.0, 1.0, 0.0)] * 4

            + [(-1.0, 0.0, 0.0)] * 4
        )

        self.assertEqual(
            normals,
            expected_normals
        )


    def test_top_normals(self):

        surface = self.create_surface()

        normals = self.read_normals(
            surface.top_node
        )

        self.assertEqual(
            normals,
            [(0.0, 0.0, 1.0)] * 4
        )


    def test_no_bottom_face(self):

        surface = self.create_surface()

        normals = (

            self.read_normals(surface.vertical_node)

            + self.read_normals(surface.top_node)
        )

        self.assertNotIn(
            (0.0, 0.0, -1.0),
            normals
        )


    def test_vertical_texture_coordinates(self):

        surface = self.create_surface()

        coordinates = self.read_texture_coordinates(
            surface.vertical_node
        )

        expected_coordinates = [

            (0.0, 0.0),

            (1.0, 0.0),

            (1.0, 1.0),

            (0.0, 1.0)
        ] * 4

        self.assertEqual(
            coordinates,
            expected_coordinates
        )


    def test_top_texture_coordinates(self):

        surface = self.create_surface()

        coordinates = self.read_texture_coordinates(
            surface.top_node
        )

        self.assertEqual(
            coordinates,
            [
                (0.0, 0.0),
                (1.0, 0.0),
                (1.0, 1.0),
                (0.0, 1.0)
            ]
        )


    def test_triangle_winding(self):

        surface = self.create_surface()

        for node in (
            surface.vertical_node,
            surface.top_node
        ):

            vertices = self.read_vertices(
                node
            )

            normals = self.read_normals(
                node
            )

            geometry = self.get_geometry(
                node
            )

            primitive = geometry.getPrimitive(
                0
            )

            for index in range(
                primitive.getNumPrimitives()
            ):

                start = primitive.getPrimitiveStart(
                    index
                )

                end = primitive.getPrimitiveEnd(
                    index
                )

                indices = [

                    primitive.getVertex(vertex_index)

                    for vertex_index in range(start, end)
                ]

                self.assertEqual(
                    len(indices),
                    3
                )

                first, second, third = indices

                first_vertex = Vec3(
                    *vertices[first]
                )

                second_vertex = Vec3(
                    *vertices[second]
                )

                third_vertex = Vec3(
                    *vertices[third]
                )

                first_edge = (
                    second_vertex - first_vertex
                )

                second_edge = (
                    third_vertex - first_vertex
                )

                normal = first_edge.cross(
                    second_edge
                )

                expected_normal = Vec3(
                    *normals[first]
                )

                self.assertGreater(
                    normal.dot(expected_normal),
                    0.0
                )


    def test_white_vertex_colours(self):

        surface = self.create_surface()

        for node in (
            surface.vertical_node,
            surface.top_node
        ):

            geometry = self.get_geometry(
                node
            )

            reader = GeomVertexReader(
                geometry.getVertexData(),
                "color"
            )

            while not reader.isAtEnd():

                colour = reader.getData4f()

                self.assertEqual(
                    tuple(colour),
                    (1.0, 1.0, 1.0, 1.0)
                )


    def test_texture_assignment(self):

        surface = self.create_surface()

        self.assertEqual(
            surface.vertical_node.getTexture(),
            surface.vertical_texture
        )

        self.assertEqual(
            surface.top_node.getTexture(),
            surface.top_texture
        )

        self.assertNotEqual(
            surface.vertical_texture,
            surface.top_texture
        )


    def test_texture_generation_arguments(self):

        surface = self.create_surface(
            surface_brightness=0.15,
            text_brightness=0.85
        )

        self.vertical_texture_mock.assert_called_once()

        self.top_texture_mock.assert_called_once()

        vertical_generator = (
            self.vertical_texture_mock.call_args.args[0]
        )

        top_generator = (
            self.top_texture_mock.call_args.args[0]
        )

        self.assertIs(
            vertical_generator,
            top_generator
        )

        self.assertIs(
            vertical_generator.metadata,
            surface.metadata
        )

        self.assertEqual(
            vertical_generator.colour,
            surface.colour
        )

        self.assertEqual(
            vertical_generator.surface_brightness,
            0.15
        )

        self.assertEqual(
            vertical_generator.text_brightness,
            0.85
        )


    def test_depth_configuration(self):

        surface = self.create_surface()

        self.assertTrue(
            surface.node.getDepthTest()
        )

        self.assertTrue(
            surface.node.getDepthWrite()
        )


    def test_hide_preserves_resources(self):

        surface = self.create_surface()

        surface.hide()

        self.assertFalse(
            surface.is_visible
        )

        self.assertTrue(
            surface.is_materialised
        )

        self.assertEqual(
            surface.geometry_node_count,
            2
        )

        self.assertEqual(
            surface.vertex_count,
            20
        )

        self.assertEqual(
            surface.triangle_count,
            10
        )

        self.assertEqual(
            surface.texture_count,
            2
        )


    def test_show_after_hide(self):

        surface = self.create_surface()

        surface.hide()

        surface.show()

        self.assertTrue(
            surface.is_visible
        )

        self.vertical_texture_mock.assert_called_once()

        self.top_texture_mock.assert_called_once()


    def test_parent_visibility(self):

        parent = self.root.attachNewNode(
            "city_block"
        )

        surface = self.create_surface(
            parent=parent
        )

        parent.hide()

        self.assertFalse(
            surface.is_visible
        )

        self.assertTrue(
            surface.is_materialised
        )

        parent.show()

        self.assertTrue(
            surface.is_visible
        )


    def test_destroy_releases_resources(self):

        surface = self.create_surface()

        surface.destroy()

        self.assertFalse(
            surface.is_materialised
        )

        self.assertFalse(
            surface.is_visible
        )

        self.assertIsNone(
            surface.node
        )

        self.assertIsNone(
            surface.vertical_node
        )

        self.assertIsNone(
            surface.top_node
        )

        self.assertIsNone(
            surface.vertical_texture
        )

        self.assertIsNone(
            surface.top_texture
        )

        self.assertEqual(
            surface.geometry_node_count,
            0
        )

        self.assertEqual(
            surface.vertex_count,
            0
        )

        self.assertEqual(
            surface.triangle_count,
            0
        )

        self.assertEqual(
            surface.texture_count,
            0
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_repeated_destroy(self):

        surface = self.create_surface()

        surface.destroy()

        surface.destroy()

        self.assertFalse(
            surface.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_visibility_operations_after_destroy(self):

        surface = self.create_surface()

        surface.destroy()

        surface.show()

        surface.hide()

        self.assertFalse(
            surface.is_visible
        )


    def test_recreate_after_destroy(self):

        surface = self.create_surface()

        surface.destroy()

        surface.create()

        self.assertTrue(
            surface.is_materialised
        )

        self.assertTrue(
            surface.is_visible
        )

        self.assertEqual(
            surface.vertex_count,
            20
        )

        self.assertEqual(
            surface.texture_count,
            2
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_recreate_existing_surface(self):

        surface = self.create_surface()

        previous_texture = surface.vertical_texture

        surface.create()

        self.assertTrue(
            surface.is_materialised
        )

        self.assertNotEqual(
            surface.vertical_texture,
            previous_texture
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )

        self.assertEqual(
            self.vertical_texture_mock.call_count,
            2
        )

        self.assertEqual(
            self.top_texture_mock.call_count,
            2
        )


    def test_repeated_materialisation(self):

        surface = self.create_surface()

        for iteration in range(10):

            with self.subTest(iteration=iteration):

                surface.destroy()

                self.assertEqual(
                    self.root.getNumChildren(),
                    0
                )

                surface.create()

                self.assertEqual(
                    self.root.getNumChildren(),
                    1
                )

                self.assertEqual(
                    surface.geometry_node_count,
                    2
                )

                self.assertEqual(
                    surface.texture_count,
                    2
                )


    def test_vertical_texture_failure_cleanup(self):

        self.vertical_texture_mock.side_effect = (
            RuntimeError("Vertical texture failure")
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Vertical texture failure"
        ):

            self.create_surface()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )

        self.top_texture_mock.assert_not_called()


    def test_top_texture_failure_cleanup(self):

        self.top_texture_mock.side_effect = (
            RuntimeError("Top texture failure")
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Top texture failure"
        ):

            self.create_surface()

        self.vertical_texture_mock.assert_called_once()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_surface_creation_failure_cleanup(self):

        original_method = (
            FileMetadataSurface.create_surface_group
        )

        def create_surface_group(
            instance,
            name,
            faces,
            texture
        ):

            if name == "file_metadata_top":

                raise RuntimeError(
                    "Top surface failure"
                )

            return original_method(
                instance,
                name,
                faces,
                texture
            )

        with patch.object(
            FileMetadataSurface,
            "create_surface_group",
            autospec=True,
            side_effect=create_surface_group
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Top surface failure"
            ):

                self.create_surface()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_failed_recreation_releases_resources(self):

        surface = self.create_surface()

        self.top_texture_mock.side_effect = (
            RuntimeError("Texture recreation failure")
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Texture recreation failure"
        ):

            surface.create()

        self.assertFalse(
            surface.is_materialised
        )

        self.assertEqual(
            surface.geometry_node_count,
            0
        )

        self.assertEqual(
            surface.texture_count,
            0
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_recovery_after_failed_recreation(self):

        surface = self.create_surface()

        self.top_texture_mock.side_effect = (
            RuntimeError("Texture recreation failure")
        )

        with self.assertRaises(RuntimeError):

            surface.create()

        self.top_texture_mock.side_effect = (
            self.create_top_texture
        )

        surface.create()

        self.assertTrue(
            surface.is_materialised
        )

        self.assertEqual(
            surface.texture_count,
            2
        )


    def test_multiple_independent_surfaces(self):

        first_surface = self.create_surface()

        second_placement = replace(
            self.placement,
            position=(30.0, 40.0, 0.0)
        )

        second_surface = self.create_surface(
            placement=second_placement
        )

        first_surface.destroy()

        self.assertFalse(
            first_surface.is_materialised
        )

        self.assertTrue(
            second_surface.is_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_alignment_with_batched_geometry(self):

        surface = self.create_surface()

        original_geometry = FileMonolithGeometry(
            position=self.placement.position,
            dimensions=self.visual_properties.dimensions
        )

        actual_vertices = (

            self.read_vertices(surface.vertical_node)

            + self.read_vertices(surface.top_node)
        )

        expected_vertices = []

        for name, vertices, normal in (
            original_geometry.get_faces()
        ):

            if name == "bottom":

                continue

            for vertex in vertices:

                expected_vertices.append(

                    tuple(

                        coordinate + component * surface.surface_offset

                        for coordinate, component in zip(
                            vertex,
                            normal
                        )
                    )
                )

        self.assertEqual(
            len(actual_vertices),
            len(expected_vertices)
        )

        for actual, expected in zip(
            actual_vertices,
            expected_vertices
        ):

            translated = tuple(

                coordinate + position

                for coordinate, position in zip(
                    actual,
                    self.placement.position
                )
            )

            self.assert_position_equal(
                translated,
                expected
            )


    def test_batched_geometry_remains_unchanged(self):

        batch = BatchedFileMonoliths(
            parent=self.root,
            placements=(self.placement,)
        )

        self.addCleanup(
            batch.destroy
        )

        original_surface_node = batch.surface_node

        original_edge_node = batch.edge_node

        original_vertices = self.read_vertices(
            batch.surface_node
        )

        surface = self.create_surface()

        surface.hide()

        surface.show()

        surface.destroy()

        self.assertTrue(
            batch.is_materialised
        )

        self.assertEqual(
            batch.surface_node,
            original_surface_node
        )

        self.assertEqual(
            batch.edge_node,
            original_edge_node
        )

        self.assertEqual(
            self.read_vertices(batch.surface_node),
            original_vertices
        )

        self.assertEqual(
            batch.geometry_node_count,
            2
        )

        self.assertEqual(
            batch.file_count,
            1
        )


class TestRealFileMetadataSurface(unittest.TestCase):

    def test_real_metadata_textures(self):

        root = NodePath(
            "test_root"
        )

        self.addCleanup(
            root.removeNode
        )

        metadata = FileMetadata(
            name="Example.pdf",
            size_bytes=2048,
            created_at=datetime(2026, 1, 1, 10, 30),
            modified_at=datetime(2026, 2, 1, 12, 45)
        )

        properties = FileVisualProperties(
            width=2.0,
            depth=2.0,
            height=4.0,
            colour=(0.0, 0.8, 1.0, 1.0)
        )

        placement = FilePlacement(
            metadata=metadata,
            visual_properties=properties,
            position=(0.0, 0.0, 0.0)
        )

        surface = FileMetadataSurface(
            parent=root,
            placement=placement
        )

        self.addCleanup(
            surface.destroy
        )

        self.assertTrue(
            surface.is_materialised
        )

        self.assertEqual(
            surface.vertical_texture.getXSize(),
            512
        )

        self.assertEqual(
            surface.vertical_texture.getYSize(),
            1024
        )

        self.assertEqual(
            surface.top_texture.getXSize(),
            512
        )

        self.assertEqual(
            surface.top_texture.getYSize(),
            512
        )

        self.assertTrue(
            surface.vertical_texture.hasRamImage()
        )

        self.assertTrue(
            surface.top_texture.hasRamImage()
        )

        self.assertGreater(
            surface.vertical_texture.getNumRamMipmapImages(),
            1
        )

        self.assertGreater(
            surface.top_texture.getNumRamMipmapImages(),
            1
        )

        self.assertEqual(
            surface.texture_count,
            2
        )

        self.assertEqual(
            surface.geometry_node_count,
            2
        )

        surface.destroy()

        self.assertEqual(
            root.getNumChildren(),
            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )