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

from layout.drive_hub_layout import DriveHubLayout

from layout.oriented_rectangle import OrientedRectangle

from rendering.ground_surface import GroundSurface

from rendering.drive_hub_visual_properties import (
    DriveHubVisualProperties
)

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)


class DriveHubInfrastructure:

    def __init__(
        self,
        parent,
        layout,
        visual_properties=None,
        infrastructure_properties=None
    ):

        if not isinstance(
            layout,
            DriveHubLayout
        ):

            raise TypeError(
                "Expected a drive hub layout."
            )

        if visual_properties is None:

            visual_properties = (
                DriveHubVisualProperties()
            )

        if infrastructure_properties is None:

            infrastructure_properties = (
                InfrastructureVisualProperties()
            )

        if not isinstance(
            visual_properties,
            DriveHubVisualProperties
        ):

            raise TypeError(
                "Invalid drive hub visual properties."
            )

        if not isinstance(
            infrastructure_properties,
            InfrastructureVisualProperties
        ):

            raise TypeError(
                "Invalid infrastructure visual properties."
            )

        self.parent = parent

        self.layout = layout

        self.visual_properties = visual_properties

        self.infrastructure_properties = (
            infrastructure_properties
        )

        self.node = None

        self.surface_node = None

        self.boundary_node = None

        self.centre_line_node = None

        self.pathways = ()

        self.create()


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()
        )


    @property
    def pathway_count(self):

        return len(
            self.pathways
        )


    def create(self):

        self.destroy()

        try:

            self.node = self.parent.attachNewNode(
                "drive_hub_infrastructure"
            )

            self.pathways = self.create_pathways()

            self.create_surfaces()

            self.create_boundaries()

            self.create_centre_lines()

        except Exception:

            self.destroy()

            raise


    def create_pathways(self):

        pathways = []

        for placement in self.layout.placements:

            pathway = self.create_pathway(
                placement
            )

            pathways.append(
                pathway
            )

        return tuple(
            pathways
        )


    def calculate_connection_radius(self):

        radius = (

            self.layout.plaza_radius

            * self.visual_properties.plaza_connection_ratio
        )

        return radius


    def calculate_pathway_width(
        self,
        plot
    ):

        properties = self.visual_properties

        connection_radius = (
            self.calculate_connection_radius()
        )

        width = min(

            properties.pathway_width,

            plot.width
        )

        # Ensure the complete inner edge of the pathway
        # remains underneath the circular plaza.

        plaza_width_limit = (

            2.0

            * math.sqrt(

                self.layout.plaza_radius ** 2

                - connection_radius ** 2
            )
        )

        width = min(

            width,

            plaza_width_limit
        )

        gateway_count = self.layout.gateway_count

        # Each pathway occupies its own angular sector.
        # Restricting its width at the innermost point
        # prevents adjacent pathways from overlapping.

        if gateway_count > 2:

            half_angle = (

                math.pi

                / gateway_count
            )

            angular_width_limit = (

                2.0

                * connection_radius

                * math.tan(half_angle)

                * properties.pathway_spacing_ratio
            )

            width = min(

                width,

                angular_width_limit
            )

        return width


    def create_pathway(
        self,
        placement
    ):

        plot = placement.reserved_plot

        if plot is None:

            raise ValueError(
                "Drive gateway requires oriented "
                "reserved plot geometry."
            )

        origin_x, origin_y, _ = (
            self.layout.navigation_origin
        )

        local_origin_x, local_origin_y = (
            plot.world_to_local(

                origin_x,

                origin_y
            )
        )

        if not math.isclose(

            local_origin_x,

            0.0,

            abs_tol=1e-8
        ):

            raise ValueError(
                "Drive gateway is not aligned "
                "with the navigation origin."
            )

        connection_radius = (
            self.calculate_connection_radius()
        )

        # Local positive Y faces the navigation origin.
        # The pathway begins at the inward-facing plot edge.

        plot_edge = plot.half_depth

        plaza_edge = (

            local_origin_y

            - connection_radius
        )

        pathway_length = (

            plaza_edge

            - plot_edge
        )

        if pathway_length <= 0:

            raise ValueError(
                "Insufficient space between the "
                "drive plot and navigation plaza."
            )

        local_centre_y = (

            plot_edge

            + pathway_length / 2.0
        )

        centre_x, centre_y = (
            plot.local_to_world(

                0.0,

                local_centre_y
            )
        )

        pathway_width = self.calculate_pathway_width(
            plot
        )

        pathway = OrientedRectangle(

            position=(

                centre_x,

                centre_y,

                plot.position[2]
            ),

            width=pathway_width,

            depth=pathway_length,

            heading=plot.heading
        )

        return pathway


    def create_surfaces(self):

        if not self.layout.placements:

            return

        properties = self.visual_properties

        surface = GroundSurface(

            name="drive_hub_surfaces",

            z=self.infrastructure_properties.surface_z
        )

        for placement in self.layout.placements:

            surface.add_oriented_rectangle(

                rectangle=placement.reserved_plot,

                colour=properties.plot_surface_colour
            )

        for pathway in self.pathways:

            surface.add_oriented_rectangle(

                rectangle=pathway,

                colour=properties.pathway_surface_colour
            )

        self.surface_node = surface.create_node(
            self.node
        )


    def create_boundaries(self):

        if not self.layout.placements:

            return

        properties = self.visual_properties

        infrastructure = (
            self.infrastructure_properties
        )

        lines = LineSegs(
            "drive_hub_boundaries"
        )

        lines.setThickness(
            infrastructure.boundary_thickness
        )

        lines.setColor(
            *properties.plot_boundary_colour
        )

        for placement in self.layout.placements:

            self.draw_rectangle(

                lines=lines,

                rectangle=placement.reserved_plot
            )

        lines.setColor(
            *properties.pathway_boundary_colour
        )

        for pathway in self.pathways:

            self.draw_pathway_edges(

                lines=lines,

                pathway=pathway
            )

        self.boundary_node = self.attach_lines(
            lines
        )


    def draw_rectangle(
        self,
        lines,
        rectangle
    ):

        corners = rectangle.corners

        z = self.infrastructure_properties.marking_z

        first_x, first_y = corners[0]

        lines.moveTo(

            first_x,

            first_y,

            z
        )

        for x, y in corners[1:]:

            lines.drawTo(

                x,

                y,

                z
            )

        lines.drawTo(

            first_x,

            first_y,

            z
        )


    def draw_pathway_edges(
        self,
        lines,
        pathway
    ):

        properties = self.infrastructure_properties

        inset = min(

            properties.street_edge_inset,

            pathway.half_width / 2.0
        )

        edge_offset = (

            pathway.half_width

            - inset
        )

        for local_x in (

            -edge_offset,

            edge_offset
        ):

            self.draw_local_line(

                lines=lines,

                rectangle=pathway,

                start=(

                    local_x,

                    -pathway.half_depth
                ),

                end=(

                    local_x,

                    pathway.half_depth
                )
            )


    def create_centre_lines(self):

        if not self.pathways:

            return

        properties = self.infrastructure_properties

        lines = LineSegs(
            "drive_hub_centre_lines"
        )

        lines.setThickness(
            properties.centre_line_thickness
        )

        lines.setColor(
            *self.visual_properties.pathway_centre_colour
        )

        for pathway in self.pathways:

            self.draw_dashed_centre_line(

                lines=lines,

                pathway=pathway
            )

        self.centre_line_node = self.attach_lines(
            lines
        )


    def draw_dashed_centre_line(
        self,
        lines,
        pathway
    ):

        properties = self.infrastructure_properties

        current_y = -pathway.half_depth

        maximum_y = pathway.half_depth

        while current_y < maximum_y:

            end_y = min(

                current_y + properties.dash_length,

                maximum_y
            )

            self.draw_local_line(

                lines=lines,

                rectangle=pathway,

                start=(0.0, current_y),

                end=(0.0, end_y)
            )

            current_y = (

                end_y

                + properties.dash_gap
            )


    def draw_local_line(
        self,
        lines,
        rectangle,
        start,
        end
    ):

        z = self.infrastructure_properties.marking_z

        start_x, start_y = rectangle.local_to_world(
            *start
        )

        end_x, end_y = rectangle.local_to_world(
            *end
        )

        lines.moveTo(

            start_x,

            start_y,

            z
        )

        lines.drawTo(

            end_x,

            end_y,

            z
        )


    def attach_lines(
        self,
        lines
    ):

        node = self.node.attachNewNode(
            lines.create()
        )

        node.setLightOff()

        node.setDepthOffset(1)

        return node


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None

        self.surface_node = None

        self.boundary_node = None

        self.centre_line_node = None

        self.pathways = ()