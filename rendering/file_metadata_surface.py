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

import math

from panda3d.core import Geom
from panda3d.core import GeomNode
from panda3d.core import GeomTriangles
from panda3d.core import GeomVertexArrayFormat
from panda3d.core import GeomVertexData
from panda3d.core import GeomVertexFormat
from panda3d.core import GeomVertexWriter
from panda3d.core import InternalName

from layout.file_placement import FilePlacement

from models.file_metadata import FileMetadata

from spatial.file_visual_properties import FileVisualProperties

from rendering.file_monolith_geometry import FileMonolithGeometry

from rendering.file_metadata_texture import FileMetadataTexture


class FileMetadataSurface:

    TEXTURE_COORDINATES = (

        (0.0, 0.0),

        (1.0, 0.0),

        (1.0, 1.0),

        (0.0, 1.0)
    )


    def __init__(
        self,
        parent,
        placement,
        surface_brightness=0.08,
        text_brightness=0.7,
        surface_offset=0.005
    ):

        if not isinstance(
            placement,
            FilePlacement
        ):

            raise TypeError(
                "Expected a file placement."
            )

        if not isinstance(
            placement.metadata,
            FileMetadata
        ):

            raise TypeError(
                "Expected file metadata."
            )

        if not isinstance(
            placement.visual_properties,
            FileVisualProperties
        ):

            raise TypeError(
                "Expected file visual properties."
            )

        if (

            not math.isfinite(surface_brightness)

            or not 0.0 <= surface_brightness <= 1.0
        ):

            raise ValueError(
                "Surface brightness must be between zero and one."
            )

        if (

            not math.isfinite(text_brightness)

            or not 0.0 <= text_brightness <= 1.0
        ):

            raise ValueError(
                "Text brightness must be between zero and one."
            )

        if (

            not math.isfinite(surface_offset)

            or surface_offset <= 0
        ):

            raise ValueError(
                "Surface offset must be positive and finite."
            )

        self.parent = parent

        self.placement = placement

        self.surface_brightness = surface_brightness

        self.text_brightness = text_brightness

        self.surface_offset = surface_offset

        self.node = None

        self.vertical_node = None

        self.top_node = None

        self.vertical_texture = None

        self.top_texture = None

        self.validate_placement()

        self.geometry = FileMonolithGeometry(
            position=(0.0, 0.0, 0.0),
            dimensions=self.dimensions
        )

        self.create()


    def validate_placement(self):

        FileMonolithGeometry(
            position=self.position,
            dimensions=self.dimensions
        )

        if len(self.colour) != 4:

            raise ValueError(
                "Colour must contain four components."
            )

        for component in self.colour:

            if (

                not math.isfinite(component)

                or not 0.0 <= component <= 1.0
            ):

                raise ValueError(
                    "Colour components must be between zero and one."
                )


    @property
    def metadata(self):

        return self.placement.metadata


    @property
    def position(self):

        return self.placement.position


    @property
    def dimensions(self):

        return self.placement.visual_properties.dimensions


    @property
    def colour(self):

        return self.placement.visual_properties.colour


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()

            and self.vertical_node is not None

            and not self.vertical_node.isEmpty()

            and self.top_node is not None

            and not self.top_node.isEmpty()

            and self.vertical_texture is not None

            and self.top_texture is not None
        )


    @property
    def is_visible(self):

        return (

            self.is_materialised

            and not self.node.isHidden()

            and not self.vertical_node.isHidden()

            and not self.top_node.isHidden()
        )


    @property
    def geometry_node_count(self):

        count = 0

        for node in (
            self.vertical_node,
            self.top_node
        ):

            if (

                node is not None

                and not node.isEmpty()
            ):

                count += 1

        return count


    @property
    def vertex_count(self):

        count = 0

        for node in (
            self.vertical_node,
            self.top_node
        ):

            if (

                node is None

                or node.isEmpty()
            ):

                continue

            geometry_node = node.node()

            for index in range(
                geometry_node.getNumGeoms()
            ):

                geometry = geometry_node.getGeom(
                    index
                )

                vertex_data = geometry.getVertexData()

                count += vertex_data.getNumRows()

        return count


    @property
    def triangle_count(self):

        count = 0

        for node in (
            self.vertical_node,
            self.top_node
        ):

            if (

                node is None

                or node.isEmpty()
            ):

                continue

            geometry_node = node.node()

            for geometry_index in range(
                geometry_node.getNumGeoms()
            ):

                geometry = geometry_node.getGeom(
                    geometry_index
                )

                for primitive_index in range(
                    geometry.getNumPrimitives()
                ):

                    primitive = geometry.getPrimitive(
                        primitive_index
                    )

                    count += primitive.getNumPrimitives()

        return count


    @property
    def texture_count(self):

        count = 0

        if self.vertical_texture is not None:

            count += 1

        if self.top_texture is not None:

            count += 1

        return count


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "file_metadata_surface"
        )

        try:

            self.node.setPos(
                *self.position
            )

            self.node.setLightOff()

            self.node.setDepthTest(
                True
            )

            self.node.setDepthWrite(
                True
            )

            self.create_textures()

            self.create_surfaces()

        except Exception:

            self.destroy()

            raise


    def create_textures(self):

        texture_generator = FileMetadataTexture(
            metadata=self.metadata,
            colour=self.colour,
            surface_brightness=self.surface_brightness,
            text_brightness=self.text_brightness
        )

        self.vertical_texture = (
            texture_generator.create_vertical_texture()
        )

        self.top_texture = (
            texture_generator.create_top_texture()
        )


    def create_vertex_data(
        self,
        name,
        vertex_count
    ):

        array_format = GeomVertexArrayFormat()

        array_format.addColumn(
            InternalName.getVertex(),
            3,
            Geom.NTFloat32,
            Geom.CPoint
        )

        array_format.addColumn(
            InternalName.getNormal(),
            3,
            Geom.NTFloat32,
            Geom.CNormal
        )

        array_format.addColumn(
            InternalName.getColor(),
            4,
            Geom.NTFloat32,
            Geom.CColor
        )

        array_format.addColumn(
            InternalName.getTexcoord(),
            2,
            Geom.NTFloat32,
            Geom.CTexcoord
        )

        vertex_format = GeomVertexFormat()

        vertex_format.addArray(
            array_format
        )

        vertex_format = GeomVertexFormat.registerFormat(
            vertex_format
        )

        vertex_data = GeomVertexData(
            name,
            vertex_format,
            Geom.UHStatic
        )

        vertex_data.setNumRows(
            vertex_count
        )

        return vertex_data


    def create_surfaces(self):

        vertical_faces = []

        top_faces = []

        for face in self.geometry.get_faces():

            name, vertices, normal = face

            if name == "bottom":

                continue

            if name == "top":

                top_faces.append(
                    face
                )

            else:

                vertical_faces.append(
                    face
                )

        self.vertical_node = self.create_surface_group(
            name="file_metadata_vertical",
            faces=vertical_faces,
            texture=self.vertical_texture
        )

        self.top_node = self.create_surface_group(
            name="file_metadata_top",
            faces=top_faces,
            texture=self.top_texture
        )


    def offset_vertex(
        self,
        vertex,
        normal
    ):

        # Displace the face along its outward normal
        # without changing its dimensions.

        position = tuple(

            coordinate + normal_component * self.surface_offset

            for coordinate, normal_component in zip(
                vertex,
                normal
            )
        )

        return position


    def create_surface_group(
        self,
        name,
        faces,
        texture
    ):

        vertex_count = (
            len(faces) * 4
        )

        vertex_data = self.create_vertex_data(
            name=name,
            vertex_count=vertex_count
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

        triangles = GeomTriangles(
            Geom.UHStatic
        )

        vertex_offset = 0

        for _, vertices, normal in faces:

            for index, vertex in enumerate(vertices):

                position = self.offset_vertex(
                    vertex=vertex,
                    normal=normal
                )

                texture_coordinate = (
                    self.TEXTURE_COORDINATES[index]
                )

                vertex_writer.addData3f(
                    *position
                )

                normal_writer.addData3f(
                    *normal
                )

                # The texture already contains the
                # appropriate background and text colours.

                colour_writer.addData4f(
                    1.0,
                    1.0,
                    1.0,
                    1.0
                )

                texture_writer.addData2f(
                    *texture_coordinate
                )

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

        triangles.closePrimitive()

        geometry = Geom(
            vertex_data
        )

        geometry.addPrimitive(
            triangles
        )

        geometry_node = GeomNode(
            name
        )

        geometry_node.addGeom(
            geometry
        )

        node = self.node.attachNewNode(
            geometry_node
        )

        node.setTexture(
            texture
        )

        return node


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        try:

            if self.node is not None:

                self.node.removeNode()

        finally:

            self.node = None

            self.vertical_node = None

            self.top_node = None

            self.vertical_texture = None

            self.top_texture = None