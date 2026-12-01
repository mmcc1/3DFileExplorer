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
class DriveHubLayoutProperties:

    plaza_radius: float = 8.0

    side_clearance: float = 2.0

    approach_clearance: float = 8.0

    plot_spacing: float = 4.0

    plaza_clearance: float = 4.0

    perimeter_padding: float = 4.0

    starting_angle: float = 0.0


    def __post_init__(self):

        properties = {

            "plaza_radius": self.plaza_radius,

            "side_clearance": self.side_clearance,

            "approach_clearance": self.approach_clearance,

            "plot_spacing": self.plot_spacing,

            "plaza_clearance": self.plaza_clearance,

            "perimeter_padding": self.perimeter_padding
        }

        for name, value in properties.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"{name} must be positive and finite."
                )

        if not math.isfinite(
            self.starting_angle
        ):

            raise ValueError(
                "Starting angle must be finite."
            )


    def calculate_plot_width(
        self,
        gateway_width
    ):

        if not math.isfinite(
            gateway_width
        ) or gateway_width <= 0:

            raise ValueError(
                "Gateway width must be positive and finite."
            )

        width = (

            gateway_width

            + self.side_clearance * 2
        )

        return width


    def calculate_plot_depth(
        self,
        gateway_depth
    ):

        if not math.isfinite(
            gateway_depth
        ) or gateway_depth <= 0:

            raise ValueError(
                "Gateway depth must be positive and finite."
            )

        depth = (

            gateway_depth

            + self.approach_clearance * 2
        )

        return depth


    def calculate_plot_radius(
        self,
        gateway_width,
        gateway_depth
    ):

        plot_width = self.calculate_plot_width(
            gateway_width
        )

        plot_depth = self.calculate_plot_depth(
            gateway_depth
        )

        radius = (

            math.hypot(
                plot_width,
                plot_depth
            )

            / 2
        )

        return radius