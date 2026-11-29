import unittest

from PIL import Image
from PIL import ImageDraw

from panda3d.core import Texture
from panda3d.core import SamplerState

from models.drive_metadata import DriveMetadata

from models.drive_type import DriveType

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.drive_gateway_metadata_texture import (
    DriveGatewayMetadataTexture
)

from rendering.drive_signage_visual_properties import (
    DriveSignageVisualProperties
)


class DriveGatewayMetadataTextureTests(unittest.TestCase):

    def setUp(self):

        self.volume_information = (
            DriveVolumeInformation(

                volume_label="Windows",

                filesystem_name="NTFS",

                serial_number=0x5290E747,

                maximum_component_length=255,

                filesystem_flags=0
            )
        )

        self.storage_information = (
            DriveStorageInformation(

                total_bytes=1024 ** 4,

                total_free_bytes=256 * 1024 ** 3,

                available_free_bytes=128 * 1024 ** 3
            )
        )

        self.visual_properties = GatewayVisualProperties(

            gateway_type=GatewayType.DRIVE
        )

        self.generator = self.create_generator()


    def create_generator(
        self,
        signage_properties=None,
        **overrides
    ):

        arguments = {

            "letter": "C",

            "drive_type": DriveType.FIXED,

            "volume_information": (
                self.volume_information
            ),

            "storage_information": (
                self.storage_information
            )
        }

        arguments.update(
            overrides
        )

        drive = DriveMetadata(
            **arguments
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        generator = DriveGatewayMetadataTexture(

            metadata=metadata,

            visual_properties=self.visual_properties,

            signage_properties=signage_properties
        )

        return generator


    def create_percentage_generator(
        self,
        percentage,
        signage_properties=None
    ):

        information = DriveStorageInformation(

            total_bytes=10000,

            total_free_bytes=10000,

            available_free_bytes=round(

                10000

                * (100.0 - percentage)

                / 100.0
            )
        )

        generator = self.create_generator(

            storage_information=information,

            signage_properties=signage_properties
        )

        return generator


    def create_bar_image(
        self,
        generator
    ):

        image = Image.new(

            "RGB",

            (120, 20),

            generator.background_colour
        )

        draw = ImageDraw.Draw(
            image
        )

        generator.draw_utilisation_bar(

            draw=draw,

            x=10,

            y=5,

            width=100,

            height=10
        )

        return image


    def test_default_signage_properties(self):

        self.assertIsInstance(

            self.generator.signage_properties,

            DriveSignageVisualProperties
        )


    def test_invalid_signage_properties(self):

        with self.assertRaises(TypeError):

            self.create_generator(
                signage_properties="invalid"
            )


    def test_generic_gateway_metadata_rejected(self):

        metadata = GatewayMetadata(

            name="C:",

            destination_path="C:\\",

            gateway_type=GatewayType.DRIVE
        )

        with self.assertRaises(TypeError):

            DriveGatewayMetadataTexture(

                metadata=metadata,

                visual_properties=self.visual_properties
            )


    def test_mismatched_gateway_visual_type(self):

        properties = GatewayVisualProperties(

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        with self.assertRaises(ValueError):

            DriveGatewayMetadataTexture(

                metadata=self.generator.metadata,

                visual_properties=properties
            )


    def test_drive_metadata_preserved(self):

        self.assertIs(

            self.generator.drive_metadata,

            self.generator.metadata.drive_metadata
        )


    def test_storage_information_preserved(self):

        self.assertIs(

            self.generator.storage_information,

            self.storage_information
        )


    def test_drive_display_name(self):

        self.assertEqual(

            self.generator.metadata.name,

            "Windows (C:)"
        )


    def test_drive_type_label(self):

        self.assertEqual(

            self.generator.get_drive_type_label(),

            "FIXED DRIVE"
        )


    def test_filesystem_label(self):

        self.assertEqual(

            self.generator.get_filesystem_label(),

            "NTFS"
        )


    def test_capacity_label(self):

        self.assertEqual(

            self.generator.get_capacity_label(),

            "1.0 TiB caller capacity"
        )


    def test_caller_utilisation_percentage(self):

        self.assertAlmostEqual(

            self.generator.utilisation_percentage,

            87.5
        )


    def test_utilisation_label(self):

        self.assertEqual(

            self.generator.get_utilisation_label(),

            "87.5% utilised"
        )


    def test_storage_fields(self):

        expected = (

            ("CALLER CAPACITY", "1.0 TiB"),

            ("CALLER USED", "896.0 GiB"),

            ("CALLER FREE", "128.0 GiB"),

            ("VOLUME FREE", "256.0 GiB")
        )

        self.assertEqual(

            self.generator.get_storage_fields(),

            expected
        )


    def test_quota_limited_storage(self):

        information = DriveStorageInformation(

            total_bytes=100,

            total_free_bytes=1000,

            available_free_bytes=50
        )

        generator = self.create_generator(

            storage_information=information
        )

        self.assertEqual(

            generator.utilisation_percentage,

            50.0
        )

        self.assertEqual(

            generator.get_storage_fields(),

            (

                ("CALLER CAPACITY", "100 B"),

                ("CALLER USED", "50 B"),

                ("CALLER FREE", "50 B"),

                ("VOLUME FREE", "1000 B")
            )
        )


    def test_missing_volume_information(self):

        generator = self.create_generator(

            volume_information=None
        )

        self.assertEqual(

            generator.metadata.name,

            "C:"
        )

        self.assertEqual(

            generator.get_filesystem_label(),

            "Unavailable"
        )

        self.assertAlmostEqual(

            generator.utilisation_percentage,

            87.5
        )


    def test_missing_storage_information(self):

        generator = self.create_generator(

            storage_information=None
        )

        self.assertIsNone(
            generator.utilisation_percentage
        )

        self.assertEqual(

            generator.get_capacity_label(),

            "Capacity unavailable"
        )

        self.assertEqual(

            generator.get_utilisation_label(),

            "Utilisation unavailable"
        )

        for label, value in generator.get_storage_fields():

            self.assertEqual(

                value,

                "Unavailable"
            )


    def test_zero_capacity(self):

        information = DriveStorageInformation(

            total_bytes=0,

            total_free_bytes=1000,

            available_free_bytes=0
        )

        generator = self.create_generator(

            storage_information=information
        )

        self.assertIsNone(
            generator.utilisation_percentage
        )

        self.assertEqual(

            generator.get_capacity_label(),

            "0 B caller capacity"
        )


    def test_inconsistent_storage_information(self):

        information = DriveStorageInformation(

            total_bytes=100,

            total_free_bytes=1000,

            available_free_bytes=150
        )

        generator = self.create_generator(

            storage_information=information
        )

        self.assertIsNone(
            generator.utilisation_percentage
        )

        fields = dict(
            generator.get_storage_fields()
        )

        self.assertEqual(

            fields["CALLER USED"],

            "Unavailable"
        )

        self.assertEqual(

            fields["CALLER FREE"],

            "150 B"
        )


    def test_header_image_dimensions(self):

        image = self.generator.create_header_image()

        self.assertEqual(

            image.size,

            (1024, 256)
        )

        self.assertEqual(

            image.mode,

            "RGB"
        )


    def test_top_image_dimensions(self):

        image = self.generator.create_top_image()

        self.assertEqual(

            image.size,

            (1024, 128)
        )

        self.assertEqual(

            image.mode,

            "RGB"
        )


    def test_header_image_contains_visible_content(self):

        image = self.generator.create_header_image()

        colours = set(
            image.get_flattened_data()
        )

        self.assertIn(

            self.generator.background_colour,

            colours
        )

        self.assertIn(

            self.generator.text_colour,

            colours
        )

        self.assertIn(

            self.generator.separator_colour,

            colours
        )


    def test_top_image_contains_visible_content(self):

        image = self.generator.create_top_image()

        colours = set(
            image.get_flattened_data()
        )

        self.assertIn(

            self.generator.background_colour,

            colours
        )

        self.assertIn(

            self.generator.text_colour,

            colours
        )

        self.assertIn(

            self.generator.separator_colour,

            colours
        )


    def test_zero_utilisation_bar(self):

        generator = self.create_percentage_generator(
            0.0
        )

        image = self.create_bar_image(
            generator
        )

        colour = (
            generator.signage_properties
            .utilisation_background_colour
        )

        for x in range(10, 110):

            self.assertEqual(

                image.getpixel((x, 5)),

                colour
            )


    def test_half_utilisation_bar(self):

        generator = self.create_percentage_generator(
            50.0
        )

        image = self.create_bar_image(
            generator
        )

        properties = generator.signage_properties

        for x in range(10, 60):

            self.assertEqual(

                image.getpixel((x, 5)),

                properties.normal_utilisation_colour
            )

        for x in range(60, 110):

            self.assertEqual(

                image.getpixel((x, 5)),

                properties.utilisation_background_colour
            )


    def test_full_utilisation_bar(self):

        generator = self.create_percentage_generator(
            100.0
        )

        image = self.create_bar_image(
            generator
        )

        colour = (
            generator.signage_properties
            .critical_utilisation_colour
        )

        for x in range(10, 110):

            self.assertEqual(

                image.getpixel((x, 5)),

                colour
            )


    def test_high_utilisation_bar_colour(self):

        generator = self.create_percentage_generator(
            85.0
        )

        image = self.create_bar_image(
            generator
        )

        self.assertEqual(

            image.getpixel((10, 5)),

            generator.signage_properties.high_utilisation_colour
        )


    def test_critical_utilisation_bar_colour(self):

        generator = self.create_percentage_generator(
            95.0
        )

        image = self.create_bar_image(
            generator
        )

        self.assertEqual(

            image.getpixel((10, 5)),

            generator.signage_properties.critical_utilisation_colour
        )


    def test_unknown_utilisation_bar_omitted(self):

        generator = self.create_generator(

            storage_information=None
        )

        image = self.create_bar_image(
            generator
        )

        colours = set(
            image.get_flattened_data()
        )

        self.assertEqual(

            colours,

            {generator.background_colour}
        )


    def test_bar_does_not_extend_beyond_bounds(self):

        generator = self.create_percentage_generator(
            100.0
        )

        image = self.create_bar_image(
            generator
        )

        positions = (

            (9, 5),

            (110, 5),

            (10, 4),

            (10, 15)
        )

        for position in positions:

            with self.subTest(position=position):

                self.assertEqual(

                    image.getpixel(position),

                    generator.background_colour
                )


    def test_custom_bar_colour(self):

        properties = DriveSignageVisualProperties(

            normal_utilisation_colour=(10, 20, 30)
        )

        generator = self.create_percentage_generator(

            percentage=50.0,

            signage_properties=properties
        )

        image = self.create_bar_image(
            generator
        )

        self.assertEqual(

            image.getpixel((10, 5)),

            (10, 20, 30)
        )


    def test_header_bar_position(self):

        generator = self.create_percentage_generator(
            50.0
        )

        image = generator.create_header_image()

        properties = generator.signage_properties

        self.assertEqual(

            image.getpixel((48, 205)),

            properties.normal_utilisation_colour
        )

        self.assertEqual(

            image.getpixel((347, 228)),

            properties.normal_utilisation_colour
        )

        self.assertEqual(

            image.getpixel((348, 205)),

            properties.utilisation_background_colour
        )


    def test_top_bar_position(self):

        generator = self.create_percentage_generator(
            50.0
        )

        image = generator.create_top_image()

        properties = generator.signage_properties

        self.assertEqual(

            image.getpixel((24, 111)),

            properties.normal_utilisation_colour
        )

        self.assertEqual(

            image.getpixel((511, 118)),

            properties.normal_utilisation_colour
        )

        self.assertEqual(

            image.getpixel((512, 111)),

            properties.utilisation_background_colour
        )


    def test_header_texture_creation(self):

        texture = self.generator.create_header_texture()

        self.assertIsInstance(

            texture,

            Texture
        )

        self.assertEqual(

            texture.getName(),

            "drive_gateway_metadata_header"
        )

        self.assertEqual(

            texture.getXSize(),

            1024
        )

        self.assertEqual(

            texture.getYSize(),

            256
        )


    def test_top_texture_creation(self):

        texture = self.generator.create_top_texture()

        self.assertIsInstance(

            texture,

            Texture
        )

        self.assertEqual(

            texture.getName(),

            "drive_gateway_metadata_top"
        )

        self.assertEqual(

            texture.getXSize(),

            1024
        )

        self.assertEqual(

            texture.getYSize(),

            128
        )


    def test_texture_filtering_and_wrapping(self):

        texture = self.generator.create_header_texture()

        self.assertEqual(

            texture.getMinfilter(),

            SamplerState.FT_linear_mipmap_linear
        )

        self.assertEqual(

            texture.getMagfilter(),

            SamplerState.FT_linear
        )

        self.assertEqual(

            texture.getAnisotropicDegree(),

            8
        )

        self.assertEqual(

            texture.getWrapU(),

            SamplerState.WM_clamp
        )

        self.assertEqual(

            texture.getWrapV(),

            SamplerState.WM_clamp
        )


    def test_texture_mipmaps_generated(self):

        texture = self.generator.create_header_texture()

        self.assertGreater(

            texture.getNumRamMipmapImages(),

            1
        )


    def test_missing_information_texture_creation(self):

        generator = self.create_generator(

            volume_information=None,

            storage_information=None
        )

        header = generator.create_header_texture()

        top = generator.create_top_texture()

        self.assertTrue(
            header.hasRamImage()
        )

        self.assertTrue(
            top.hasRamImage()
        )


    def test_all_drive_types_render(self):

        for drive_type in DriveType:

            with self.subTest(drive_type=drive_type):

                generator = self.create_generator(

                    drive_type=drive_type,

                    volume_information=None,

                    storage_information=None
                )

                header = generator.create_header_image()

                top = generator.create_top_image()

                self.assertEqual(

                    header.size,

                    (1024, 256)
                )

                self.assertEqual(

                    top.size,

                    (1024, 128)
                )


    def test_long_volume_label_renders(self):

        information = DriveVolumeInformation(

            volume_label="Archived project documents " * 10,

            filesystem_name="NTFS",

            serial_number=0,

            maximum_component_length=255,

            filesystem_flags=0
        )

        generator = self.create_generator(

            volume_information=information
        )

        header = generator.create_header_image()

        top = generator.create_top_image()

        self.assertEqual(

            header.size,

            (1024, 256)
        )

        self.assertEqual(

            top.size,

            (1024, 128)
        )


    def test_unicode_volume_label_renders(self):

        information = DriveVolumeInformation(

            volume_label="Documents – 日本語",

            filesystem_name="NTFS",

            serial_number=0,

            maximum_component_length=255,

            filesystem_flags=0
        )

        generator = self.create_generator(

            volume_information=information
        )

        header = generator.create_header_image()

        top = generator.create_top_image()

        self.assertEqual(

            header.size,

            (1024, 256)
        )

        self.assertEqual(

            top.size,

            (1024, 128)
        )


    def test_deterministic_header_image(self):

        first = self.generator.create_header_image()

        second = self.generator.create_header_image()

        self.assertEqual(

            first.tobytes(),

            second.tobytes()
        )


    def test_deterministic_top_image(self):

        first = self.generator.create_top_image()

        second = self.generator.create_top_image()

        self.assertEqual(

            first.tobytes(),

            second.tobytes()
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )