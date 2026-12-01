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

from pathlib import Path

from spatial.file_visual_properties import FileVisualProperties


class FileVisualResolver:

    def __init__(
        self,
        size_scaler,
        type_palette
    ):

        self.size_scaler = size_scaler

        self.type_palette = type_palette


    def resolve(
        self,
        metadata
    ):

        width, depth, height = (
            self.size_scaler.calculate_dimensions(
                metadata.size_bytes
            )
        )

        extension = Path(
            metadata.name
        ).suffix

        colour = self.type_palette.get_colour(
            extension
        )

        visual_properties = FileVisualProperties(
            width=width,
            depth=depth,
            height=height,
            colour=colour
        )

        return visual_properties