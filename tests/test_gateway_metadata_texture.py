import unittest

from unittest.mock import patch

from panda3d.core import Texture

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.gateway_metadata_texture import (
    GatewayMetadataTexture
)


class GatewayMetadataTextureTests(unittest.TestCase):

    def create_generator(
        self,
        gateway_type=GatewayType.DRIVE_HUB
    ):

        if gateway_type == GatewayType.DRIVE_HUB:

            name = "Drive Hub"

            destination_path = None

        else:

            name = "C:"

            destination_path = "C:\\"

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination_path,

            gateway_type=gateway_type
        )

        properties = GatewayVisualProperties(
            gateway_type=gateway_type
        )

        generator = GatewayMetadataTexture(

            metadata=metadata,

            visual_properties=properties
        )

        return generator


    def test_metadata_retained(self):

        generator = self.create_generator()

        self.assertEqual(

            generator.metadata.name,

            "Drive Hub"
        )

        self.assertIsNone(
            generator.metadata.destination_path
        )


    def test_visual_properties_retained(self):

        generator = self.create_generator()

        self.assertIs(

            generator.visual_properties.gateway_type,

            GatewayType.DRIVE_HUB
        )


    def test_header_texture_created(self):

        generator = self.create_generator()

        texture = generator.create_header_texture()

        self.assertIsInstance(
            texture,
            Texture
        )


    def test_header_texture_dimensions(self):

        generator = self.create_generator()

        texture = generator.create_header_texture()

        self.assertEqual(
            texture.getXSize(),
            1024
        )

        self.assertEqual(
            texture.getYSize(),
            256
        )


    def test_top_texture_created(self):

        generator = self.create_generator()

        texture = generator.create_top_texture()

        self.assertIsInstance(
            texture,
            Texture
        )


    def test_top_texture_dimensions(self):

        generator = self.create_generator()

        texture = generator.create_top_texture()

        self.assertEqual(
            texture.getXSize(),
            1024
        )

        self.assertEqual(
            texture.getYSize(),
            128
        )


    def test_header_texture_contains_gateway_name(self):

        generator = self.create_generator()

        with patch.object(

            generator,

            "draw_centred_text",

            wraps=generator.draw_centred_text

        ) as draw_text:

            generator.create_header_texture()

        labels = [

            call.args[1]

            for call in draw_text.call_args_list
        ]

        self.assertIn(

            "Drive Hub",

            labels
        )


    def test_header_texture_contains_gateway_type(self):

        generator = self.create_generator()

        with patch.object(

            generator,

            "draw_centred_text",

            wraps=generator.draw_centred_text

        ) as draw_text:

            generator.create_header_texture()

        labels = [

            call.args[1]

            for call in draw_text.call_args_list
        ]

        self.assertIn(

            "DRIVE HUB",

            labels
        )


    def test_top_texture_contains_gateway_name(self):

        generator = self.create_generator()

        with patch.object(

            generator,

            "draw_centred_text",

            wraps=generator.draw_centred_text

        ) as draw_text:

            generator.create_top_texture()

        labels = [

            call.args[1]

            for call in draw_text.call_args_list
        ]

        self.assertEqual(

            labels,

            ["Drive Hub"]
        )


    def test_all_gateway_types_support_header_textures(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                generator = self.create_generator(
                    gateway_type=gateway_type
                )

                texture = (
                    generator.create_header_texture()
                )

                self.assertIsInstance(
                    texture,
                    Texture
                )

                self.assertTrue(
                    texture.hasRamImage()
                )


    def test_all_gateway_types_support_top_textures(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                generator = self.create_generator(
                    gateway_type=gateway_type
                )

                texture = (
                    generator.create_top_texture()
                )

                self.assertIsInstance(
                    texture,
                    Texture
                )

                self.assertTrue(
                    texture.hasRamImage()
                )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )