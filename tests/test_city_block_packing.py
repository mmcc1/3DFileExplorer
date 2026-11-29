import random

import unittest

from datetime import datetime

from layout.city_block_packer import CityBlockPacker
from layout.city_layout_properties import CityLayoutProperties

from models.file_metadata import FileMetadata

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver


class CityBlockPackingTests(unittest.TestCase):

    def setUp(self):

        self.layout_properties = CityLayoutProperties()

        self.size_scaler = FileSizeScaler()

        self.type_palette = FileTypePalette()

        self.visual_resolver = FileVisualResolver(
            size_scaler=self.size_scaler,
            type_palette=self.type_palette
        )

        self.packer = CityBlockPacker(
            layout_properties=self.layout_properties,
            file_visual_resolver=self.visual_resolver
        )

        self.timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )


    def create_file(
        self,
        name,
        size_bytes
    ):

        metadata = FileMetadata(
            name=name,
            size_bytes=size_bytes,
            created_at=self.timestamp,
            modified_at=self.timestamp
        )

        return metadata


    def create_files(
        self,
        count,
        size_bytes=1048576
    ):

        files = []

        for index in range(count):

            metadata = self.create_file(
                name=f"file_{index:04d}.txt",
                size_bytes=size_bytes
            )

            files.append(
                metadata
            )

        return files


    def create_mixed_files(
        self,
        count
    ):

        generator = random.Random(
            42
        )

        files = []

        for index in range(count):

            exponent = generator.uniform(
                0,
                12
            )

            size_bytes = int(
                10 ** exponent
            )

            metadata = self.create_file(
                name=f"mixed_{index:04d}.dat",
                size_bytes=size_bytes
            )

            files.append(
                metadata
            )

        return files


    def assert_valid_block_boundaries(
        self,
        blocks
    ):

        properties = self.layout_properties

        minimum_x = (
            -properties.block_width / 2
            + properties.block_padding
        )

        maximum_x = (
            properties.block_width / 2
            - properties.block_padding
        )

        minimum_y = (
            -properties.block_depth / 2
            + properties.block_padding
        )

        maximum_y = (
            properties.block_depth / 2
            - properties.block_padding
        )

        tolerance = 0.000001

        for block in blocks:

            for placement in block.files:

                self.assertGreaterEqual(
                    placement.minimum_x,
                    minimum_x - tolerance
                )

                self.assertLessEqual(
                    placement.maximum_x,
                    maximum_x + tolerance
                )

                self.assertGreaterEqual(
                    placement.minimum_y,
                    minimum_y - tolerance
                )

                self.assertLessEqual(
                    placement.maximum_y,
                    maximum_y + tolerance
                )


    def assert_valid_file_spacing(
        self,
        blocks
    ):

        spacing = self.layout_properties.file_spacing

        tolerance = 0.000001

        for block in blocks:

            placements = block.files

            for index, first in enumerate(placements):

                remaining = placements[index + 1:]

                for second in remaining:

                    separated_x = (

                        first.maximum_x + spacing
                        <= second.minimum_x + tolerance

                        or

                        second.maximum_x + spacing
                        <= first.minimum_x + tolerance
                    )

                    separated_y = (

                        first.maximum_y + spacing
                        <= second.minimum_y + tolerance

                        or

                        second.maximum_y + spacing
                        <= first.minimum_y + tolerance
                    )

                    self.assertTrue(
                        separated_x or separated_y,
                        (
                            f"Insufficient spacing between "
                            f"{first.metadata.name} and "
                            f"{second.metadata.name}"
                        )
                    )


    def test_default_layout_properties(self):

        self.assertEqual(
            self.layout_properties.usable_block_width,
            36.0
        )

        self.assertEqual(
            self.layout_properties.usable_block_depth,
            36.0
        )

        self.assertEqual(
            self.layout_properties.block_pitch_x,
            48.0
        )

        self.assertEqual(
            self.layout_properties.block_pitch_y,
            48.0
        )


    def test_invalid_layout_properties(self):

        configurations = (

            {"block_width": 0},

            {"block_depth": -1},

            {"block_padding": 20},

            {"file_spacing": 0},

            {"street_width": -1},

            {"block_width": float("nan")},

            {"block_depth": float("inf")}
        )

        for configuration in configurations:

            with self.subTest(configuration=configuration):

                with self.assertRaises(ValueError):

                    CityLayoutProperties(
                        **configuration
                    )


    def test_empty_file_collection(self):

        blocks = self.packer.pack(
            []
        )

        self.assertEqual(
            blocks,
            ()
        )


    def test_single_file(self):

        metadata = self.create_file(
            "example.txt",
            1024
        )

        blocks = self.packer.pack(
            [metadata]
        )

        self.assertEqual(
            len(blocks),
            1
        )

        self.assertEqual(
            blocks[0].file_count,
            1
        )

        self.assertEqual(
            blocks[0].files[0].metadata,
            metadata
        )


    def test_first_file_position(self):

        metadata = self.create_file(
            "empty.txt",
            0
        )

        blocks = self.packer.pack(
            [metadata]
        )

        placement = blocks[0].files[0]

        self.assertAlmostEqual(
            placement.minimum_x,
            -18.0
        )

        self.assertAlmostEqual(
            placement.minimum_y,
            -18.0
        )

        self.assertEqual(
            placement.position[2],
            0.0
        )


    def test_multiple_files_in_single_block(self):

        files = self.create_files(
            10,
            size_bytes=0
        )

        blocks = self.packer.pack(
            files
        )

        self.assertEqual(
            len(blocks),
            1
        )

        self.assertEqual(
            blocks[0].file_count,
            10
        )


    def test_maximum_size_block_capacity(self):

        files = self.create_files(
            9,
            size_bytes=10 ** 30
        )

        blocks = self.packer.pack(
            files
        )

        self.assertEqual(
            len(blocks),
            1
        )

        self.assertEqual(
            blocks[0].file_count,
            9
        )


    def test_multiple_blocks(self):

        files = self.create_files(
            10,
            size_bytes=10 ** 30
        )

        blocks = self.packer.pack(
            files
        )

        self.assertEqual(
            len(blocks),
            2
        )

        self.assertEqual(
            blocks[0].file_count,
            9
        )

        self.assertEqual(
            blocks[1].file_count,
            1
        )


    def test_sequential_block_indices(self):

        files = self.create_files(
            50,
            size_bytes=10 ** 30
        )

        blocks = self.packer.pack(
            files
        )

        actual_indices = tuple(
            block.block_index
            for block in blocks
        )

        expected_indices = tuple(
            range(len(blocks))
        )

        self.assertEqual(
            actual_indices,
            expected_indices
        )


    def test_all_files_preserved(self):

        files = self.create_mixed_files(
            250
        )

        blocks = self.packer.pack(
            files
        )

        actual_files = []

        for block in blocks:

            for placement in block.files:

                actual_files.append(
                    placement.metadata
                )

        self.assertCountEqual(
            actual_files,
            files
        )


    def test_file_ordering(self):

        files = [

            self.create_file(
                "Zulu.txt",
                1024
            ),

            self.create_file(
                "alpha.txt",
                1024
            ),

            self.create_file(
                "Beta.txt",
                1024
            )
        ]

        blocks = self.packer.pack(
            files
        )

        names = [
            placement.metadata.name
            for placement in blocks[0].files
        ]

        self.assertEqual(
            names,
            [
                "alpha.txt",
                "Beta.txt",
                "Zulu.txt"
            ]
        )


    def test_deterministic_layout(self):

        files = self.create_mixed_files(
            100
        )

        first_layout = self.packer.pack(
            files
        )

        generator = random.Random(
            123
        )

        generator.shuffle(
            files
        )

        second_layout = self.packer.pack(
            files
        )

        self.assertEqual(
            first_layout,
            second_layout
        )


    def test_block_boundaries(self):

        files = self.create_mixed_files(
            500
        )

        blocks = self.packer.pack(
            files
        )

        self.assert_valid_block_boundaries(
            blocks
        )


    def test_file_spacing(self):

        files = self.create_mixed_files(
            500
        )

        blocks = self.packer.pack(
            files
        )

        self.assert_valid_file_spacing(
            blocks
        )


    def test_large_file_collection(self):

        files = self.create_mixed_files(
            5000
        )

        blocks = self.packer.pack(
            files
        )

        total_files = sum(
            block.file_count
            for block in blocks
        )

        self.assertEqual(
            total_files,
            5000
        )

        self.assert_valid_block_boundaries(
            blocks
        )

        self.assert_valid_file_spacing(
            blocks
        )


    def test_no_empty_blocks(self):

        files = self.create_mixed_files(
            100
        )

        blocks = self.packer.pack(
            files
        )

        for block in blocks:

            self.assertGreater(
                block.file_count,
                0
            )


    def test_oversized_file(self):

        properties = CityLayoutProperties(
            block_width=8.0,
            block_depth=8.0,
            block_padding=1.0
        )

        packer = CityBlockPacker(
            layout_properties=properties,
            file_visual_resolver=self.visual_resolver
        )

        metadata = self.create_file(
            "large.zip",
            10 ** 30
        )

        with self.assertRaises(ValueError):

            packer.pack(
                [metadata]
            )


    def test_block_occupancy(self):

        metadata = self.create_file(
            "large.zip",
            10 ** 30
        )

        blocks = self.packer.pack(
            [metadata]
        )

        block = blocks[0]

        self.assertAlmostEqual(
            block.area,
            1600.0
        )

        self.assertAlmostEqual(
            block.occupied_area,
            100.0
        )

        self.assertAlmostEqual(
            block.occupancy,
            0.0625
        )


    def test_visual_properties_preserved(self):

        metadata = self.create_file(
            "document.pdf",
            1048576
        )

        expected_properties = self.visual_resolver.resolve(
            metadata
        )

        blocks = self.packer.pack(
            [metadata]
        )

        placement = blocks[0].files[0]

        self.assertEqual(
            placement.visual_properties,
            expected_properties
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )