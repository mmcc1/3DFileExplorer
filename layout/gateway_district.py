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

from layout.gateway_placement import GatewayPlacement

from models.gateway_type import GatewayType


@dataclass(frozen=True)
class GatewayDistrict:

    placements: tuple[GatewayPlacement, ...]

    bounds: EnvironmentBounds

    corridor_bounds: EnvironmentBounds

    connecting_street_bounds: EnvironmentBounds

    row_count: int


    @property
    def gateway_count(self):

        return len(
            self.placements
        )


    @property
    def parent_gateway(self):

        for placement in self.placements:

            if placement.gateway_type == GatewayType.PARENT_DIRECTORY:

                return placement

        return None

    @property
    def drive_hub_gateway(self):

        for placement in self.placements:

            if placement.gateway_type == GatewayType.DRIVE_HUB:

                return placement

        return None


    @property
    def return_gateway(self):

        return_gateway_types = (

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE_HUB
        )

        for placement in self.placements:

            if placement.gateway_type in return_gateway_types:

                return placement

        return None


    @property
    def has_return_gateway(self):

        return self.return_gateway is not None


    @property
    def child_gateways(self):

        placements = tuple(

            placement

            for placement in self.placements

            if placement.gateway_type == GatewayType.CHILD_DIRECTORY
        )

        return placements


    @property
    def drive_gateways(self):

        placements = tuple(

            placement

            for placement in self.placements

            if placement.gateway_type == GatewayType.DRIVE
        )

        return placements


    @property
    def width(self):

        return self.bounds.width


    @property
    def depth(self):

        return self.bounds.depth