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

from layout.file_placement import FilePlacement

from rendering.file_monolith_geometry import FileMonolithGeometry


@dataclass(frozen=True)
class FileSpatialBounds:

    minimum_x: float

    maximum_x: float

    minimum_y: float

    maximum_y: float

    minimum_z: float

    maximum_z: float


    def __post_init__(self):

        coordinates = (

            self.minimum_x,

            self.maximum_x,

            self.minimum_y,

            self.maximum_y,

            self.minimum_z,

            self.maximum_z
        )

        for coordinate in coordinates:

            self.validate_finite_number(
                coordinate,
                "Boundary coordinate"
            )

        if self.maximum_x <= self.minimum_x:

            raise ValueError(
                "Invalid X spatial boundaries."
            )

        if self.maximum_y <= self.minimum_y:

            raise ValueError(
                "Invalid Y spatial boundaries."
            )

        if self.maximum_z <= self.minimum_z:

            raise ValueError(
                "Invalid Z spatial boundaries."
            )


    @staticmethod
    def validate_finite_number(
        value,
        name
    ):

        if (

            isinstance(value, bool)

            or not isinstance(value, (int, float))
        ):

            raise ValueError(
                f"{name} must be a finite number."
            )

        try:

            is_finite = math.isfinite(
                value
            )

        except OverflowError:

            is_finite = False

        if not is_finite:

            raise ValueError(
                f"{name} must be a finite number."
            )


    @classmethod
    def normalise_position(
        cls,
        position
    ):

        try:

            coordinates = tuple(
                position
            )

        except TypeError:

            raise ValueError(
                "Position must contain three coordinates."
            ) from None

        if len(coordinates) != 3:

            raise ValueError(
                "Position must contain three coordinates."
            )

        for coordinate in coordinates:

            cls.validate_finite_number(
                coordinate,
                "Position coordinate"
            )

        return tuple(

            float(coordinate)

            for coordinate in coordinates
        )


    @property
    def width(self):

        return (
            self.maximum_x
            - self.minimum_x
        )


    @property
    def depth(self):

        return (
            self.maximum_y
            - self.minimum_y
        )


    @property
    def height(self):

        return (
            self.maximum_z
            - self.minimum_z
        )


    @property
    def volume(self):

        return (

            self.width

            * self.depth

            * self.height
        )


    @property
    def centre(self):

        centre_x = (

            self.minimum_x / 2

            + self.maximum_x / 2
        )

        centre_y = (

            self.minimum_y / 2

            + self.maximum_y / 2
        )

        centre_z = (

            self.minimum_z / 2

            + self.maximum_z / 2
        )

        return (

            centre_x,

            centre_y,

            centre_z
        )


    def contains(
        self,
        position
    ):

        x, y, z = self.normalise_position(
            position
        )

        inside_x = (

            self.minimum_x

            <= x

            <= self.maximum_x
        )

        inside_y = (

            self.minimum_y

            <= y

            <= self.maximum_y
        )

        inside_z = (

            self.minimum_z

            <= z

            <= self.maximum_z
        )

        return (

            inside_x

            and inside_y

            and inside_z
        )


    @staticmethod
    def axis_distance(
        coordinate,
        minimum,
        maximum
    ):

        if coordinate < minimum:

            return (
                minimum
                - coordinate
            )

        if coordinate > maximum:

            return (
                coordinate
                - maximum
            )

        return 0.0


    def distance_components(
        self,
        position
    ):

        x, y, z = self.normalise_position(
            position
        )

        distance_x = self.axis_distance(

            coordinate=x,

            minimum=self.minimum_x,

            maximum=self.maximum_x
        )

        distance_y = self.axis_distance(

            coordinate=y,

            minimum=self.minimum_y,

            maximum=self.maximum_y
        )

        distance_z = self.axis_distance(

            coordinate=z,

            minimum=self.minimum_z,

            maximum=self.maximum_z
        )

        return (

            distance_x,

            distance_y,

            distance_z
        )


    def distance_squared(
        self,
        position
    ):

        distance_x, distance_y, distance_z = (
            self.distance_components(
                position
            )
        )

        squared_distance = (

            distance_x * distance_x

            + distance_y * distance_y

            + distance_z * distance_z
        )

        return squared_distance


    def distance(
        self,
        position
    ):

        components = self.distance_components(
            position
        )

        return math.hypot(
            *components
        )


    def intersects_sphere(
        self,
        position,
        radius
    ):

        self.validate_finite_number(
            radius,
            "Sphere radius"
        )

        if radius < 0:

            raise ValueError(
                "Sphere radius must not be negative."
            )

        radius = float(
            radius
        )

        radius_squared = (
            radius * radius
        )

        distance_squared = self.distance_squared(
            position
        )

        # Fall back to the actual distance if squaring
        # causes overflow or underflow.

        if (

            not math.isfinite(radius_squared)

            or not math.isfinite(distance_squared)

            or radius_squared == 0.0

            or distance_squared == 0.0
        ):

            return (
                self.distance(position)
                <= radius
            )

        return (
            distance_squared
            <= radius_squared
        )


    @classmethod
    def from_placement(
        cls,
        placement
    ):

        if not isinstance(
            placement,
            FilePlacement
        ):

            raise TypeError(
                "Expected a file placement."
            )

        geometry = FileMonolithGeometry(

            position=placement.position,

            dimensions=placement.visual_properties.dimensions
        )

        minimum_corner = geometry.corners[0]

        maximum_corner = geometry.corners[6]

        bounds = cls(

            minimum_x=minimum_corner[0],

            maximum_x=maximum_corner[0],

            minimum_y=minimum_corner[1],

            maximum_y=maximum_corner[1],

            minimum_z=minimum_corner[2],

            maximum_z=maximum_corner[2]
        )

        return bounds


    @classmethod
    def combine(
        cls,
        bounds
    ):

        try:

            iterator = iter(
                bounds
            )

        except TypeError:

            raise TypeError(
                "Expected an iterable of spatial bounds."
            ) from None

        try:

            first = next(
                iterator
            )

        except StopIteration:

            raise ValueError(
                "At least one spatial bounds instance is required."
            ) from None

        if not isinstance(
            first,
            cls
        ):

            raise TypeError(
                "Expected a file spatial bounds instance."
            )

        minimum_x = first.minimum_x

        maximum_x = first.maximum_x

        minimum_y = first.minimum_y

        maximum_y = first.maximum_y

        minimum_z = first.minimum_z

        maximum_z = first.maximum_z

        for current in iterator:

            if not isinstance(
                current,
                cls
            ):

                raise TypeError(
                    "Expected a file spatial bounds instance."
                )

            minimum_x = min(

                minimum_x,

                current.minimum_x
            )

            maximum_x = max(

                maximum_x,

                current.maximum_x
            )

            minimum_y = min(

                minimum_y,

                current.minimum_y
            )

            maximum_y = max(

                maximum_y,

                current.maximum_y
            )

            minimum_z = min(

                minimum_z,

                current.minimum_z
            )

            maximum_z = max(

                maximum_z,

                current.maximum_z
            )

        combined = cls(

            minimum_x=minimum_x,

            maximum_x=maximum_x,

            minimum_y=minimum_y,

            maximum_y=maximum_y,

            minimum_z=minimum_z,

            maximum_z=maximum_z
        )

        return combined