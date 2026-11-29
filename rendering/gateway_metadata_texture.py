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