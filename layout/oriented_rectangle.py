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

from layout.rotated_rectangle_bounds import (
    RotatedRectangleBounds
)


@dataclass(frozen=True)
class OrientedRectangle:

    position: tuple[float, float, float]

    width: float

    depth: float

    heading: float = 0.0


    def __post_init__(self):

        position = tuple(
            self.position
        )

        if len(position) != 3:

            raise ValueError(
                "Rectangle position requires "
                "three coordinates."
            )

        object.__setattr__(
            self,
            "position",
            position
        )

        # Validate the spatial parameters using the
        # existing rectangle bounds implementation.

        RotatedRectangleBounds.calculate(

            position=self.position,

            width=self.width,

            depth=self.depth,

            heading=self.heading
        )


    @property
    def half_width(self):

        return self.width / 2


    @property
    def half_depth(self):

        return self.depth / 2


    @property
    def bounds(self):

        bounds = RotatedRectangleBounds.calculate(

            position=self.position,

            width=self.width,

            depth=self.depth,

            heading=self.heading
        )

        return bounds


    @property
    def rotation_components(self):

        heading = (
            self.heading % 360.0
        )

        # Preserve exact transformations for
        # cardinal rotations.

        if heading == 0.0:

            return (1.0, 0.0)

        if heading == 90.0:

            return (0.0, 1.0)

        if heading == 180.0:

            return (-1.0, 0.0)

        if heading == 270.0:

            return (0.0, -1.0)

        radians = math.radians(
            heading
        )

        cosine = math.cos(
            radians
        )

        sine = math.sin(
            radians
        )

        return (
            cosine,
            sine
        )


    def local_to_world(
        self,
        x,
        y
    ):

        cosine, sine = (
            self.rotation_components
        )

        world_x = (

            self.position[0]

            + x * cosine

            - y * sine
        )

        world_y = (

            self.position[1]

            + x * sine

            + y * cosine
        )

        return (
            world_x,
            world_y
        )


    def world_to_local(
        self,
        x,
        y
    ):

        cosine, sine = (
            self.rotation_components
        )

        offset_x = (
            x - self.position[0]
        )

        offset_y = (
            y - self.position[1]
        )

        local_x = (

            offset_x * cosine

            + offset_y * sine
        )

        local_y = (

            -offset_x * sine

            + offset_y * cosine
        )

        return (
            local_x,
            local_y
        )


    @property
    def corners(self):

        local_corners = (

            (
                -self.half_width,
                -self.half_depth
            ),

            (
                self.half_width,
                -self.half_depth
            ),

            (
                self.half_width,
                self.half_depth
            ),

            (
                -self.half_width,
                self.half_depth
            )
        )

        corners = tuple(

            self.local_to_world(
                x,
                y
            )

            for x, y in local_corners
        )

        return corners


    def contains(
        self,
        x,
        y,
        tolerance=1e-9
    ):

        if not math.isfinite(tolerance) or tolerance < 0:

            raise ValueError(
                "Containment tolerance must be "
                "non-negative and finite."
            )

        if not (
            math.isfinite(x)
            and math.isfinite(y)
        ):

            return False

        local_x, local_y = self.world_to_local(
            x,
            y
        )

        inside_x = (

            abs(local_x)

            <= self.half_width + tolerance
        )

        inside_y = (

            abs(local_y)

            <= self.half_depth + tolerance
        )

        return (
            inside_x
            and inside_y
        )