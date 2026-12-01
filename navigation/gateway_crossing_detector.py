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

from models.gateway_crossing_direction import GatewayCrossingDirection
from models.gateway_intersection import GatewayIntersection


class GatewayCrossingDetector:

    def detect(
        self,
        previous_position,
        current_position,
        entrance_width,
        entrance_height
    ):

        if entrance_width <= 0:

            raise ValueError(
                "Entrance width must be positive."
            )

        if entrance_height <= 0:

            raise ValueError(
                "Entrance height must be positive."
            )

        previous_x, previous_y, previous_z = (
            previous_position
        )

        current_x, current_y, current_z = (
            current_position
        )

        direction = self.get_crossing_direction(
            previous_y,
            current_y
        )

        if direction is None:

            return None

        delta_x = current_x - previous_x

        delta_y = current_y - previous_y

        delta_z = current_z - previous_z

        segment_fraction = (
            -previous_y / delta_y
        )

        intersection_x = (
            previous_x
            + delta_x * segment_fraction
        )

        intersection_z = (
            previous_z
            + delta_z * segment_fraction
        )

        if not self.is_inside_entrance(
            intersection_x,
            intersection_z,
            entrance_width,
            entrance_height
        ):

            return None

        intersection = GatewayIntersection(
            position=(
                intersection_x,
                0.0,
                intersection_z
            ),
            direction=direction,
            segment_fraction=segment_fraction
        )

        return intersection


    def get_crossing_direction(
        self,
        previous_y,
        current_y
    ):

        if previous_y < 0 and current_y > 0:

            return GatewayCrossingDirection.FRONT_TO_BACK

        if previous_y > 0 and current_y < 0:

            return GatewayCrossingDirection.BACK_TO_FRONT

        return None


    def is_inside_entrance(
        self,
        intersection_x,
        intersection_z,
        entrance_width,
        entrance_height
    ):

        half_width = entrance_width / 2

        inside_width = (
            -half_width
            < intersection_x
            < half_width
        )

        inside_height = (
            0
            < intersection_z
            < entrance_height
        )

        return (
            inside_width
            and inside_height
        )