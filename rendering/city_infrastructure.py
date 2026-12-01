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
from layout.street_orientation import StreetOrientation

from rendering.ground_surface import GroundSurface


class CityInfrastructure:

    def __init__(
        self,
        parent,
        city_layout,
        visual_properties
    ):

        self.parent = parent

        self.city_layout = city_layout

        self.visual_properties = visual_properties

        self.node = None

        self.create()


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "city_infrastructure"
        )

        try:

            self.create_block_surfaces()

            self.create_street_surfaces()

            self.create_block_boundaries()

            self.create_street_markings()

        except Exception:

            self.destroy()

            raise


    def create_block_surfaces(self):

        properties = self.visual_properties

        surfaces = GroundSurface(
            name="city_block_surfaces",
            z=properties.surface_z
        )

        for block in self.city_layout.blocks:

            surfaces.add_rectangle(
                bounds=block.bounds,
                colour=properties.block_surface_colour
            )

        if surfaces.triangle_count > 0:

            surfaces.create_node(
                self.node
            )


    def create_block_boundaries(self):

        properties = self.visual_properties

        lines = LineSegs(
            "city_block_boundaries"
        )

        lines.setThickness(
            properties.boundary_thickness
        )

        lines.setColor(
            *properties.block_boundary_colour
        )

        for block in self.city_layout.blocks:

            self.draw_rectangle(
                lines,
                block.bounds
            )

        if self.city_layout.blocks:

            self.attach_lines(
                lines
            )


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


    def get_perpendicular_streets(
        self,
        street
    ):

        streets = tuple(

            candidate

            for candidate in self.city_layout.streets

            if candidate.orientation != street.orientation
        )

        return streets


    def get_street_sections(
        self,
        street
    ):

        bounds = street.bounds

        north_south = (
            street.orientation
            == StreetOrientation.NORTH_SOUTH
        )

        if north_south:

            intervals = [
                (bounds.minimum_y, bounds.maximum_y)
            ]

        else:

            intervals = [
                (bounds.minimum_x, bounds.maximum_x)
            ]

        perpendicular_streets = (
            self.get_perpendicular_streets(
                street
            )
        )

        for candidate in perpendicular_streets:

            crossing = candidate.bounds

            if north_south:

                if (
                    crossing.maximum_x <= bounds.minimum_x
                    or crossing.minimum_x >= bounds.maximum_x
                ):

                    continue

                cut_start = crossing.minimum_y

                cut_end = crossing.maximum_y

            else:

                if (
                    crossing.maximum_y <= bounds.minimum_y
                    or crossing.minimum_y >= bounds.maximum_y
                ):

                    continue

                cut_start = crossing.minimum_x

                cut_end = crossing.maximum_x

            intervals = self.subtract_interval(
                intervals,
                cut_start,
                cut_end
            )

        sections = []

        for start, end in intervals:

            if north_south:

                section = EnvironmentBounds(
                    minimum_x=bounds.minimum_x,
                    maximum_x=bounds.maximum_x,
                    minimum_y=start,
                    maximum_y=end
                )

            else:

                section = EnvironmentBounds(
                    minimum_x=start,
                    maximum_x=end,
                    minimum_y=bounds.minimum_y,
                    maximum_y=bounds.maximum_y
                )

            sections.append(
                section
            )

        return tuple(
            sections
        )


    def subtract_interval(
        self,
        intervals,
        cut_start,
        cut_end
    ):

        remaining = []

        for start, end in intervals:

            if cut_end <= start or cut_start >= end:

                remaining.append(
                    (start, end)
                )

                continue

            if cut_start > start:

                remaining.append(
                    (start, cut_start)
                )

            if cut_end < end:

                remaining.append(
                    (cut_end, end)
                )

        return remaining


    def create_street_surfaces(self):

        properties = self.visual_properties

        surfaces = GroundSurface(
            name="city_street_surfaces",
            z=properties.surface_z
        )

        for street in self.city_layout.streets:

            if (
                street.orientation
                == StreetOrientation.NORTH_SOUTH
            ):

                sections = (
                    street.bounds,
                )

            else:

                sections = self.get_street_sections(
                    street
                )

            for section in sections:

                surfaces.add_rectangle(
                    bounds=section,
                    colour=properties.street_surface_colour
                )

        if surfaces.triangle_count > 0:

            surfaces.create_node(
                self.node
            )


    def create_street_markings(self):

        properties = self.visual_properties

        boundaries = LineSegs(
            "city_street_boundaries"
        )

        boundaries.setThickness(
            properties.boundary_thickness
        )

        boundaries.setColor(
            *properties.street_boundary_colour
        )

        centre_lines = LineSegs(
            "city_street_centre_lines"
        )

        centre_lines.setThickness(
            properties.centre_line_thickness
        )

        centre_lines.setColor(
            *properties.street_centre_colour
        )

        for street in self.city_layout.streets:

            sections = self.get_street_sections(
                street
            )

            for section in sections:

                self.draw_street_section(
                    boundaries,
                    centre_lines,
                    section,
                    street.orientation
                )

        if self.city_layout.streets:

            self.attach_lines(
                boundaries
            )

            self.attach_lines(
                centre_lines
            )


    def draw_street_section(
        self,
        boundaries,
        centre_lines,
        bounds,
        orientation
    ):

        properties = self.visual_properties

        z = properties.marking_z

        centre_x, centre_y, _ = bounds.centre

        if orientation == StreetOrientation.NORTH_SOUTH:

            inset = min(
                properties.street_edge_inset,
                bounds.width / 4
            )

            left = bounds.minimum_x + inset

            right = bounds.maximum_x - inset

            for x in (left, right):

                boundaries.moveTo(
                    x,
                    bounds.minimum_y,
                    z
                )

                boundaries.drawTo(
                    x,
                    bounds.maximum_y,
                    z
                )

            self.draw_dashed_line(
                lines=centre_lines,
                start=bounds.minimum_y,
                end=bounds.maximum_y,
                fixed_coordinate=centre_x,
                orientation=orientation
            )

        else:

            inset = min(
                properties.street_edge_inset,
                bounds.depth / 4
            )

            bottom = bounds.minimum_y + inset

            top = bounds.maximum_y - inset

            for y in (bottom, top):

                boundaries.moveTo(
                    bounds.minimum_x,
                    y,
                    z
                )

                boundaries.drawTo(
                    bounds.maximum_x,
                    y,
                    z
                )

            self.draw_dashed_line(
                lines=centre_lines,
                start=bounds.minimum_x,
                end=bounds.maximum_x,
                fixed_coordinate=centre_y,
                orientation=orientation
            )


    def draw_dashed_line(
        self,
        lines,
        start,
        end,
        fixed_coordinate,
        orientation
    ):

        properties = self.visual_properties

        z = properties.marking_z

        cursor = start

        while cursor < end:

            dash_end = min(
                cursor + properties.dash_length,
                end
            )

            if orientation == StreetOrientation.NORTH_SOUTH:

                lines.moveTo(
                    fixed_coordinate,
                    cursor,
                    z
                )

                lines.drawTo(
                    fixed_coordinate,
                    dash_end,
                    z
                )

            else:

                lines.moveTo(
                    cursor,
                    fixed_coordinate,
                    z
                )

                lines.drawTo(
                    dash_end,
                    fixed_coordinate,
                    z
                )

            cursor += (

                properties.dash_length

                +

                properties.dash_gap
            )


    def attach_lines(
        self,
        lines
    ):

        geometry = lines.create()

        node = self.node.attachNewNode(
            geometry
        )

        node.setLightOff()

        node.setDepthOffset(1)

        return node


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None