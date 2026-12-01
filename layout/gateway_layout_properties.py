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


@dataclass(frozen=True)
class GatewayLayoutProperties:

    side_clearance: float = 2.0

    approach_clearance: float = 8.0

    plot_spacing: float = 4.0

    perimeter_padding: float = 4.0

    corridor_width: float = 8.0

    columns_per_side: int = 3

    city_separation: float = 8.0


    def __post_init__(self):

        properties = {

            "side_clearance": self.side_clearance,

            "approach_clearance": self.approach_clearance,

            "plot_spacing": self.plot_spacing,

            "perimeter_padding": self.perimeter_padding,

            "corridor_width": self.corridor_width,

            "city_separation": self.city_separation
        }

        for name, value in properties.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"{name} must be positive and finite."
                )

        if (
            type(self.columns_per_side) is not int
            or self.columns_per_side <= 0
        ):

            raise ValueError(
                "Columns per side must be a positive integer."
            )


    @property
    def gateways_per_row(self):

        return (
            self.columns_per_side
            * 2
        )


    def calculate_plot_width(
        self,
        gateway_width
    ):

        width = (
            gateway_width
            + self.side_clearance * 2
        )

        return width


    def calculate_plot_depth(
        self,
        gateway_depth
    ):

        depth = (
            gateway_depth
            + self.approach_clearance * 2
        )

        return depth