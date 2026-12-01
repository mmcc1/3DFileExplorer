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

from layout.city_layout import CityLayout

from layout.city_street import CityStreet

from layout.environment_bounds import EnvironmentBounds

from layout.positioned_city_block import PositionedCityBlock

from layout.street_orientation import StreetOrientation


class CityLayoutEngine:

    def __init__(
        self,
        layout_properties,
        block_packer
    ):

        if block_packer.layout_properties != layout_properties:

            raise ValueError(
                "Block packer and layout engine properties "
                "must match."
            )

        self.layout_properties = layout_properties

        self.block_packer = block_packer


    def create_layout(
        self,
        files
    ):

        blocks = self.block_packer.pack(
            files
        )

        positioned_blocks = self.position_blocks(
            blocks
        )

        ring_count = self.calculate_ring_count(
            positioned_blocks
        )

        bounds = self.calculate_environment_bounds(
            ring_count
        )

        streets = self.create_streets(
            ring_count,
            bounds
        )

        layout = CityLayout(
            blocks=positioned_blocks,
            streets=streets,
            bounds=bounds,
            ring_count=ring_count
        )

        return layout


    def generate_grid_coordinates(self):

        ring = 1

        while True:

            for offset in range(1, ring):

                coordinates = (

                    (ring, offset),

                    (offset, ring),

                    (-offset, ring),

                    (-ring, offset),

                    (-ring, -offset),

                    (-offset, -ring),

                    (offset, -ring),

                    (ring, -offset)
                )

                for coordinate in coordinates:

                    yield coordinate

            corners = (

                (ring, ring),

                (-ring, ring),

                (-ring, -ring),

                (ring, -ring)
            )

            for coordinate in corners:

                yield coordinate

            ring += 1


    def position_blocks(
        self,
        blocks
    ):

        coordinates = (
            self.generate_grid_coordinates()
        )

        positioned_blocks = []

        for block in blocks:

            grid_x, grid_y = next(
                coordinates
            )

            position = self.grid_to_world(
                grid_x,
                grid_y
            )

            positioned_block = PositionedCityBlock(
                block=block,
                grid_x=grid_x,
                grid_y=grid_y,
                position=position
            )

            positioned_blocks.append(
                positioned_block
            )

        return tuple(
            positioned_blocks
        )


    def grid_to_world(
        self,
        grid_x,
        grid_y
    ):

        if grid_x == 0 or grid_y == 0:

            raise ValueError(
                "City blocks cannot occupy central street axes."
            )

        properties = self.layout_properties

        x = self.calculate_axis_position(
            grid_x,
            properties.block_pitch_x
        )

        y = self.calculate_axis_position(
            grid_y,
            properties.block_pitch_y
        )

        return (
            x,
            y,
            0.0
        )


    def calculate_axis_position(
        self,
        coordinate,
        pitch
    ):

        direction = (
            1
            if coordinate > 0
            else -1
        )

        distance = (
            abs(coordinate)
            - 0.5
        )

        position = (
            direction
            * distance
            * pitch
        )

        return position


    def calculate_ring_count(
        self,
        blocks
    ):

        if not blocks:

            return 0

        ring_count = max(
            max(
                abs(block.grid_x),
                abs(block.grid_y)
            )
            for block in blocks
        )

        return ring_count


    def calculate_environment_bounds(
        self,
        ring_count
    ):

        properties = self.layout_properties

        half_street_width = (
            properties.street_width / 2
        )

        half_width = (
            ring_count
            * properties.block_pitch_x
            + half_street_width
        )

        half_depth = (
            ring_count
            * properties.block_pitch_y
            + half_street_width
        )

        bounds = EnvironmentBounds(
            minimum_x=-half_width,
            maximum_x=half_width,
            minimum_y=-half_depth,
            maximum_y=half_depth
        )

        return bounds


    def create_streets(
        self,
        ring_count,
        environment_bounds
    ):

        streets = []

        for street_index in range(
            -ring_count,
            ring_count + 1
        ):

            north_south_street = (
                self.create_north_south_street(
                    street_index,
                    environment_bounds
                )
            )

            east_west_street = (
                self.create_east_west_street(
                    street_index,
                    environment_bounds
                )
            )

            streets.append(
                north_south_street
            )

            streets.append(
                east_west_street
            )

        return tuple(
            streets
        )


    def create_north_south_street(
        self,
        street_index,
        environment_bounds
    ):

        properties = self.layout_properties

        centre_x = (
            street_index
            * properties.block_pitch_x
        )

        half_width = (
            properties.street_width / 2
        )

        bounds = EnvironmentBounds(
            minimum_x=centre_x - half_width,
            maximum_x=centre_x + half_width,
            minimum_y=environment_bounds.minimum_y,
            maximum_y=environment_bounds.maximum_y
        )

        street = CityStreet(
            street_index=street_index,
            orientation=StreetOrientation.NORTH_SOUTH,
            bounds=bounds
        )

        return street


    def create_east_west_street(
        self,
        street_index,
        environment_bounds
    ):

        properties = self.layout_properties

        centre_y = (
            street_index
            * properties.block_pitch_y
        )

        half_width = (
            properties.street_width / 2
        )

        bounds = EnvironmentBounds(
            minimum_x=environment_bounds.minimum_x,
            maximum_x=environment_bounds.maximum_x,
            minimum_y=centre_y - half_width,
            maximum_y=centre_y + half_width
        )

        street = CityStreet(
            street_index=street_index,
            orientation=StreetOrientation.EAST_WEST,
            bounds=bounds
        )

        return street