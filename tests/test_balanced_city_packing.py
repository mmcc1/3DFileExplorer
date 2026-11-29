import random
import unittest

from datetime import datetime

from layout.city_packing_policy import CityPackingPolicy

from layout.city_layout_properties import CityLayoutProperties

from layout.city_block_packer import CityBlockPacker

from layout.city_layout_engine import CityLayoutEngine

from models.file_metadata import FileMetadata

from spatial.file_size_scaler import FileSizeScaler

from spatial.file_type_palette import FileTypePalette

from spatial.file_visual_resolver import FileVisualResolver


class BalancedCityPackingTests(unittest.TestCase):

    def setUp(self):

        self.properties = CityLayoutProperties(
            packing_policy=CityPackingPolicy.BALANCED
        )

        self.visual_resolver = FileVisualResolver(
            size_scaler=FileSizeScaler(),
            type_palette=FileTypePalette()
        )

        self.packer = CityBlockPacker(
            layout_properties=self.properties,
            file_visual_resolver=self.visual_resolver
        )

        self.engine = CityLayoutEngine(
            layout_properties=self.properties,
            block_packer=self.packer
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
        size_bytes=0
    ):

        files = []

        for index in range(count):

            metadata = self.create_file(
                name=f"file_{index:06d}.txt",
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
                name=f"mixed_{index:06d}.dat",
                size_bytes=size_bytes
            )

            files.append(
                metadata
            )

        return files


    def assert_valid_boundaries(
        self,
        blocks
    ):

        half_width = (
            self.properties.usable_block_width / 2
        )

        half_depth = (
            self.properties.usable_block_depth / 2
        )

        tolerance = 0.000001

        for block in blocks:

            for placement in block.files:

                self.assertGreaterEqual(
                    placement.minimum_x,
                    -half_width - tolerance
                )

                self.assertLessEqual(
                    placement.maximum_x,
                    half_width + tolerance
                )

                self.assertGreaterEqual(
                    placement.minimum_y,
                    -half_depth - tolerance
                )

                self.assertLessEqual(
                    placement.maximum_y,
                    half_depth + tolerance
                )


    def assert_valid_spacing(
        self,
        blocks
    ):

        spacing = self.properties.file_spacing

        tolerance = 0.000001

        for block in blocks:

            for index, first in enumerate(block.files):

                remaining = block.files[index + 1:]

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
                        separated_x or separated_y
                    )


    def test_default_policy_is_compact(self):

        properties = CityLayoutProperties()

        self.assertEqual(
            properties.packing_policy,
            CityPackingPolicy.COMPACT
        )


    def test_invalid_policy(self):

        with self.assertRaises(ValueError):

            CityLayoutProperties(
                packing_policy="balanced"
            )


    def test_empty_collection(self):

        blocks = self.packer.pack(
            []
        )

        self.assertEqual(
            blocks,
            ()
        )


    def test_single_file(self):

        blocks = self.packer.pack(
            self.create_files(1)
        )

        self.assertEqual(
            len(blocks),
            1
        )

        self.assertEqual(
            blocks[0].file_count,
            1
        )


    def test_two_files(self):

        blocks = self.packer.pack(
            self.create_files(2)
        )

        self.assertEqual(
            len(blocks),
            2
        )

        for block in blocks:

            self.assertEqual(
                block.file_count,
                1
            )


    def test_three_files(self):

        blocks = self.packer.pack(
            self.create_files(3)
        )

        self.assertEqual(
            len(blocks),
            3
        )

        for block in blocks:

            self.assertEqual(
                block.file_count,
                1
            )


    def test_four_files(self):

        blocks = self.packer.pack(
            self.create_files(4)
        )

        self.assertEqual(
            len(blocks),
            4
        )

        for block in blocks:

            self.assertEqual(
                block.file_count,
                1
            )


    def test_ten_equal_files(self):

        blocks = self.packer.pack(
            self.create_files(10)
        )

        counts = tuple(

            block.file_count

            for block in blocks
        )

        self.assertEqual(
            counts,
            (3, 3, 2, 2)
        )


    def test_twenty_equal_files(self):

        blocks = self.packer.pack(
            self.create_files(20)
        )

        counts = tuple(

            block.file_count

            for block in blocks
        )

        self.assertEqual(
            counts,
            (5, 5, 5, 5)
        )


    def test_footprint_balancing(self):

        files = self.create_mixed_files(
            100
        )

        ordered_files = self.packer.order_files(
            files
        )

        resolved_files = self.packer.resolve_files(
            ordered_files
        )

        groups = self.packer.distribute_files(
            resolved_files
        )

        occupied_areas = []

        for group in groups:

            area = sum(

                visual_properties.footprint

                for _, visual_properties in group
            )

            occupied_areas.append(
                area
            )

        largest_footprint = max(

            visual_properties.footprint

            for _, visual_properties in resolved_files
        )

        difference = (

            max(occupied_areas)

            - min(occupied_areas)
        )

        self.assertLessEqual(
            difference,
            largest_footprint + 0.000001
        )


    def test_alphabetical_order_within_blocks(self):

        blocks = self.packer.pack(
            self.create_mixed_files(250)
        )

        for block in blocks:

            names = [

                placement.metadata.name

                for placement in block.files
            ]

            expected = sorted(
                names,
                key=lambda name: (
                    name.casefold(),
                    name
                )
            )

            self.assertEqual(
                names,
                expected
            )


    def test_all_files_preserved(self):

        files = self.create_mixed_files(
            500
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


    def test_no_empty_blocks(self):

        blocks = self.packer.pack(
            self.create_mixed_files(500)
        )

        for block in blocks:

            self.assertGreater(
                block.file_count,
                0
            )


    def test_sequential_block_indices(self):

        blocks = self.packer.pack(
            self.create_mixed_files(500)
        )

        actual = tuple(

            block.block_index

            for block in blocks
        )

        expected = tuple(
            range(len(blocks))
        )

        self.assertEqual(
            actual,
            expected
        )


    def test_deterministic_packing(self):

        files = self.create_mixed_files(
            500
        )

        first = self.packer.pack(
            files
        )

        generator = random.Random(
            123
        )

        generator.shuffle(
            files
        )

        second = self.packer.pack(
            files
        )

        self.assertEqual(
            first,
            second
        )


    def test_block_boundaries(self):

        blocks = self.packer.pack(
            self.create_mixed_files(500)
        )

        self.assert_valid_boundaries(
            blocks
        )


    def test_file_spacing(self):

        blocks = self.packer.pack(
            self.create_mixed_files(500)
        )

        self.assert_valid_spacing(
            blocks
        )


    def test_oversized_file_rejected(self):

        properties = CityLayoutProperties(
            block_width=8.0,
            block_depth=8.0,
            block_padding=1.0,
            packing_policy=CityPackingPolicy.BALANCED
        )

        packer = CityBlockPacker(
            layout_properties=properties,
            file_visual_resolver=self.visual_resolver
        )

        files = self.create_files(
            count=1,
            size_bytes=10 ** 30
        )

        with self.assertRaises(ValueError):

            packer.pack(
                files
            )


    def test_four_quadrants_occupied(self):

        layout = self.engine.create_layout(
            self.create_files(20)
        )

        coordinates = {

            (
                block.grid_x,
                block.grid_y
            )

            for block in layout.blocks
        }

        expected = {

            (1, 1),

            (-1, 1),

            (-1, -1),

            (1, -1)
        }

        self.assertEqual(
            coordinates,
            expected
        )


    def test_first_ring_dimensions(self):

        layout = self.engine.create_layout(
            self.create_files(20)
        )

        self.assertEqual(
            layout.ring_count,
            1
        )

        self.assertEqual(
            layout.width,
            104.0
        )

        self.assertEqual(
            layout.depth,
            104.0
        )


    def test_first_ring_capacity(self):

        files = self.create_files(
            count=36,
            size_bytes=10 ** 30
        )

        layout = self.engine.create_layout(
            files
        )

        self.assertEqual(
            layout.block_count,
            4
        )

        self.assertEqual(
            layout.ring_count,
            1
        )

        for block in layout.blocks:

            self.assertEqual(
                block.file_count,
                9
            )


    def test_additional_ring_created(self):

        files = self.create_files(
            count=37,
            size_bytes=10 ** 30
        )

        layout = self.engine.create_layout(
            files
        )

        self.assertEqual(
            layout.block_count,
            5
        )

        self.assertEqual(
            layout.ring_count,
            2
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

        self.assert_valid_boundaries(
            blocks
        )

        self.assert_valid_spacing(
            blocks
        )


    def test_compact_policy_preserved(self):

        properties = CityLayoutProperties(
            packing_policy=CityPackingPolicy.COMPACT
        )

        packer = CityBlockPacker(
            layout_properties=properties,
            file_visual_resolver=self.visual_resolver
        )

        blocks = packer.pack(
            self.create_files(20)
        )

        self.assertEqual(
            len(blocks),
            1
        )

        self.assertEqual(
            blocks[0].file_count,
            20
        )


    def test_visual_properties_preserved(self):

        files = self.create_mixed_files(
            100
        )

        blocks = self.packer.pack(
            files
        )

        for block in blocks:

            for placement in block.files:

                expected = self.visual_resolver.resolve(
                    placement.metadata
                )

                self.assertEqual(
                    placement.visual_properties,
                    expected
                )


    def test_interleaved_block_order(self):

        files = self.create_files(
            count=40,
            size_bytes=10 ** 30
        )

        ordered_files = self.packer.order_files(
            files
        )

        resolved_files = self.packer.resolve_files(
            ordered_files
        )

        groups = self.packer.distribute_files(
            resolved_files
        )

        blocks = self.packer.pack(
            files
        )

        self.assertEqual(
            len(blocks),
            8
        )

        for index in range(4):

            self.assertIs(
                blocks[index].files[0].metadata,
                groups[index][0][0]
            )

            self.assertIs(
                blocks[index + 4].files[0].metadata,
                groups[index][9][0]
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )