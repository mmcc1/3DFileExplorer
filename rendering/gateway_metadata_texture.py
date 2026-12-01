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

from PIL import Image
from PIL import ImageDraw

from rendering.file_metadata_texture import FileMetadataTexture


class GatewayMetadataTexture(FileMetadataTexture):

    def __init__(
        self,
        metadata,
        visual_properties,
        text_brightness=0.85
    ):

        self.visual_properties = visual_properties

        super().__init__(
            metadata=metadata,
            colour=visual_properties.colour,
            surface_brightness=visual_properties.surface_brightness,
            text_brightness=text_brightness
        )


    def create_header_texture(self):

        width = 1024

        height = 256

        centre_x = width // 2

        maximum_width = width - 80

        image = Image.new(
            "RGB",
            (width, height),
            self.background_colour
        )

        draw = ImageDraw.Draw(
            image
        )

        self.draw_centred_text(
            draw,
            self.metadata.name,
            centre_x,
            85,
            96,
            maximum_width,
            bold=True
        )

        self.draw_separator(
            draw,
            width,
            155,
            margin=48
        )

        self.draw_centred_text(
            draw,
            self.metadata.type_label,
            centre_x,
            205,
            36,
            maximum_width
        )

        return self.create_texture(
            image,
            "gateway_metadata_header"
        )


    def create_top_texture(self):

        width = 1024

        height = 128

        centre_x = width // 2

        maximum_width = width - 80

        image = Image.new(
            "RGB",
            (width, height),
            self.background_colour
        )

        draw = ImageDraw.Draw(
            image
        )

        self.draw_centred_text(
            draw,
            self.metadata.name,
            centre_x,
            64,
            76,
            maximum_width,
            bold=True
        )

        return self.create_texture(
            image,
            "gateway_metadata_top"
        )