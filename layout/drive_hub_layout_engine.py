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

from layout.drive_hub_layout import DriveHubLayout

from layout.drive_hub_layout_properties import (
    DriveHubLayoutProperties
)

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_layout_item import GatewayLayoutItem

from layout.gateway_placement import GatewayPlacement

from layout.oriented_rectangle import OrientedRectangle

from models.gateway_type import GatewayType


class DriveHubLayoutEngine:

    def __init__(
        self,
        layout_properties=None
    ):

        if layout_properties is None:

            layout_properties = (
                DriveHubLayoutProperties()
            )

        if not isinstance(
            layout_properties,
            DriveHubLayoutProperties
        ):

            raise TypeError(
                "Invalid drive hub layout properties."
            )

        self.layout_properties = layout_properties


    def create_layout(
        self,
        gateway_items
    ):

        items = self.prepare_gateway_items(
            gateway_items
        )

        properties = self.layout_properties

        if not items:

            bounds = self.calculate_environment_bounds(
                placements=()
            )

            layout = DriveHubLayout(

                placements=(),

                bounds=bounds,

                plaza_radius=properties.plaza_radius,

                ring_radius=0.0
            )

            return layout

        maximum_plot_radius = (
            self.calculate_maximum_plot_radius(
                items
            )
        )

        ring_radius = self.calculate_ring_radius(

            gateway_count=len(items),

            maximum_plot_radius=maximum_plot_radius
        )

        placements = self.create_placements(

            items=items,

            ring_radius=ring_radius
        )

        bounds = self.calculate_environment_bounds(
            placements=placements
        )

        layout = DriveHubLayout(

            placements=placements,

            bounds=bounds,

            plaza_radius=properties.plaza_radius,

            ring_radius=ring_radius
        )

        return layout


    def prepare_gateway_items(
        self,
        gateway_items
    ):

        items = tuple(
            gateway_items
        )

        destinations = set()

        for item in items:

            if not isinstance(
                item,
                GatewayLayoutItem
            ):

                raise TypeError(
                    "Invalid drive gateway layout item."
                )

            if (
                item.metadata.gateway_type
                != GatewayType.DRIVE
            ):

                raise ValueError(
                    "Only drive gateway metadata "
                    "is permitted in the drive hub."
                )

            if (
                item.visual_properties.gateway_type
                != GatewayType.DRIVE
            ):

                raise ValueError(
                    "Only drive gateway visual properties "
                    "are permitted in the drive hub."
                )

            destination = (
                item.metadata.destination_path.casefold()
            )

            if destination in destinations:

                raise ValueError(
                    f"Duplicate drive gateway destination: "
                    f"{item.metadata.destination_path}"
                )

            destinations.add(
                destination
            )

        if len(items) > 26:

            raise ValueError(
                "The drive hub supports a maximum "
                "of 26 logical drives."
            )

        # Sort by destination rather than display name,
        # as volume labels may change independently of
        # their assigned drive letters.

        items = tuple(

            sorted(

                items,

                key=self.gateway_sort_key
            )
        )

        return items


    @staticmethod
    def gateway_sort_key(
        item
    ):

        return (

            item.metadata.destination_path.casefold(),

            item.metadata.destination_path,

            item.metadata.name.casefold(),

            item.metadata.name
        )


    def calculate_maximum_plot_radius(
        self,
        items
    ):

        properties = self.layout_properties

        maximum_radius = 0.0

        for item in items:

            visual_properties = (
                item.visual_properties
            )

            radius = properties.calculate_plot_radius(

                gateway_width=visual_properties.width,

                gateway_depth=visual_properties.depth
            )

            maximum_radius = max(

                maximum_radius,

                radius
            )

        return maximum_radius


    def calculate_ring_radius(
        self,
        gateway_count,
        maximum_plot_radius
    ):

        if (
            type(gateway_count) is not int
            or not 0 <= gateway_count <= 26
        ):

            raise ValueError(
                "Invalid drive gateway count."
            )

        if not math.isfinite(
            maximum_plot_radius
        ) or maximum_plot_radius < 0:

            raise ValueError(
                "Invalid maximum plot radius."
            )

        if gateway_count == 0:

            return 0.0

        if maximum_plot_radius <= 0:

            raise ValueError(
                "A populated drive hub requires "
                "a positive plot radius."
            )

        properties = self.layout_properties

        plaza_radius_requirement = (

            properties.plaza_radius

            + properties.plaza_clearance

            + maximum_plot_radius
        )

        if gateway_count == 1:

            return plaza_radius_requirement

        minimum_centre_separation = (

            maximum_plot_radius * 2

            + properties.plot_spacing
        )

        half_angle = (

            math.pi

            / gateway_count
        )

        separation_radius_requirement = (

            minimum_centre_separation

            / (2 * math.sin(half_angle))
        )

        ring_radius = max(

            plaza_radius_requirement,

            separation_radius_requirement
        )

        return ring_radius


    def create_placements(
        self,
        items,
        ring_radius
    ):

        if not items:

            return ()

        properties = self.layout_properties

        angular_spacing = (
            360.0 / len(items)
        )

        placements = []

        for index, item in enumerate(items):

            angle = (

                properties.starting_angle

                + index * angular_spacing
            )

            placement = self.create_placement(

                item=item,

                angle=angle,

                ring_radius=ring_radius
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
        angle,
        ring_radius
    ):

        properties = self.layout_properties

        visual_properties = (
            item.visual_properties
        )

        position = self.calculate_position(

            angle=angle,

            ring_radius=ring_radius
        )

        heading = (

            (180.0 - angle)

            % 360.0
        )

        plot_width = properties.calculate_plot_width(
            visual_properties.width
        )

        plot_depth = properties.calculate_plot_depth(
            visual_properties.depth
        )

        reserved_plot = OrientedRectangle(

            position=position,

            width=plot_width,

            depth=plot_depth,

            heading=heading
        )

        placement = GatewayPlacement(

            metadata=item.metadata,

            visual_properties=visual_properties,

            position=position,

            heading=heading,

            reserved_bounds=reserved_plot.bounds,

            reserved_plot=reserved_plot
        )

        return placement


    @staticmethod
    def calculate_position(
        angle,
        ring_radius
    ):

        angle = (
            angle % 360.0
        )

        # Preserve exact coordinates for cardinal
        # positions where no trigonometry is required.

        if angle == 0.0:

            return (
                0.0,
                ring_radius,
                0.0
            )

        if angle == 90.0:

            return (
                ring_radius,
                0.0,
                0.0
            )

        if angle == 180.0:

            return (
                0.0,
                -ring_radius,
                0.0
            )

        if angle == 270.0:

            return (
                -ring_radius,
                0.0,
                0.0
            )

        radians = math.radians(
            angle
        )

        x = (

            ring_radius

            * math.sin(radians)
        )

        y = (

            ring_radius

            * math.cos(radians)
        )

        return (
            x,
            y,
            0.0
        )


    def calculate_environment_bounds(
        self,
        placements
    ):

        properties = self.layout_properties

        extent = properties.plaza_radius

        for placement in placements:

            reserved = placement.reserved_bounds

            extent = max(

                extent,

                abs(reserved.minimum_x),

                abs(reserved.maximum_x),

                abs(reserved.minimum_y),

                abs(reserved.maximum_y)
            )

        extent += properties.perimeter_padding

        bounds = EnvironmentBounds(

            minimum_x=-extent,

            maximum_x=extent,

            minimum_y=-extent,

            maximum_y=extent
        )

        return bounds