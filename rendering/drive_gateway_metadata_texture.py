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

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from rendering.gateway_metadata_texture import (
    GatewayMetadataTexture
)

from rendering.drive_signage_visual_properties import (
    DriveSignageVisualProperties
)


class DriveGatewayMetadataTexture(GatewayMetadataTexture):

    def __init__(
        self,
        metadata,
        visual_properties,
        text_brightness=0.85,
        signage_properties=None
    ):

        if not isinstance(
            metadata,
            DriveGatewayMetadata
        ):

            raise TypeError(
                "Expected drive gateway metadata."
            )

        if metadata.gateway_type != visual_properties.gateway_type:

            raise ValueError(
                "Gateway metadata and visual types do not match."
            )

        if signage_properties is None:

            signage_properties = (
                DriveSignageVisualProperties()
            )

        if not isinstance(
            signage_properties,
            DriveSignageVisualProperties
        ):

            raise TypeError(
                "Invalid drive signage visual properties."
            )

        self.signage_properties = signage_properties

        super().__init__(

            metadata=metadata,

            visual_properties=visual_properties,

            text_brightness=text_brightness
        )


    @property
    def drive_metadata(self):

        return self.metadata.drive_metadata


    @property
    def storage_information(self):

        return self.drive_metadata.storage_information


    @property
    def utilisation_percentage(self):

        information = self.storage_information

        if information is None:

            return None

        return information.caller_utilisation_percentage


    def get_drive_type_label(self):

        return (
            f"{self.drive_metadata.type_label} DRIVE"
        )


    def get_filesystem_label(self):

        information = self.drive_metadata.volume_information

        if information is None:

            return "Unavailable"

        return information.filesystem_name


    def get_capacity_label(self):

        information = self.storage_information

        if information is None:

            return "Capacity unavailable"

        return (
            f"{information.formatted_caller_capacity} "
            f"caller capacity"
        )


    def get_utilisation_label(self):

        percentage = self.utilisation_percentage

        if percentage is None:

            return "Utilisation unavailable"

        return f"{percentage:.1f}% utilised"


    def get_storage_fields(self):

        information = self.storage_information

        if information is None:

            return (

                ("CALLER CAPACITY", "Unavailable"),

                ("CALLER USED", "Unavailable"),

                ("CALLER FREE", "Unavailable"),

                ("VOLUME FREE", "Unavailable")
            )

        used_size = (
            information.formatted_caller_used_size
        )

        if used_size is None:

            used_size = "Unavailable"

        fields = (

            (
                "CALLER CAPACITY",
                information.formatted_caller_capacity
            ),

            (
                "CALLER USED",
                used_size
            ),

            (
                "CALLER FREE",
                information.formatted_caller_free_size
            ),

            (
                "VOLUME FREE",
                information.formatted_volume_free_size
            )
        )

        return fields


    def draw_utilisation_bar(
        self,
        draw,
        x,
        y,
        width,
        height
    ):

        percentage = self.utilisation_percentage

        if percentage is None:

            return

        properties = self.signage_properties

        draw.rectangle(

            (
                x,
                y,
                x + width - 1,
                y + height - 1
            ),

            fill=properties.utilisation_background_colour
        )

        filled_width = round(

            width

            * percentage

            / 100.0
        )

        if filled_width == 0:

            return

        colour = properties.get_utilisation_colour(
            percentage
        )

        draw.rectangle(

            (
                x,
                y,
                x + filled_width - 1,
                y + height - 1
            ),

            fill=colour
        )


    def draw_storage_field(
        self,
        draw,
        label,
        value,
        centre_x,
        maximum_width
    ):

        self.draw_centred_text(

            draw,

            label,

            centre_x,

            62,

            20,

            maximum_width
        )

        self.draw_centred_text(

            draw,

            value,

            centre_x,

            88,

            30,

            maximum_width,

            bold=True
        )


    def create_header_image(self):

        width = 1024

        height = 256

        centre_x = width // 2

        maximum_width = width - 96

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

            self.get_drive_type_label(),

            centre_x,

            28,

            30,

            maximum_width
        )

        self.draw_centred_text(

            draw,

            self.metadata.name,

            centre_x,

            85,

            76,

            maximum_width,

            bold=True
        )

        self.draw_separator(

            draw,

            width,

            132,

            margin=48
        )

        filesystem_label = (
            self.get_filesystem_label()
        )

        self.draw_centred_text(

            draw,

            f"Filesystem: {filesystem_label}",

            256,

            165,

            32,

            448
        )

        self.draw_centred_text(

            draw,

            self.get_capacity_label(),

            768,

            165,

            32,

            448
        )

        if self.utilisation_percentage is None:

            self.draw_centred_text(

                draw,

                self.get_utilisation_label(),

                centre_x,

                218,

                30,

                maximum_width
            )

        else:

            self.draw_utilisation_bar(

                draw=draw,

                x=48,

                y=205,

                width=600,

                height=24
            )

            self.draw_centred_text(

                draw,

                self.get_utilisation_label(),

                816,

                217,

                30,

                288
            )

        return image


    def create_top_image(self):

        width = 1024

        height = 128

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

            256,

            22,

            36,

            464,

            bold=True
        )

        filesystem_label = (
            self.get_filesystem_label()
        )

        drive_description = (

            f"{self.drive_metadata.type_label}"

            f" | {filesystem_label}"
        )

        self.draw_centred_text(

            draw,

            drive_description,

            768,

            22,

            26,

            464
        )

        self.draw_separator(

            draw,

            width,

            44,

            margin=24
        )

        fields = self.get_storage_fields()

        for index, field in enumerate(fields):

            label, value = field

            centre_x = (

                128

                + index * 256
            )

            self.draw_storage_field(

                draw=draw,

                label=label,

                value=value,

                centre_x=centre_x,

                maximum_width=232
            )

        self.draw_utilisation_bar(

            draw=draw,

            x=24,

            y=111,

            width=976,

            height=8
        )

        return image


    def create_header_texture(self):

        image = self.create_header_image()

        return self.create_texture(

            image,

            "drive_gateway_metadata_header"
        )


    def create_top_texture(self):

        image = self.create_top_image()

        return self.create_texture(

            image,

            "drive_gateway_metadata_top"
        )