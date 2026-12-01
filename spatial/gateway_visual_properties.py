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

from models.gateway_type import GatewayType


@dataclass(frozen=True)
class GatewayVisualProperties:

    gateway_type: GatewayType

    width: float = 6.0

    height: float = 6.5

    depth: float = 0.8

    pillar_width: float = 0.6

    header_height: float = 1.3

    surface_brightness: float = 0.08

    edge_thickness: float = 2.0


    def __post_init__(self):

        if not isinstance(
            self.gateway_type,
            GatewayType
        ):

            raise ValueError(
                "Invalid gateway type."
            )

        dimensions = (
            self.width,
            self.height,
            self.depth,
            self.pillar_width,
            self.header_height
        )

        if any(
            dimension <= 0
            for dimension in dimensions
        ):

            raise ValueError(
                "Gateway dimensions must be positive."
            )

        if self.pillar_width * 2 >= self.width:

            raise ValueError(
                "Gateway pillars leave no entrance width."
            )

        if self.header_height >= self.height:

            raise ValueError(
                "Gateway header leaves no entrance height."
            )

        if not 0 <= self.surface_brightness <= 1:

            raise ValueError(
                "Surface brightness must be between 0 and 1."
            )

        if self.edge_thickness <= 0:

            raise ValueError(
                "Edge thickness must be positive."
            )


    @property
    def entrance_width(self):

        return (
            self.width - self.pillar_width * 2
        )


    @property
    def entrance_height(self):

        return (
            self.height - self.header_height
        )


    @property
    def pillar_offset(self):

        return (
            self.width / 2
            - self.pillar_width / 2
        )


    @property
    def pillar_dimensions(self):

        return (
            self.pillar_width,
            self.depth,
            self.entrance_height
        )


    @property
    def header_dimensions(self):

        return (
            self.width,
            self.depth,
            self.header_height
        )


    @property
    def colour(self):

        colours = {

            GatewayType.CHILD_DIRECTORY: (
                0.0, 0.9, 1.0, 1.0
            ),

            GatewayType.PARENT_DIRECTORY: (
                1.0, 0.7, 0.0, 1.0
            ),

            GatewayType.DRIVE: (
                0.7, 0.4, 1.0, 1.0
            ),

            GatewayType.DRIVE_HUB: (
                0.7, 0.4, 1.0, 1.0
            )
        }

        return colours[self.gateway_type]