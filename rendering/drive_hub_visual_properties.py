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
class DriveHubVisualProperties:

    pathway_width: float = 4.0

    pathway_spacing_ratio: float = 0.8

    plaza_connection_ratio: float = 0.9

    pathway_surface_colour: tuple = (
        0.025,
        0.055,
        0.070,
        1.0
    )

    pathway_boundary_colour: tuple = (
        0.0,
        0.40,
        0.50,
        1.0
    )

    pathway_centre_colour: tuple = (
        0.0,
        0.50,
        0.65,
        1.0
    )

    plot_surface_colour: tuple = (
        0.035,
        0.020,
        0.055,
        1.0
    )

    plot_boundary_colour: tuple = (
        0.45,
        0.25,
        0.65,
        1.0
    )

    plaza_surface_colour: tuple = (
        0.025,
        0.065,
        0.080,
        1.0
    )

    plaza_colour: tuple = (
        0.0,
        0.90,
        1.0,
        1.0
    )


    def __post_init__(self):

        if not math.isfinite(
            self.pathway_width
        ) or self.pathway_width <= 0:

            raise ValueError(
                "Pathway width must be positive and finite."
            )

        if not math.isfinite(
            self.pathway_spacing_ratio
        ) or not 0 < self.pathway_spacing_ratio <= 1:

            raise ValueError(
                "Pathway spacing ratio must be "
                "greater than zero and no greater than one."
            )

        if not math.isfinite(
            self.plaza_connection_ratio
        ) or not 0 < self.plaza_connection_ratio < 1:

            raise ValueError(
                "Plaza connection ratio must be "
                "between zero and one."
            )

        colour_names = (

            "pathway_surface_colour",

            "pathway_boundary_colour",

            "pathway_centre_colour",

            "plot_surface_colour",

            "plot_boundary_colour",

            "plaza_surface_colour",

            "plaza_colour"
        )

        for name in colour_names:

            colour = tuple(
                getattr(self, name)
            )

            self.validate_colour(
                name,
                colour
            )

            object.__setattr__(
                self,
                name,
                colour
            )


    @staticmethod
    def validate_colour(
        name,
        colour
    ):

        if len(colour) != 4:

            raise ValueError(
                f"{name} requires four colour components."
            )

        for component in colour:

            if not math.isfinite(
                component
            ) or not 0 <= component <= 1:

                raise ValueError(
                    f"Invalid colour component in {name}."
                )