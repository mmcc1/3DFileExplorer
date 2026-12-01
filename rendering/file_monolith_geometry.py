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


@dataclass(frozen=True)
class FileMonolithGeometry:

    position: tuple[float, float, float]

    dimensions: tuple[float, float, float]


    # Face definitions contain the face name,
    # corner indices and outward-facing normal.

    FACES = (

        (
            "front",
            (0, 1, 5, 4),
            (0.0, -1.0, 0.0)
        ),

        (
            "right",
            (1, 2, 6, 5),
            (1.0, 0.0, 0.0)
        ),

        (
            "back",
            (2, 3, 7, 6),
            (0.0, 1.0, 0.0)
        ),

        (
            "left",
            (3, 0, 4, 7),
            (-1.0, 0.0, 0.0)
        ),

        (
            "top",
            (4, 5, 6, 7),
            (0.0, 0.0, 1.0)
        ),

        (
            "bottom",
            (3, 2, 1, 0),
            (0.0, 0.0, -1.0)
        )
    )


    EDGES = (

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
    )


    def __post_init__(self):

        position = tuple(
            self.position
        )

        dimensions = tuple(
            self.dimensions
        )

        if len(position) != 3:

            raise ValueError(
                "Position must contain three coordinates."
            )

        if len(dimensions) != 3:

            raise ValueError(
                "Dimensions must contain three values."
            )

        for coordinate in position:

            if not math.isfinite(coordinate):

                raise ValueError(
                    "Position coordinates must be finite."
                )

        for dimension in dimensions:

            if (

                not math.isfinite(dimension)

                or dimension <= 0
            ):

                raise ValueError(
                    "Dimensions must be positive and finite."
                )

        object.__setattr__(
            self,
            "position",
            position
        )

        object.__setattr__(
            self,
            "dimensions",
            dimensions
        )

        corners = self.create_corners()

        for corner in corners:

            if not all(
                math.isfinite(value)
                for value in corner
            ):

                raise ValueError(
                    "Corner coordinates must be finite."
                )

        if (

            corners[0][0] >= corners[1][0]

            or corners[0][1] >= corners[3][1]

            or corners[0][2] >= corners[4][2]
        ):

            raise ValueError(
                "Dimensions are too small for the supplied position."
            )

        object.__setattr__(
            self,
            "_corners",
            corners
        )


    @property
    def width(self):

        return self.dimensions[0]


    @property
    def depth(self):

        return self.dimensions[1]


    @property
    def height(self):

        return self.dimensions[2]


    @property
    def corners(self):

        return self._corners


    @property
    def vertex_count(self):

        return len(
            self.corners
        )


    @property
    def face_count(self):

        return len(
            self.FACES
        )


    @property
    def triangle_count(self):

        return (
            self.face_count * 2
        )


    @property
    def edge_count(self):

        return len(
            self.EDGES
        )


    def create_corners(self):

        x, y, z = self.position

        half_width = (
            self.width / 2
        )

        half_depth = (
            self.depth / 2
        )

        minimum_x = (
            x - half_width
        )

        maximum_x = (
            x + half_width
        )

        minimum_y = (
            y - half_depth
        )

        maximum_y = (
            y + half_depth
        )

        minimum_z = z

        maximum_z = (
            z + self.height
        )

        corners = (

            (minimum_x, minimum_y, minimum_z),

            (maximum_x, minimum_y, minimum_z),

            (maximum_x, maximum_y, minimum_z),

            (minimum_x, maximum_y, minimum_z),

            (minimum_x, minimum_y, maximum_z),

            (maximum_x, minimum_y, maximum_z),

            (maximum_x, maximum_y, maximum_z),

            (minimum_x, maximum_y, maximum_z)
        )

        return corners


    def get_faces(self):

        faces = []

        for name, indices, normal in self.FACES:

            vertices = tuple(

                self.corners[index]

                for index in indices
            )

            face = (

                name,

                vertices,

                normal
            )

            faces.append(
                face
            )

        return tuple(
            faces
        )


    def get_triangles(self):

        triangles = []

        for _, indices, _ in self.FACES:

            first, second, third, fourth = indices

            triangles.append(
                (first, second, third)
            )

            triangles.append(
                (first, third, fourth)
            )

        return tuple(
            triangles
        )


    def get_edges(self):

        edges = []

        for first, second in self.EDGES:

            edge = (

                self.corners[first],

                self.corners[second]
            )

            edges.append(
                edge
            )

        return tuple(
            edges
        )