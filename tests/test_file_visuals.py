import unittest

from datetime import datetime

from models.file_metadata import FileMetadata

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver


class FileVisualTests(unittest.TestCase):

    def setUp(self):

        self.scaler = FileSizeScaler()

        self.palette = FileTypePalette()

        self.resolver = FileVisualResolver(
            size_scaler=self.scaler,
            type_palette=self.palette
        )


    def test_empty_file_dimensions(self):

        dimensions = self.scaler.calculate_dimensions(
            0
        )

        self.assertEqual(
            dimensions,
            (1.5, 1.5, 3.0)
        )


    def test_dimensions_increase_with_file_size(self):

        file_sizes = [
            0,
            1024,
            1048576,
            1073741824,
            1099511627776
        ]

        widths = [
            self.scaler.calculate_width(size)
            for size in file_sizes
        ]

        for index in range(
            len(widths) - 1
        ):

            self.assertLess(
                widths[index],
                widths[index + 1]
            )


    def test_maximum_dimensions(self):

        dimensions = self.scaler.calculate_dimensions(
            10 ** 30
        )

        self.assertEqual(
            dimensions,
            (10.0, 10.0, 20.0)
        )


    def test_negative_file_size(self):

        with self.assertRaises(ValueError):

            self.scaler.calculate_dimensions(
                -1
            )


    def test_aspect_ratio(self):

        width, depth, height = (
            self.scaler.calculate_dimensions(
                1048576
            )
        )

        self.assertEqual(
            width,
            depth
        )

        self.assertAlmostEqual(
            height,
            width * 2
        )


    def test_case_insensitive_extension(self):

        self.assertEqual(
            self.palette.get_colour("PDF"),
            self.palette.get_colour(".pdf")
        )


    def test_unique_known_colours(self):

        colours = list(
            self.palette.extension_colours.values()
        )

        self.assertEqual(
            len(colours),
            len(set(colours))
        )


    def test_unknown_extension(self):

        colour = self.palette.get_hex_colour(
            ".unknown"
        )

        self.assertEqual(
            colour,
            self.palette.unknown_colour
        )


    def test_extensionless_file(self):

        colour = self.palette.get_hex_colour(
            ""
        )

        self.assertEqual(
            colour,
            self.palette.extensionless_colour
        )


    def test_colour_conversion(self):

        colour = self.palette.hex_to_rgba(
            "#FF0000"
        )

        self.assertEqual(
            colour,
            (1.0, 0.0, 0.0, 1.0)
        )


    def test_visual_resolution(self):

        timestamp = datetime.now()

        metadata = FileMetadata(
            name="document.pdf",
            size_bytes=1048576,
            created_at=timestamp,
            modified_at=timestamp
        )

        properties = self.resolver.resolve(
            metadata
        )

        self.assertEqual(
            properties.dimensions,
            self.scaler.calculate_dimensions(
                metadata.size_bytes
            )
        )

        self.assertEqual(
            properties.colour,
            self.palette.get_colour("PDF")
        )

        self.assertAlmostEqual(
            properties.footprint,
            properties.width * properties.depth
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )