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
from panda3d.core import GeomLines
from panda3d.core import GeomTriangles
from panda3d.core import GeomVertexData
from panda3d.core import GeomVertexFormat
from panda3d.core import GeomVertexWriter

from layout.file_placement import FilePlacement

from rendering.file_monolith_geometry import (
    FileMonolithGeometry
)

#TEMP
from panda3d.core import GeomVertexArrayFormat
from panda3d.core import InternalName
#TEMP

class BatchedFileMonoliths:

    def __init__(
        self,
        parent,
        placements,
        surface_brightness=0.08,
        edge_thickness=2.0
    ):

        if (

            not math.isfinite(surface_brightness)

            or not 0.0 <= surface_brightness <= 1.0
        ):

            raise ValueError(
                "Surface brightness must be between zero and one."
            )

        if (

            not math.isfinite(edge_thickness)

            or edge_thickness <= 0
        ):

            raise ValueError(
                "Edge thickness must be positive and finite."
            )

        self.parent = parent

        self.placements = tuple(
            placements
        )

        self.surface_brightness = (
            surface_brightness
        )

        self.edge_thickness = (
            edge_thickness
        )

        self.node = None

        self.surface_node = None

        self.edge_node = None

        self.validate_placements()

        self.create()


    def validate_placements(self):

        for placement in self.placements:

            if not isinstance(
                placement,
                FilePlacement
            ):

                raise TypeError(
                    "Expected a file placement."
                )

            colour = placement.visual_properties.colour

            if len(colour) != 4:

                raise ValueError(
                    "Colour must contain four components."
                )

            for component in colour:

                if (

                    not math.isfinite(component)

                    or not 0.0 <= component <= 1.0
                ):

                    raise ValueError(
                        "Colour components must be between "
                        "zero and one."
                    )


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()
        )


    @property
    def file_count(self):

        return len(
            self.placements
        )


    @property
    def surface_vertex_count(self):

        if self.surface_node is None:

            return 0

        return (
            self.file_count * 8
        )


    @property
    def edge_vertex_count(self):

        if self.edge_node is None:

            return 0

        return (
            self.file_count * 8
        )


    @property
    def triangle_count(self):

        if self.surface_node is None:

            return 0

        return (
            self.file_count * 12
        )


    @property
    def edge_count(self):

        if self.edge_node is None:

            return 0

        return (
            self.file_count * 12
        )


    @property
    def geometry_node_count(self):

        count = 0

        if self.surface_node is not None:

            count += 1

        if self.edge_node is not None:

            count += 1

        return count


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "batched_file_monoliths"
        )

        try:

            if not self.placements:

                return

            self.create_geometry()

        except Exception:

            self.destroy()

            raise

    def create_vertex_data(
        self,
        name
    ):

        array_format = GeomVertexArrayFormat()

        array_format.addColumn(

            InternalName.getVertex(),

            3,

            Geom.NTFloat32,

            Geom.CPoint
        )

        array_format.addColumn(

            InternalName.getColor(),

            4,

            Geom.NTFloat32,

            Geom.CColor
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

        vertex_count = (
            self.file_count * 8
        )

        vertex_data.setNumRows(
            vertex_count
        )

        return vertex_data
    
    # def create_vertex_data(
    #     self,
    #     name
    # ):

    #     vertex_format = (
    #         GeomVertexFormat.getV3c4()
    #     )

    #     vertex_data = GeomVertexData(
    #         name,
    #         vertex_format,
    #         Geom.UHStatic
    #     )

    #     vertex_count = (
    #         self.file_count * 8
    #     )

    #     vertex_data.setNumRows(
    #         vertex_count
    #     )

    #     return vertex_data


    def create_geometry(self):

        surface_data = self.create_vertex_data(
            "batched_monolith_surface_vertices"
        )

        edge_data = self.create_vertex_data(
            "batched_monolith_edge_vertices"
        )

        surface_vertex_writer = GeomVertexWriter(
            surface_data,
            "vertex"
        )

        surface_colour_writer = GeomVertexWriter(
            surface_data,
            "color"
        )

        edge_vertex_writer = GeomVertexWriter(
            edge_data,
            "vertex"
        )

        edge_colour_writer = GeomVertexWriter(
            edge_data,
            "color"
        )

        triangles = GeomTriangles(
            Geom.UHStatic
        )

        triangles.setIndexType(
            Geom.NTUint32
        )

        lines = GeomLines(
            Geom.UHStatic
        )

        lines.setIndexType(
            Geom.NTUint32
        )

        vertex_offset = 0

        for placement in self.placements:

            properties = placement.visual_properties

            geometry = FileMonolithGeometry(
                position=placement.position,
                dimensions=properties.dimensions
            )

            surface_colour = self.get_surface_colour(
                properties.colour
            )

            edge_colour = properties.colour

            for corner in geometry.corners:

                surface_vertex_writer.addData3f(
                    *corner
                )

                surface_colour_writer.addData4f(
                    *surface_colour
                )

                edge_vertex_writer.addData3f(
                    *corner
                )

                edge_colour_writer.addData4f(
                    *edge_colour
                )

            for first, second, third in geometry.get_triangles():

                triangles.addVertices(

                    vertex_offset + first,

                    vertex_offset + second,

                    vertex_offset + third
                )

            for first, second in geometry.EDGES:

                lines.addVertices(

                    vertex_offset + first,

                    vertex_offset + second
                )

            vertex_offset += geometry.vertex_count

        triangles.closePrimitive()

        lines.closePrimitive()

        self.surface_node = self.create_geometry_node(
            name="batched_monolith_surfaces",
            vertex_data=surface_data,
            primitive=triangles
        )

        self.edge_node = self.create_geometry_node(
            name="batched_monolith_edges",
            vertex_data=edge_data,
            primitive=lines
        )

        self.edge_node.setRenderModeThickness(
            self.edge_thickness
        )

        self.edge_node.setDepthOffset(
            1
        )


    def get_surface_colour(
        self,
        colour
    ):

        red, green, blue, alpha = colour

        surface_colour = (

            red * self.surface_brightness,

            green * self.surface_brightness,

            blue * self.surface_brightness,

            alpha
        )

        return surface_colour


    def create_geometry_node(
        self,
        name,
        vertex_data,
        primitive
    ):

        geometry = Geom(
            vertex_data
        )

        geometry.addPrimitive(
            primitive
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

        node.setLightOff()

        return node


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        if self.edge_node is not None:

            self.edge_node.removeNode()

        self.edge_node = None

        if self.surface_node is not None:

            self.surface_node.removeNode()

        self.surface_node = None

        if self.node is not None:

            self.node.removeNode()

        self.node = None