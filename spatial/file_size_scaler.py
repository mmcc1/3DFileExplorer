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


class FileSizeScaler:

    def __init__(
        self,
        minimum_width=1.5,
        maximum_width=10.0,
        growth_factor=0.75,
        reference_size_bytes=1024,
        height_ratio=2.0
    ):

        if minimum_width <= 0:

            raise ValueError(
                "Minimum width must be positive."
            )

        if maximum_width < minimum_width:

            raise ValueError(
                "Maximum width cannot be less than minimum width."
            )

        if growth_factor <= 0:

            raise ValueError(
                "Growth factor must be positive."
            )

        if reference_size_bytes <= 0:

            raise ValueError(
                "Reference file size must be positive."
            )

        if height_ratio <= 0:

            raise ValueError(
                "Height ratio must be positive."
            )

        self.minimum_width = minimum_width

        self.maximum_width = maximum_width

        self.growth_factor = growth_factor

        self.reference_size_bytes = reference_size_bytes

        self.height_ratio = height_ratio


    def calculate_width(
        self,
        size_bytes
    ):

        if size_bytes < 0:

            raise ValueError(
                "File size cannot be negative."
            )

        normalised_size = (
            size_bytes / self.reference_size_bytes
        )

        logarithmic_size = math.log10(
            1 + normalised_size
        )

        width = (
            self.minimum_width
            + logarithmic_size * self.growth_factor
        )

        width = min(
            width,
            self.maximum_width
        )

        return width


    def calculate_dimensions(
        self,
        size_bytes
    ):

        width = self.calculate_width(
            size_bytes
        )

        depth = width

        height = (
            width * self.height_ratio
        )

        return (
            width,
            depth,
            height
        )