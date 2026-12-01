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

from layout.environment_layout import EnvironmentLayout
from layout.drive_hub_layout import DriveHubLayout
from models.camera_pose import CameraPose


class EnvironmentOverviewResolver:

    def __init__(
        self,
        distance_multiplier=0.8,
        elevation_multiplier=0.8
    ):

        properties = {

            "distance_multiplier": distance_multiplier,

            "elevation_multiplier": elevation_multiplier
        }

        for name, value in properties.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"{name} must be positive and finite."
                )

        self.distance_multiplier = (
            distance_multiplier
        )

        self.elevation_multiplier = (
            elevation_multiplier
        )


    def resolve(
        self,
        layout
    ):

        if not isinstance(
            layout,
            (
                EnvironmentLayout,
                DriveHubLayout
            )
        ):

            raise TypeError(
                "Expected an environment layout."
            )

        centre_x, centre_y, centre_z = (
            layout.bounds.centre
        )

        extent = self.calculate_extent(
            layout
        )

        distance = (
            extent * self.distance_multiplier
        )

        elevation = (
            extent * self.elevation_multiplier
        )

        if not all(
            math.isfinite(value) and value > 0
            for value in (distance, elevation)
        ):

            raise ValueError(
                "Invalid overview camera dimensions."
            )

        position = (

            centre_x,

            centre_y - distance,

            centre_z + elevation
        )

        if not all(
            math.isfinite(value)
            for value in position
        ):

            raise ValueError(
                "Overview camera position must be finite."
            )

        pitch = self.calculate_pitch(
            distance=distance,
            elevation=elevation
        )

        orientation = (

            0.0,

            pitch,

            0.0
        )

        pose = CameraPose(
            position=position,
            orientation=orientation
        )

        return pose


    @staticmethod
    def calculate_extent(
        layout
    ):

        extent = max(
            layout.width,
            layout.depth
        )

        if not math.isfinite(extent) or extent <= 0:

            raise ValueError(
                "Environment extent must be "
                "positive and finite."
            )

        return extent


    @staticmethod
    def calculate_pitch(
        distance,
        elevation
    ):

        radians = math.atan2(
            elevation,
            distance
        )

        pitch = -math.degrees(
            radians
        )

        return pitch