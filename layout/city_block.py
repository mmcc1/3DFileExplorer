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

from layout.file_placement import FilePlacement


@dataclass(frozen=True)
class CityBlock:

    block_index: int

    width: float

    depth: float

    files: tuple[FilePlacement, ...]


    @property
    def file_count(self):

        return len(
            self.files
        )


    @property
    def area(self):

        return (
            self.width
            * self.depth
        )


    @property
    def occupied_area(self):

        area = sum(
            placement.footprint
            for placement in self.files
        )

        return area


    @property
    def occupancy(self):

        return (
            self.occupied_area
            / self.area
        )