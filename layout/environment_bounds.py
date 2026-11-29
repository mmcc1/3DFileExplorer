import math

from dataclasses import dataclass


@dataclass(frozen=True)
class EnvironmentBounds:

    minimum_x: float

    maximum_x: float

    minimum_y: float

    maximum_y: float


    def __post_init__(self):

        coordinates = (

            self.minimum_x,

            self.maximum_x,

            self.minimum_y,

            self.maximum_y
        )

        if not all(
            math.isfinite(value)
            for value in coordinates
        ):

            raise ValueError(
                "Environment boundaries must be finite."
            )

        if self.maximum_x <= self.minimum_x:

            raise ValueError(
                "Invalid horizontal environment boundaries."
            )

        if self.maximum_y <= self.minimum_y:

            raise ValueError(
                "Invalid vertical environment boundaries."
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
    def area(self):

        return (
            self.width
            * self.depth
        )


    @property
    def centre(self):

        centre_x = (
            self.minimum_x
            + self.maximum_x
        ) / 2

        centre_y = (
            self.minimum_y
            + self.maximum_y
        ) / 2

        return (
            centre_x,
            centre_y,
            0.0
        )


    def contains(
        self,
        x,
        y
    ):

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

        return (
            inside_x
            and inside_y
        )