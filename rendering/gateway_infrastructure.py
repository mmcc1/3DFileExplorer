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

from panda3d.core import LineSegs

from layout.environment_bounds import EnvironmentBounds

from models.gateway_type import GatewayType

from rendering.ground_surface import GroundSurface


class GatewayInfrastructure:

    def __init__(
        self,
        parent,
        district,
        visual_properties
    ):

        self.parent = parent

        self.district = district

        self.visual_properties = visual_properties

        self.node = None

        self.create()


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "gateway_infrastructure"
        )

        try:

            self.create_surfaces()

            self.create_boundaries()

        except Exception:

            self.destroy()

            raise


    def create_surfaces(self):

        properties = self.visual_properties

        district = self.district.bounds

        corridor = self.district.corridor_bounds

        surfaces = GroundSurface(
            name="gateway_district_surfaces",
            z=properties.surface_z
        )

        # Divide the district around the corridor to
        # avoid overlapping coplanar surfaces.

        if district.minimum_x < corridor.minimum_x:

            left_bounds = EnvironmentBounds(
                minimum_x=district.minimum_x,
                maximum_x=corridor.minimum_x,
                minimum_y=district.minimum_y,
                maximum_y=district.maximum_y
            )

            surfaces.add_rectangle(
                bounds=left_bounds,
                colour=properties.district_surface_colour
            )

        if district.maximum_x > corridor.maximum_x:

            right_bounds = EnvironmentBounds(
                minimum_x=corridor.maximum_x,
                maximum_x=district.maximum_x,
                minimum_y=district.minimum_y,
                maximum_y=district.maximum_y
            )

            surfaces.add_rectangle(
                bounds=right_bounds,
                colour=properties.district_surface_colour
            )

        surfaces.add_rectangle(
            bounds=corridor,
            colour=properties.street_surface_colour
        )

        surfaces.add_rectangle(
            bounds=self.district.connecting_street_bounds,
            colour=properties.street_surface_colour
        )

        surfaces.create_node(
            self.node
        )


    def create_boundaries(self):

        properties = self.visual_properties

        lines = LineSegs(
            "gateway_district_boundaries"
        )

        lines.setThickness(
            properties.boundary_thickness
        )

        lines.setColor(
            *properties.district_boundary_colour
        )

        self.draw_rectangle(
            lines,
            self.district.bounds
        )

        lines.setColor(
            *properties.street_boundary_colour
        )

        self.draw_corridor_edges(
            lines,
            self.district.corridor_bounds
        )

        self.draw_corridor_edges(
            lines,
            self.district.connecting_street_bounds
        )

        for placement in self.district.placements:

            colour = self.get_plot_colour(
                placement.gateway_type
            )

            lines.setColor(
                *colour
            )

            self.draw_rectangle(
                lines,
                placement.reserved_bounds
            )

        geometry = lines.create()

        node = self.node.attachNewNode(
            geometry
        )

        node.setLightOff()

        node.setDepthOffset(1)


    def get_plot_colour(
        self,
        gateway_type
    ):

        properties = self.visual_properties

        if gateway_type == GatewayType.PARENT_DIRECTORY:

            return properties.parent_plot_colour

        if gateway_type in (

            GatewayType.DRIVE,

            GatewayType.DRIVE_HUB
        ):

            return properties.drive_plot_colour

        return properties.gateway_plot_colour


    def draw_rectangle(
        self,
        lines,
        bounds
    ):

        z = self.visual_properties.marking_z

        lines.moveTo(
            bounds.minimum_x,
            bounds.minimum_y,
            z
        )

        lines.drawTo(
            bounds.maximum_x,
            bounds.minimum_y,
            z
        )

        lines.drawTo(
            bounds.maximum_x,
            bounds.maximum_y,
            z
        )

        lines.drawTo(
            bounds.minimum_x,
            bounds.maximum_y,
            z
        )

        lines.drawTo(
            bounds.minimum_x,
            bounds.minimum_y,
            z
        )


    def draw_corridor_edges(
        self,
        lines,
        bounds
    ):

        z = self.visual_properties.marking_z

        for x in (
            bounds.minimum_x,
            bounds.maximum_x
        ):

            lines.moveTo(
                x,
                bounds.minimum_y,
                z
            )

            lines.drawTo(
                x,
                bounds.maximum_y,
                z
            )


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None