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

from models.gateway_metadata import GatewayMetadata

from spatial.gateway_visual_properties import GatewayVisualProperties

from layout.rotated_rectangle_bounds import (
    RotatedRectangleBounds
)
from layout.oriented_rectangle import OrientedRectangle


@dataclass(frozen=True)
class GatewayPlacement:

    metadata: GatewayMetadata

    visual_properties: GatewayVisualProperties

    position: tuple[float, float, float]

    heading: float

    reserved_bounds: EnvironmentBounds

    reserved_plot: OrientedRectangle | None = None


    def __post_init__(self):

        plot = self.reserved_plot

        if plot is None:

            return

        if not isinstance(
            plot,
            OrientedRectangle
        ):

            raise TypeError(
                "Invalid reserved plot geometry."
            )

        if plot.position != self.position:

            raise ValueError(
                "Reserved plot position does not "
                "match the gateway position."
            )

        if (
            plot.heading % 360.0
            != self.heading % 360.0
        ):

            raise ValueError(
                "Reserved plot heading does not "
                "match the gateway heading."
            )

        if plot.bounds != self.reserved_bounds:

            raise ValueError(
                "Reserved plot geometry does not "
                "match the reserved bounds."
            )

        if (
            plot.width < self.visual_properties.width
            or plot.depth < self.visual_properties.depth
        ):

            raise ValueError(
                "Reserved plot cannot be smaller "
                "than the gateway."
            )


    @property
    def has_reserved_plot(self):

        return self.reserved_plot is not None


    @property
    def gateway_type(self):

        return (
            self.visual_properties.gateway_type
        )


    @property
    def physical_bounds(self):

        bounds = RotatedRectangleBounds.calculate(

            position=self.position,

            width=self.visual_properties.width,

            depth=self.visual_properties.depth,

            heading=self.heading
        )

        return bounds