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