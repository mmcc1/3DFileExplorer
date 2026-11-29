import math

from layout.environment_bounds import EnvironmentBounds


class RotatedRectangleBounds:

    @staticmethod
    def calculate(
        position,
        width,
        depth,
        heading=0.0
    ):

        x, y, z = position

        if not all(
            math.isfinite(value)
            for value in position
        ):

            raise ValueError(
                "Rectangle position must be finite."
            )

        dimensions = {

            "width": width,

            "depth": depth
        }

        for name, value in dimensions.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"Rectangle {name} must be "
                    f"positive and finite."
                )

        if not math.isfinite(heading):

            raise ValueError(
                "Rectangle heading must be finite."
            )

        normalised_heading = (
            heading % 360.0
        )

        # Handle cardinal rotations explicitly to avoid
        # introducing floating-point errors into otherwise
        # axis-aligned boundaries.

        if normalised_heading in (0.0, 180.0):

            world_width = width

            world_depth = depth

        elif normalised_heading in (90.0, 270.0):

            world_width = depth

            world_depth = width

        else:

            radians = math.radians(
                normalised_heading
            )

            cosine = abs(
                math.cos(radians)
            )

            sine = abs(
                math.sin(radians)
            )

            world_width = (

                width * cosine

                + depth * sine
            )

            world_depth = (

                width * sine

                + depth * cosine
            )

        half_width = (
            world_width / 2
        )

        half_depth = (
            world_depth / 2
        )

        bounds = EnvironmentBounds(

            minimum_x=x - half_width,

            maximum_x=x + half_width,

            minimum_y=y - half_depth,

            maximum_y=y + half_depth
        )

        return bounds