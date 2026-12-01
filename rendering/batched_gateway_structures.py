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
from panda3d.core import GeomVertexArrayFormat
from panda3d.core import GeomVertexWriter
from panda3d.core import InternalName

from layout.gateway_placement import GatewayPlacement

from rendering.gateway_structure_geometry import (
    GatewayStructureGeometry
)


class BatchedGatewayStructures:

    def __init__(
        self,
        parent,
        placements
    ):

        self.parent = parent

        self.placements = tuple(
            placements
        )

        self.node = None

        self.surface_node = None

        self.edge_node = None

        self.edge_thickness = None

        self.validate_placements()

        self.create()


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()
        )


    @property
    def is_visible(self):

        return (

            self.is_materialised

            and not self.node.isHidden()
        )


    @property
    def gateway_count(self):

        return len(
            self.placements
        )


    @property
    def component_count(self):

        if not self.is_materialised:

            return 0

        return (
            self.gateway_count * 3
        )


    @property
    def surface_vertex_count(self):

        if self.surface_node is None:

            return 0

        return (
            self.gateway_count * 24
        )


    @property
    def edge_vertex_count(self):

        if self.edge_node is None:

            return 0

        return (
            self.gateway_count * 24
        )


    @property
    def triangle_count(self):

        if self.surface_node is None:

            return 0

        return (
            self.gateway_count * 36
        )


    @property
    def edge_count(self):

        if self.edge_node is None:

            return 0

        return (
            self.gateway_count * 36
        )


    @property
    def geometry_node_count(self):

        nodes = (

            self.surface_node,

            self.edge_node
        )

        return sum(

            node is not None

            for node in nodes
        )


    def validate_placements(self):

        edge_thickness = None

        for placement in self.placements:

            if not isinstance(
                placement,
                GatewayPlacement
            ):

                raise TypeError(
                    "Expected gateway placement."
                )

            properties = placement.visual_properties

            if (
                placement.metadata.gateway_type
                != properties.gateway_type
            ):

                raise ValueError(
                    "Gateway metadata and visual "
                    "types do not match."
                )

            colour = properties.colour

            if len(colour) != 4:

                raise ValueError(
                    "Gateway colour must contain "
                    "four components."
                )

            if not all(

                math.isfinite(value)

                and 0 <= value <= 1

                for value in colour
            ):

                raise ValueError(
                    "Gateway colour components "
                    "must be between 0 and 1."
                )

            brightness = properties.surface_brightness

            if (
                not math.isfinite(brightness)
                or not 0 <= brightness <= 1
            ):

                raise ValueError(
                    "Surface brightness must be "
                    "between 0 and 1."
                )

            thickness = properties.edge_thickness

            if (
                not math.isfinite(thickness)
                or thickness <= 0
            ):

                raise ValueError(
                    "Edge thickness must be "
                    "positive and finite."
                )

            if edge_thickness is None:

                edge_thickness = thickness

            elif thickness != edge_thickness:

                raise ValueError(
                    "All gateways in a batch must "
                    "share the same edge thickness."
                )

        self.edge_thickness = edge_thickness


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "batched_gateway_structures"
        )

        try:

            if self.gateway_count == 0:

                return

            self.create_geometry()

        except Exception:

            self.destroy()

            raise


    def create_vertex_data(
        self,
        name
    ):

        # Explicit floating-point RGBA avoids the
        # packed colour interpretation defect.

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

        vertex_data.setNumRows(
            self.gateway_count * 24
        )

        return vertex_data


    def create_geometry(self):

        surface_data = self.create_vertex_data(
            "gateway_surface_vertices"
        )

        edge_data = self.create_vertex_data(
            "gateway_edge_vertices"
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

        edges = GeomLines(
            Geom.UHStatic
        )

        edges.setIndexType(
            Geom.NTUint32
        )

        vertex_offset = 0

        for placement in self.placements:

            properties = placement.visual_properties

            geometry = GatewayStructureGeometry(

                position=placement.position,

                visual_properties=properties,

                heading=placement.heading
            )

            surface_colour = self.get_surface_colour(
                properties
            )

            edge_colour = properties.colour

            for vertex in geometry.vertices:

                surface_vertex_writer.addData3f(
                    *vertex
                )

                surface_colour_writer.addData4f(
                    *surface_colour
                )

                edge_vertex_writer.addData3f(
                    *vertex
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

            for first, second in geometry.get_edges():

                edges.addVertices(

                    vertex_offset + first,

                    vertex_offset + second
                )

            vertex_offset += geometry.vertex_count

        triangles.closePrimitive()

        edges.closePrimitive()

        self.surface_node = self.create_geometry_node(

            name="batched_gateway_surfaces",

            vertex_data=surface_data,

            primitive=triangles
        )

        self.edge_node = self.create_geometry_node(

            name="batched_gateway_edges",

            vertex_data=edge_data,

            primitive=edges
        )

        self.edge_node.setRenderModeThickness(
            self.edge_thickness
        )

        self.edge_node.setDepthOffset(
            1
        )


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


    def get_surface_colour(
        self,
        properties
    ):

        red, green, blue, alpha = (
            properties.colour
        )

        brightness = properties.surface_brightness

        colour = (

            red * brightness,

            green * brightness,

            blue * brightness,

            alpha
        )

        return colour


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        if self.edge_node is not None:

            self.edge_node.removeNode()

        if self.surface_node is not None:

            self.surface_node.removeNode()

        if self.node is not None:

            self.node.removeNode()

        self.edge_node = None

        self.surface_node = None

        self.node = None