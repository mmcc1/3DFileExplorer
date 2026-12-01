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
class InfrastructureVisualProperties:

    block_surface_colour: tuple = (
        0.015, 0.035, 0.045, 1.0
    )

    block_boundary_colour: tuple = (
        0.0, 0.65, 0.80, 1.0
    )

    street_surface_colour: tuple = (
        0.025, 0.055, 0.070, 1.0
    )

    street_boundary_colour: tuple = (
        0.0, 0.40, 0.50, 1.0
    )

    street_centre_colour: tuple = (
        0.0, 0.50, 0.65, 1.0
    )

    district_surface_colour: tuple = (
        0.015, 0.035, 0.045, 1.0
    )

    district_boundary_colour: tuple = (
        0.0, 0.65, 0.80, 1.0
    )

    gateway_plot_colour: tuple = (
        0.0, 0.30, 0.40, 1.0
    )

    parent_plot_colour: tuple = (
        0.65, 0.40, 0.0, 1.0
    )

    drive_plot_colour: tuple = (
        0.45, 0.25, 0.65, 1.0
    )

    plaza_surface_colour: tuple = (
        0.025, 0.065, 0.080, 1.0
    )

    plaza_colour: tuple = (
        0.0, 0.90, 1.0, 1.0
    )

    boundary_thickness: float = 1.5

    centre_line_thickness: float = 1.0

    street_edge_inset: float = 0.25

    dash_length: float = 2.0

    dash_gap: float = 2.0

    plaza_radius: float = 3.0

    plaza_segments: int = 64

    surface_z: float = -0.008

    marking_z: float = -0.002


    def __post_init__(self):

        positive_properties = {

            "boundary_thickness":
                self.boundary_thickness,

            "centre_line_thickness":
                self.centre_line_thickness,

            "street_edge_inset":
                self.street_edge_inset,

            "dash_length":
                self.dash_length,

            "dash_gap":
                self.dash_gap,

            "plaza_radius":
                self.plaza_radius
        }

        for name, value in positive_properties.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"{name} must be positive and finite."
                )

        if (
            type(self.plaza_segments) is not int
            or self.plaza_segments < 8
        ):

            raise ValueError(
                "Plaza segments must be an integer "
                "of at least eight."
            )

        if not math.isfinite(self.surface_z):

            raise ValueError(
                "Surface elevation must be finite."
            )

        if not math.isfinite(self.marking_z):

            raise ValueError(
                "Marking elevation must be finite."
            )

        if not (
            -0.01 < self.surface_z
            < self.marking_z < 0.0
        ):

            raise ValueError(
                "Infrastructure elevations must be "
                "between the ground grid and ground level."
            )