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

from layout.city_layout import CityLayout

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_district import GatewayDistrict


@dataclass(frozen=True)
class EnvironmentLayout:

    city: CityLayout

    gateway_district: GatewayDistrict | None

    bounds: EnvironmentBounds


    @property
    def navigation_origin(self):

        return (
            self.city.navigation_origin
        )


    @property
    def file_count(self):

        return (
            self.city.file_count
        )


    @property
    def block_count(self):

        return (
            self.city.block_count
        )


    @property
    def gateway_count(self):

        if self.gateway_district is None:

            return 0

        return (
            self.gateway_district.gateway_count
        )


    @property
    def width(self):

        return self.bounds.width


    @property
    def depth(self):

        return self.bounds.depth


    def get_file_placements(self):

        placements = (
            self.city.get_world_file_placements()
        )

        return placements


    def get_gateway_placements(self):

        if self.gateway_district is None:

            return ()

        return (
            self.gateway_district.placements
        )