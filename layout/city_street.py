from dataclasses import dataclass

from layout.environment_bounds import EnvironmentBounds

from layout.street_orientation import StreetOrientation


@dataclass(frozen=True)
class CityStreet:

    street_index: int

    orientation: StreetOrientation

    bounds: EnvironmentBounds


    @property
    def position(self):

        return self.bounds.centre


    @property
    def width(self):

        if self.orientation == StreetOrientation.NORTH_SOUTH:

            return self.bounds.width

        return self.bounds.depth


    @property
    def length(self):

        if self.orientation == StreetOrientation.NORTH_SOUTH:

            return self.bounds.depth

        return self.bounds.width


    @property
    def is_central(self):

        return self.street_index == 0