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

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_district import GatewayDistrict

from layout.gateway_placement import GatewayPlacement

from models.gateway_type import GatewayType

from layout.rotated_rectangle_bounds import (
    RotatedRectangleBounds
)

from layout.oriented_rectangle import OrientedRectangle


class GatewayDistrictPlanner:

    def __init__(
        self,
        layout_properties
    ):

        self.layout_properties = layout_properties


    def create_district(
        self,
        city_bounds,
        gateway_items
    ):

        gateway_items = tuple(
            gateway_items
        )

        if not gateway_items:

            return None

        return_item, destination_items = (
            self.partition_gateways(
                gateway_items
            )
        )

        plot_width, plot_depth = (
            self.calculate_plot_dimensions(
                gateway_items
            )
        )

        properties = self.layout_properties

        row_count = math.ceil(
            len(destination_items)
            / properties.gateways_per_row
        )

        district_width = self.calculate_district_width(
            plot_width,
            bool(destination_items)
        )

        district_depth = self.calculate_district_depth(
            plot_depth,
            row_count,
            return_item is not None
        )

        district_maximum_y = (
            city_bounds.minimum_y
            - properties.city_separation
        )

        district_minimum_y = (
            district_maximum_y
            - district_depth
        )

        district_bounds = EnvironmentBounds(
            minimum_x=-district_width / 2,
            maximum_x=district_width / 2,
            minimum_y=district_minimum_y,
            maximum_y=district_maximum_y
        )

        corridor_bounds = self.create_corridor_bounds(
            district_bounds
        )

        connecting_street_bounds = (
            self.create_connecting_street_bounds(
                city_bounds,
                district_bounds
            )
        )

        placements = []

        cursor_y = (
            district_maximum_y
            - properties.perimeter_padding
        )

        if return_item is not None:

            return_position = (

                0.0,

                cursor_y - plot_depth / 2,

                0.0
            )

            return_placement = self.create_placement(
                item=return_item,
                position=return_position,
                plot_width=plot_width,
                plot_depth=plot_depth
            )

            placements.append(
                return_placement
            )

            cursor_y -= plot_depth

            if destination_items:

                cursor_y -= properties.plot_spacing

        destination_placements = (
            self.place_destination_gateways(
                items=destination_items,
                starting_y=cursor_y,
                plot_width=plot_width,
                plot_depth=plot_depth
            )
        )

        placements.extend(
            destination_placements
        )

        district = GatewayDistrict(
            placements=tuple(placements),
            bounds=district_bounds,
            corridor_bounds=corridor_bounds,
            connecting_street_bounds=connecting_street_bounds,
            row_count=row_count
        )

        return district


    def partition_gateways(
        self,
        items
    ):

        return_item = None

        destination_items = []

        return_gateway_types = (

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE_HUB
        )

        for item in items:

            gateway_type = (
                item.visual_properties.gateway_type
            )

            if gateway_type in return_gateway_types:

                if return_item is not None:

                    raise ValueError(
                        "Only one return gateway is permitted."
                    )

                return_item = item

            else:

                destination_items.append(
                    item
                )

        destination_items.sort(
            key=lambda item: (
                item.metadata.name.casefold(),
                item.metadata.name,
                str(item.metadata.destination_path)
            )
        )

        return (
            return_item,
            tuple(destination_items)
        )


    def calculate_plot_dimensions(
        self,
        items
    ):

        maximum_width = max(

            item.visual_properties.width

            for item in items
        )

        maximum_depth = max(

            item.visual_properties.depth

            for item in items
        )

        properties = self.layout_properties

        plot_width = properties.calculate_plot_width(
            maximum_width
        )

        plot_depth = properties.calculate_plot_depth(
            maximum_depth
        )

        return (
            plot_width,
            plot_depth
        )


    def calculate_district_width(
        self,
        plot_width,
        has_destinations
    ):

        properties = self.layout_properties

        if not has_destinations:

            inner_width = max(
                plot_width,
                properties.corridor_width
            )

        else:

            side_width = (

                properties.columns_per_side
                * plot_width

                +

                (properties.columns_per_side - 1)
                * properties.plot_spacing
            )

            inner_width = (

                properties.corridor_width

                +

                side_width * 2
            )

        district_width = (
            inner_width
            + properties.perimeter_padding * 2
        )

        return district_width


    def calculate_district_depth(
        self,
        plot_depth,
        row_count,
        has_parent
    ):

        properties = self.layout_properties

        total_rows = row_count

        if has_parent:

            total_rows += 1

        rows_depth = (
            total_rows
            * plot_depth
        )

        spacing_depth = (
            max(0, total_rows - 1)
            * properties.plot_spacing
        )

        district_depth = (

            rows_depth

            +

            spacing_depth

            +

            properties.perimeter_padding * 2
        )

        return district_depth


    def create_corridor_bounds(
        self,
        district_bounds
    ):

        half_width = (
            self.layout_properties.corridor_width / 2
        )

        bounds = EnvironmentBounds(
            minimum_x=-half_width,
            maximum_x=half_width,
            minimum_y=district_bounds.minimum_y,
            maximum_y=district_bounds.maximum_y
        )

        return bounds


    def create_connecting_street_bounds(
        self,
        city_bounds,
        district_bounds
    ):

        half_width = (
            self.layout_properties.corridor_width / 2
        )

        bounds = EnvironmentBounds(
            minimum_x=-half_width,
            maximum_x=half_width,
            minimum_y=district_bounds.maximum_y,
            maximum_y=city_bounds.minimum_y
        )

        return bounds


    def place_destination_gateways(
        self,
        items,
        starting_y,
        plot_width,
        plot_depth
    ):

        properties = self.layout_properties

        placements = []

        horizontal_pitch = (
            plot_width
            + properties.plot_spacing
        )

        vertical_pitch = (
            plot_depth
            + properties.plot_spacing
        )

        for index, item in enumerate(items):

            row_index = (
                index
                // properties.gateways_per_row
            )

            position_in_row = (
                index
                % properties.gateways_per_row
            )

            column_index = (
                position_in_row
                // 2
            )

            direction = (
                1
                if position_in_row % 2 == 0
                else -1
            )

            distance_x = (

                properties.corridor_width / 2

                +

                plot_width / 2

                +

                column_index * horizontal_pitch
            )

            x = (
                direction
                * distance_x
            )

            y = (

                starting_y

                -

                plot_depth / 2

                -

                row_index * vertical_pitch
            )

            position = (
                x,
                y,
                0.0
            )

            placement = self.create_placement(
                item=item,
                position=position,
                plot_width=plot_width,
                plot_depth=plot_depth
            )

            placements.append(
                placement
            )

        return tuple(
            placements
        )


    def create_placement(
        self,
        item,
        position,
        plot_width,
        plot_depth,
        heading=0.0
    ):

        reserved_plot = OrientedRectangle(

            position=position,

            width=plot_width,

            depth=plot_depth,

            heading=heading
        )

        placement = GatewayPlacement(

            metadata=item.metadata,

            visual_properties=item.visual_properties,

            position=position,

            heading=heading,

            reserved_bounds=reserved_plot.bounds,

            reserved_plot=reserved_plot
        )

        return placement