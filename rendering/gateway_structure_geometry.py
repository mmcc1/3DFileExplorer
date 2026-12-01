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

from dataclasses import dataclass

from rendering.file_monolith_geometry import (
    FileMonolithGeometry
)

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


@dataclass(frozen=True)
class GatewayStructureGeometry:

    position: tuple[float, float, float]

    visual_properties: GatewayVisualProperties

    heading: float = 0.0


    def __post_init__(self):

        if not isinstance(
            self.visual_properties,
            GatewayVisualProperties
        ):

            raise TypeError(
                "Expected gateway visual properties."
            )

        position = tuple(
            self.position
        )

        if len(position) != 3:

            raise ValueError(
                "Position must contain three coordinates."
            )

        if not all(
            math.isfinite(coordinate)
            for coordinate in position
        ):

            raise ValueError(
                "Position coordinates must be finite."
            )

        if not math.isfinite(self.heading):

            raise ValueError(
                "Gateway heading must be finite."
            )

        object.__setattr__(
            self,
            "position",
            position
        )

        components = self.create_components()

        object.__setattr__(
            self,
            "_components",
            components
        )

        local_vertices = self.create_local_vertices()

        object.__setattr__(
            self,
            "_local_vertices",
            local_vertices
        )

        vertices = self.create_vertices()

        object.__setattr__(
            self,
            "_vertices",
            vertices
        )

        triangles = self.create_triangles()

        object.__setattr__(
            self,
            "_triangles",
            triangles
        )

        edges = self.create_edges()

        object.__setattr__(
            self,
            "_edges",
            edges
        )


    @property
    def components(self):

        return self._components


    @property
    def left_pillar(self):

        return self.components[0]


    @property
    def right_pillar(self):

        return self.components[1]


    @property
    def header(self):

        return self.components[2]


    @property
    def component_count(self):

        return len(
            self.components
        )


    @property
    def local_vertices(self):

        return self._local_vertices


    @property
    def vertices(self):

        return self._vertices


    @property
    def vertex_count(self):

        return len(
            self.vertices
        )


    @property
    def face_count(self):

        return sum(

            component.face_count

            for component in self.components
        )


    @property
    def triangle_count(self):

        return len(
            self._triangles
        )


    @property
    def edge_count(self):

        return len(
            self._edges
        )


    def create_components(self):

        properties = self.visual_properties

        left_pillar = FileMonolithGeometry(

            position=(
                -properties.pillar_offset,
                0.0,
                0.0
            ),

            dimensions=properties.pillar_dimensions
        )

        right_pillar = FileMonolithGeometry(

            position=(
                properties.pillar_offset,
                0.0,
                0.0
            ),

            dimensions=properties.pillar_dimensions
        )

        header = FileMonolithGeometry(

            position=(
                0.0,
                0.0,
                properties.entrance_height
            ),

            dimensions=properties.header_dimensions
        )

        components = (

            left_pillar,

            right_pillar,

            header
        )

        return components


    def create_local_vertices(self):

        vertices = []

        for component in self.components:

            vertices.extend(
                component.corners
            )

        return tuple(
            vertices
        )


    def create_vertices(self):

        heading_radians = math.radians(
            self.heading % 360.0
        )

        cosine = math.cos(
            heading_radians
        )

        sine = math.sin(
            heading_radians
        )

        position_x, position_y, position_z = (
            self.position
        )

        vertices = []

        for x, y, z in self.local_vertices:

            rotated_x = (
                x * cosine
                - y * sine
            )

            rotated_y = (
                x * sine
                + y * cosine
            )

            vertex = (

                rotated_x + position_x,

                rotated_y + position_y,

                z + position_z
            )

            if not all(
                math.isfinite(coordinate)
                for coordinate in vertex
            ):

                raise ValueError(
                    "Transformed vertex coordinates "
                    "must be finite."
                )

            vertices.append(
                vertex
            )

        return tuple(
            vertices
        )


    def create_triangles(self):

        triangles = []

        vertex_offset = 0

        for component in self.components:

            for first, second, third in component.get_triangles():

                triangle = (

                    vertex_offset + first,

                    vertex_offset + second,

                    vertex_offset + third
                )

                triangles.append(
                    triangle
                )

            vertex_offset += component.vertex_count

        return tuple(
            triangles
        )


    def create_edges(self):

        edges = []

        vertex_offset = 0

        for component in self.components:

            for first, second in component.EDGES:

                edge = (

                    vertex_offset + first,

                    vertex_offset + second
                )

                edges.append(
                    edge
                )

            vertex_offset += component.vertex_count

        return tuple(
            edges
        )


    def get_triangles(self):

        return self._triangles


    def get_edges(self):

        return self._edges