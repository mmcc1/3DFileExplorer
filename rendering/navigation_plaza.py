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

from panda3d.core import LineSegs

from rendering.ground_surface import GroundSurface


class NavigationPlaza:

    def __init__(
        self,
        parent,
        position,
        visual_properties
    ):

        self.parent = parent

        self.position = position

        self.visual_properties = visual_properties

        self.node = None

        self.create()


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "navigation_plaza"
        )

        self.node.setPos(
            *self.position
        )

        try:

            self.create_surface()

            self.create_markings()

        except Exception:

            self.destroy()

            raise


    def create_surface(self):

        properties = self.visual_properties

        # Place the plaza above the street surface
        # but below the infrastructure markings.

        surface_z = (

            properties.surface_z

            +

            properties.marking_z

        ) / 2

        surface = GroundSurface(
            name="navigation_plaza_surface",
            z=surface_z
        )

        surface.add_circle(
            centre_x=0.0,
            centre_y=0.0,
            radius=properties.plaza_radius,
            segments=properties.plaza_segments,
            colour=properties.plaza_surface_colour
        )

        surface.create_node(
            self.node
        )


    def create_markings(self):

        properties = self.visual_properties

        lines = LineSegs(
            "navigation_plaza_markings"
        )

        lines.setThickness(
            properties.boundary_thickness
        )

        lines.setColor(
            *properties.plaza_colour
        )

        radius = properties.plaza_radius

        self.draw_ring(
            lines,
            radius
        )

        self.draw_ring(
            lines,
            radius * 0.65
        )

        self.draw_crosshair(
            lines,
            radius * 0.25
        )

        self.draw_direction_markers(
            lines,
            radius
        )

        geometry = lines.create()

        node = self.node.attachNewNode(
            geometry
        )

        node.setLightOff()

        node.setDepthOffset(2)


    def draw_ring(
        self,
        lines,
        radius
    ):

        properties = self.visual_properties

        z = properties.marking_z

        lines.moveTo(
            radius,
            0.0,
            z
        )

        for index in range(
            1,
            properties.plaza_segments + 1
        ):

            angle = (

                math.tau

                * index

                / properties.plaza_segments
            )

            x = math.cos(angle) * radius

            y = math.sin(angle) * radius

            lines.drawTo(
                x,
                y,
                z
            )


    def draw_crosshair(
        self,
        lines,
        length
    ):

        z = self.visual_properties.marking_z

        lines.moveTo(
            -length,
            0.0,
            z
        )

        lines.drawTo(
            length,
            0.0,
            z
        )

        lines.moveTo(
            0.0,
            -length,
            z
        )

        lines.drawTo(
            0.0,
            length,
            z
        )


    def draw_direction_markers(
        self,
        lines,
        radius
    ):

        z = self.visual_properties.marking_z

        for index in range(4):

            angle = (
                index * math.pi / 2
            )

            direction_x = math.cos(angle)

            direction_y = math.sin(angle)

            tangent_x = -direction_y

            tangent_y = direction_x

            tip_distance = radius * 0.92

            base_distance = radius * 0.78

            half_width = radius * 0.10

            tip_x = direction_x * tip_distance

            tip_y = direction_y * tip_distance

            base_x = direction_x * base_distance

            base_y = direction_y * base_distance

            lines.moveTo(
                base_x + tangent_x * half_width,
                base_y + tangent_y * half_width,
                z
            )

            lines.drawTo(
                tip_x,
                tip_y,
                z
            )

            lines.drawTo(
                base_x - tangent_x * half_width,
                base_y - tangent_y * half_width,
                z
            )


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None