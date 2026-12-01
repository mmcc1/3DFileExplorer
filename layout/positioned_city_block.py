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

from layout.city_block import CityBlock

from layout.environment_bounds import EnvironmentBounds

from layout.file_placement import FilePlacement


@dataclass(frozen=True)
class PositionedCityBlock:

    block: CityBlock

    grid_x: int

    grid_y: int

    position: tuple[float, float, float]


    @property
    def block_index(self):

        return self.block.block_index


    @property
    def file_count(self):

        return self.block.file_count


    @property
    def bounds(self):

        x, y, z = self.position

        half_width = (
            self.block.width / 2
        )

        half_depth = (
            self.block.depth / 2
        )

        bounds = EnvironmentBounds(
            minimum_x=x - half_width,
            maximum_x=x + half_width,
            minimum_y=y - half_depth,
            maximum_y=y + half_depth
        )

        return bounds


    def get_world_file_placements(self):

        block_x, block_y, block_z = (
            self.position
        )

        placements = []

        for local_placement in self.block.files:

            local_x, local_y, local_z = (
                local_placement.position
            )

            world_position = (

                block_x + local_x,

                block_y + local_y,

                block_z + local_z
            )

            world_placement = FilePlacement(
                metadata=local_placement.metadata,
                visual_properties=local_placement.visual_properties,
                position=world_position
            )

            placements.append(
                world_placement
            )

        return tuple(
            placements
        )