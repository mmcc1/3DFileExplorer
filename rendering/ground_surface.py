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
from panda3d.core import GeomVertexData
from panda3d.core import GeomVertexFormat
from panda3d.core import GeomVertexWriter
from layout.oriented_rectangle import OrientedRectangle

class GroundSurface:

    def __init__(
        self,
        name,
        z
    ):

        self.name = name

        self.z = z

        vertex_format = (
            GeomVertexFormat.getV3c4()
        )

        self.vertex_data = GeomVertexData(
            name,
            vertex_format,
            Geom.UHStatic
        )

        self.vertex_writer = GeomVertexWriter(
            self.vertex_data,
            "vertex"
        )

        self.colour_writer = GeomVertexWriter(
            self.vertex_data,
            "color"
        )

        self.triangles = GeomTriangles(
            Geom.UHStatic
        )

        self.vertex_count = 0

        self.triangle_count = 0


    def add_vertex(
        self,
        x,
        y,
        colour
    ):

        index = self.vertex_count

        self.vertex_writer.addData3f(
            x,
            y,
            self.z
        )

        self.colour_writer.addData4f(
            *colour
        )

        self.vertex_count += 1

        return index


    def add_triangle(
        self,
        first,
        second,
        third
    ):

        self.triangles.addVertices(
            first,
            second,
            third
        )

        self.triangle_count += 1


    def add_rectangle(
        self,
        bounds,
        colour
    ):

        vertices = (

            (bounds.minimum_x, bounds.minimum_y),

            (bounds.maximum_x, bounds.minimum_y),

            (bounds.maximum_x, bounds.maximum_y),

            (bounds.minimum_x, bounds.maximum_y)
        )

        indices = []

        for x, y in vertices:

            index = self.add_vertex(
                x,
                y,
                colour
            )

            indices.append(
                index
            )

        self.add_triangle(
            indices[0],
            indices[1],
            indices[2]
        )

        self.add_triangle(
            indices[0],
            indices[2],
            indices[3]
        )


    def add_oriented_rectangle(
        self,
        rectangle,
        colour
    ):

        if not isinstance(
            rectangle,
            OrientedRectangle
        ):

            raise TypeError(
                "Expected an oriented rectangle."
            )

        indices = []

        for x, y in rectangle.corners:

            index = self.add_vertex(

                x,

                y,

                colour
            )

            indices.append(
                index
            )

        self.add_triangle(

            indices[0],

            indices[1],

            indices[2]
        )

        self.add_triangle(

            indices[0],

            indices[2],

            indices[3]
        )


    def add_circle(
        self,
        centre_x,
        centre_y,
        radius,
        segments,
        colour
    ):

        if not math.isfinite(radius) or radius <= 0:

            raise ValueError(
                "Circle radius must be positive and finite."
            )

        if type(segments) is not int or segments < 3:

            raise ValueError(
                "A circle requires at least three segments."
            )

        centre_index = self.add_vertex(
            centre_x,
            centre_y,
            colour
        )

        perimeter_indices = []

        for index in range(segments):

            angle = (
                math.tau * index / segments
            )

            x = (
                centre_x
                + math.cos(angle) * radius
            )

            y = (
                centre_y
                + math.sin(angle) * radius
            )

            vertex_index = self.add_vertex(
                x,
                y,
                colour
            )

            perimeter_indices.append(
                vertex_index
            )

        for index in range(segments):

            next_index = (
                (index + 1) % segments
            )

            self.add_triangle(
                centre_index,
                perimeter_indices[index],
                perimeter_indices[next_index]
            )


    def create_node(
        self,
        parent
    ):

        self.triangles.closePrimitive()

        geometry = Geom(
            self.vertex_data
        )

        geometry.addPrimitive(
            self.triangles
        )

        geometry_node = GeomNode(
            self.name
        )

        geometry_node.addGeom(
            geometry
        )

        node = parent.attachNewNode(
            geometry_node
        )

        node.setLightOff()

        return node