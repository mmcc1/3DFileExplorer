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

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

from panda3d.core import Texture
from panda3d.core import SamplerState


class FileMetadataTexture:

    def __init__(
        self,
        metadata,
        colour,
        surface_brightness=0.08,
        text_brightness=0.7,
        font_directory=r"C:\Windows\Fonts"
    ):

        self.metadata = metadata

        self.colour = colour

        self.surface_brightness = surface_brightness

        self.text_brightness = text_brightness

        self.font_directory = Path(
            font_directory
        )

        self.background_colour = self.get_rgb_colour(
            self.surface_brightness
        )

        self.text_colour = self.get_rgb_colour(
            self.text_brightness
        )

        self.separator_colour = self.get_rgb_colour(
            0.35
        )


    def get_rgb_colour(
        self,
        brightness
    ):

        red, green, blue, alpha = self.colour

        return (
            int(red * brightness * 255),
            int(green * brightness * 255),
            int(blue * brightness * 255)
        )


    def get_font(
        self,
        size,
        bold=False
    ):

        if bold:

            font_name = "arialbd.ttf"

        else:

            font_name = "arial.ttf"

        font_path = self.font_directory / font_name

        return ImageFont.truetype(
            str(font_path),
            size
        )


    def fit_text(
        self,
        draw,
        text,
        maximum_width,
        initial_size,
        minimum_size=16,
        bold=False
    ):

        for size in range(
            initial_size,
            minimum_size - 1,
            -1
        ):

            font = self.get_font(
                size,
                bold
            )

            text_width = draw.textlength(
                text,
                font=font
            )

            if text_width <= maximum_width:

                return text, font

        font = self.get_font(
            minimum_size,
            bold
        )

        shortened_text = text

        while shortened_text:

            candidate = shortened_text + "..."

            text_width = draw.textlength(
                candidate,
                font=font
            )

            if text_width <= maximum_width:

                return candidate, font

            shortened_text = shortened_text[:-1]

        return "...", font


    def draw_centred_text(
        self,
        draw,
        text,
        x,
        y,
        font_size,
        maximum_width,
        bold=False
    ):

        fitted_text, font = self.fit_text(
            draw=draw,
            text=text,
            maximum_width=maximum_width,
            initial_size=font_size,
            bold=bold
        )

        draw.text(
            (x, y),
            fitted_text,
            font=font,
            fill=self.text_colour,
            anchor="mm"
        )


    def draw_separator(
        self,
        draw,
        width,
        y,
        margin=32
    ):

        draw.line(
            (
                margin,
                y,
                width - margin,
                y
            ),
            fill=self.separator_colour,
            width=2
        )


    def create_vertical_texture(self):

        width = 512

        height = 1024

        centre_x = width // 2

        maximum_width = width - 64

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
            "FILE TYPE",
            centre_x,
            70,
            26,
            maximum_width
        )

        self.draw_centred_text(
            draw,
            self.metadata.extension,
            centre_x,
            180,
            112,
            maximum_width,
            bold=True
        )

        self.draw_separator(
            draw,
            width,
            280
        )

        self.draw_centred_text(
            draw,
            self.metadata.name,
            centre_x,
            360,
            44,
            maximum_width,
            bold=True
        )

        self.draw_centred_text(
            draw,
            self.metadata.formatted_size,
            centre_x,
            510,
            76,
            maximum_width,
            bold=True
        )

        self.draw_separator(
            draw,
            width,
            620
        )

        self.draw_centred_text(
            draw,
            "CREATED",
            centre_x,
            690,
            28,
            maximum_width
        )

        created_at = self.metadata.created_at.strftime(
            "%Y-%m-%d %H:%M"
        )

        self.draw_centred_text(
            draw,
            created_at,
            centre_x,
            755,
            38,
            maximum_width
        )

        self.draw_centred_text(
            draw,
            "MODIFIED",
            centre_x,
            850,
            28,
            maximum_width
        )

        modified_at = self.metadata.modified_at.strftime(
            "%Y-%m-%d %H:%M"
        )

        self.draw_centred_text(
            draw,
            modified_at,
            centre_x,
            915,
            38,
            maximum_width
        )

        return self.create_texture(
            image,
            "file_metadata_vertical"
        )


    def create_top_texture(self):

        width = 512

        height = 512

        centre_x = width // 2

        maximum_width = width - 64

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
            self.metadata.extension,
            centre_x,
            120,
            112,
            maximum_width,
            bold=True
        )

        self.draw_separator(
            draw,
            width,
            220
        )

        self.draw_centred_text(
            draw,
            self.metadata.name,
            centre_x,
            295,
            44,
            maximum_width,
            bold=True
        )

        self.draw_centred_text(
            draw,
            self.metadata.formatted_size,
            centre_x,
            410,
            76,
            maximum_width,
            bold=True
        )

        return self.create_texture(
            image,
            "file_metadata_top"
        )


    def create_texture(
        self,
        image,
        name
    ):

        # Pillow uses a top-left image origin, whereas
        # Panda3D texture coordinates use a bottom-left origin.

        image = image.transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )

        texture = Texture(
            name
        )

        texture.setup2dTexture(
            image.width,
            image.height,
            Texture.T_unsigned_byte,
            Texture.F_rgb8
        )

        texture.setRamImageAs(
            image.tobytes(),
            "RGB"
        )

        texture.generateRamMipmapImages()

        texture.setMinfilter(
            SamplerState.FT_linear_mipmap_linear
        )

        texture.setMagfilter(
            SamplerState.FT_linear
        )

        texture.setAnisotropicDegree(
            8
        )

        texture.setWrapU(
            SamplerState.WM_clamp
        )

        texture.setWrapV(
            SamplerState.WM_clamp
        )

        return texture