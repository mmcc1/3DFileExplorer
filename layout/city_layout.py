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

from layout.city_street import CityStreet

from layout.environment_bounds import EnvironmentBounds

from layout.positioned_city_block import PositionedCityBlock


@dataclass(frozen=True)
class CityLayout:

    blocks: tuple[PositionedCityBlock, ...]

    streets: tuple[CityStreet, ...]

    bounds: EnvironmentBounds

    ring_count: int

    navigation_origin: tuple[float, float, float] = (
        0.0,
        0.0,
        0.0
    )


    @property
    def block_count(self):

        return len(
            self.blocks
        )


    @property
    def street_count(self):

        return len(
            self.streets
        )


    @property
    def file_count(self):

        count = sum(
            block.file_count
            for block in self.blocks
        )

        return count


    @property
    def block_capacity(self):

        return (
            4
            * self.ring_count ** 2
        )


    @property
    def available_block_count(self):

        return (
            self.block_capacity
            - self.block_count
        )


    @property
    def width(self):

        return self.bounds.width


    @property
    def depth(self):

        return self.bounds.depth


    def get_world_file_placements(self):

        placements = []

        for block in self.blocks:

            block_placements = (
                block.get_world_file_placements()
            )

            placements.extend(
                block_placements
            )

        return tuple(
            placements
        )