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

from layout.gateway_placement import GatewayPlacement


@dataclass(frozen=True)
class GatewayArrival:

    position: tuple[float, float, float]

    orientation: tuple[float, float, float]

    reciprocal_gateway: GatewayPlacement | None = None


    @property
    def is_fallback(self):

        return (
            self.reciprocal_gateway is None
        )


    @property
    def has_reciprocal_gateway(self):

        return (
            self.reciprocal_gateway is not None
        )