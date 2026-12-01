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

from panda3d.core import Geom
from panda3d.core import GeomNode
from panda3d.core import GeomTriangles
from panda3d.core import GeomVertexData
from panda3d.core import GeomVertexFormat
from panda3d.core import GeomVertexWriter
from panda3d.core import LineSegs
from rendering.file_metadata_texture import FileMetadataTexture


class FileMonolith:

    def __init__(
        self,
        parent,
        position,
        dimensions,
        colour,
        surface_brightness=0.08,
        edge_thickness=2.0,
        metadata=None
    ):

        if any(dimension <= 0 for dimension in dimensions):

            raise ValueError(
                "Monolith dimensions must be positive."
            )

        self.parent = parent

        self.position = position

        self.dimensions = dimensions

        self.colour = colour

        self.surface_brightness = surface_brightness

        self.edge_thickness = edge_thickness

        self.metadata = metadata

        self.vertical_texture = None

        self.top_texture = None

        self.node = None

        self.surface_node = None

        self.edge_node = None

        self.create()


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "file_monolith"
        )

        self.node.setPos(
            *self.position
        )

        self.create_surfaces()

        self.create_edges()


    def get_vertices(self):

        width, depth, height = self.dimensions

        half_width = width / 2

        half_depth = depth / 2

        return [
            (-half_width, -half_depth, 0),
            (half_width, -half_depth, 0),
            (half_width, half_depth, 0),
            (-half_width, half_depth, 0),

            (-half_width, -half_depth, height),
            (half_width, -half_depth, height),
            (half_width, half_depth, height),
            (-half_width, half_depth, height)
        ]


    def get_faces(self):

        # Face vertices are ordered counter-clockwise
        # when viewed from outside the monolith.

        return [
            {
                "name": "front",
                "vertices": (0, 1, 5, 4),
                "normal": (0, -1, 0)
            },
            {
                "name": "right",
                "vertices": (1, 2, 6, 5),
                "normal": (1, 0, 0)
            },
            {
                "name": "back",
                "vertices": (2, 3, 7, 6),
                "normal": (0, 1, 0)
            },
            {
                "name": "left",
                "vertices": (3, 0, 4, 7),
                "normal": (-1, 0, 0)
            },
            {
                "name": "top",
                "vertices": (4, 5, 6, 7),
                "normal": (0, 0, 1)
            },
            {
                "name": "bottom",
                "vertices": (3, 2, 1, 0),
                "normal": (0, 0, -1)
            }
        ]


    def get_surface_colour(self):

        red, green, blue, alpha = self.colour

        return (
            red * self.surface_brightness,
            green * self.surface_brightness,
            blue * self.surface_brightness,
            1.0
        )


    def create_surfaces(self):

        vertices = self.get_vertices()

        faces = self.get_faces()

        surface_colour = self.get_surface_colour()

        vertex_format = GeomVertexFormat.getV3n3c4t2()

        vertex_data = GeomVertexData(
            "monolith_surfaces",
            vertex_format,
            Geom.UHStatic
        )

        vertex_data.setNumRows(
            len(faces) * 4
        )

        vertex_writer = GeomVertexWriter(
            vertex_data,
            "vertex"
        )

        normal_writer = GeomVertexWriter(
            vertex_data,
            "normal"
        )

        colour_writer = GeomVertexWriter(
            vertex_data,
            "color"
        )

        texture_writer = GeomVertexWriter(
            vertex_data,
            "texcoord"
        )

        texture_coordinates = [
            (0, 0),
            (1, 0),
            (1, 1),
            (0, 1)
        ]

        self.surface_node = self.node.attachNewNode(
            "monolith_surfaces"
        )

        self.surface_node.setLightOff()

        if self.metadata is not None:

            texture_generator = FileMetadataTexture(
                metadata=self.metadata,
                colour=self.colour,
                surface_brightness=self.surface_brightness
            )

            self.vertical_texture = (
                texture_generator.create_vertical_texture()
            )

            self.top_texture = (
                texture_generator.create_top_texture()
            )

        surface_groups = {
            "vertical": GeomTriangles(Geom.UHStatic),
            "top": GeomTriangles(Geom.UHStatic),
            "bottom": GeomTriangles(Geom.UHStatic)
        }

        vertex_offset = 0

        for face in faces:

            face_name = face["name"]

            if face_name == "top":

                group_name = "top"

            elif face_name == "bottom":

                group_name = "bottom"

            else:

                group_name = "vertical"

            face_colour = surface_colour

            if self.metadata is not None:

                if group_name != "bottom":

                    # White vertex colours prevent the
                    # metadata texture from being darkened.

                    face_colour = (
                        1.0,
                        1.0,
                        1.0,
                        1.0
                    )

            for index, vertex_index in enumerate(
                face["vertices"]
            ):

                vertex = vertices[vertex_index]

                texture_coordinate = texture_coordinates[index]

                vertex_writer.addData3f(
                    *vertex
                )

                normal_writer.addData3f(
                    *face["normal"]
                )

                colour_writer.addData4f(
                    *face_colour
                )

                texture_writer.addData2f(
                    *texture_coordinate
                )

            triangles = surface_groups[group_name]

            triangles.addVertices(
                vertex_offset,
                vertex_offset + 1,
                vertex_offset + 2
            )

            triangles.addVertices(
                vertex_offset,
                vertex_offset + 2,
                vertex_offset + 3
            )

            vertex_offset += 4

        for group_name, triangles in surface_groups.items():

            triangles.closePrimitive()

            geometry = Geom(
                vertex_data
            )

            geometry.addPrimitive(
                triangles
            )

            geometry_node = GeomNode(
                f"monolith_{group_name}"
            )

            geometry_node.addGeom(
                geometry
            )

            surface = self.surface_node.attachNewNode(
                geometry_node
            )

            if group_name == "vertical":

                if self.vertical_texture is not None:

                    surface.setTexture(
                        self.vertical_texture
                    )

            elif group_name == "top":

                if self.top_texture is not None:

                    surface.setTexture(
                        self.top_texture
                    )


    def create_edges(self):

        vertices = self.get_vertices()

        edges = [
            (0, 1),
            (1, 2),
            (2, 3),
            (3, 0),

            (4, 5),
            (5, 6),
            (6, 7),
            (7, 4),

            (0, 4),
            (1, 5),
            (2, 6),
            (3, 7)
        ]

        lines = LineSegs(
            "monolith_edges"
        )

        lines.setThickness(
            self.edge_thickness
        )

        lines.setColor(
            *self.colour
        )

        for start_index, end_index in edges:

            start_vertex = vertices[start_index]

            end_vertex = vertices[end_index]

            lines.moveTo(
                *start_vertex
            )

            lines.drawTo(
                *end_vertex
            )

        geometry = lines.create()

        self.edge_node = self.node.attachNewNode(
            geometry
        )

        self.edge_node.setLightOff()

        # Bias the edges slightly towards the camera
        # to reduce depth conflicts with the surfaces.

        self.edge_node.setDepthOffset(1)


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None

        self.surface_node = None

        self.edge_node = None

        self.vertical_texture = None

        self.top_texture = None