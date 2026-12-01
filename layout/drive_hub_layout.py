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

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_placement import GatewayPlacement

from models.gateway_type import GatewayType


@dataclass(frozen=True)
class DriveHubLayout:

    placements: tuple[GatewayPlacement, ...]

    bounds: EnvironmentBounds

    plaza_radius: float

    ring_radius: float


    def __post_init__(self):

        if not isinstance(
            self.bounds,
            EnvironmentBounds
        ):

            raise TypeError(
                "Invalid drive hub bounds."
            )

        if not math.isfinite(
            self.plaza_radius
        ) or self.plaza_radius <= 0:

            raise ValueError(
                "Plaza radius must be positive and finite."
            )

        if not math.isfinite(
            self.ring_radius
        ) or self.ring_radius < 0:

            raise ValueError(
                "Ring radius must be non-negative and finite."
            )

        placements = tuple(
            self.placements
        )

        for placement in placements:

            if not isinstance(
                placement,
                GatewayPlacement
            ):

                raise TypeError(
                    "Invalid drive gateway placement."
                )

            if placement.gateway_type != GatewayType.DRIVE:

                raise ValueError(
                    "Only drive gateways are permitted "
                    "in the drive hub."
                )

        if placements and self.ring_radius <= 0:

            raise ValueError(
                "A populated drive hub requires "
                "a positive ring radius."
            )

        if not placements and self.ring_radius != 0:

            raise ValueError(
                "An empty drive hub must have "
                "a ring radius of zero."
            )

        object.__setattr__(

            self,

            "placements",

            placements
        )


    @property
    def navigation_origin(self):

        return (
            0.0,
            0.0,
            0.0
        )


    @property
    def gateway_count(self):

        return len(
            self.placements
        )


    @property
    def drive_count(self):

        return self.gateway_count


    @property
    def drive_gateways(self):

        return self.placements


    @property
    def file_count(self):

        return 0


    @property
    def block_count(self):

        return 0


    @property
    def is_empty(self):

        return (
            self.gateway_count == 0
        )


    @property
    def width(self):

        return self.bounds.width


    @property
    def depth(self):

        return self.bounds.depth


    @property
    def plaza_bounds(self):

        radius = self.plaza_radius

        bounds = EnvironmentBounds(

            minimum_x=-radius,

            maximum_x=radius,

            minimum_y=-radius,

            maximum_y=radius
        )

        return bounds


    def get_file_placements(self):

        return ()


    def get_gateway_placements(self):

        return self.placements