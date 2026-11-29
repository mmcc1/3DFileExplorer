import unittest

from datetime import datetime

from itertools import islice

from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine
from layout.city_layout_properties import CityLayoutProperties
from layout.environment_bounds import EnvironmentBounds
from layout.street_orientation import StreetOrientation

from models.file_metadata import FileMetadata

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver


class CityLayoutTests(unittest.TestCase):

    def setUp(self):

        self.properties = CityLayoutProperties()

        self.visual_resolver = FileVisualResolver(
            size_scaler=FileSizeScaler(),
            type_palette=FileTypePalette()
        )

        self.engine = self.create_engine(
            self.properties
        )

        self.timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )


    def create_engine(
        self,
        properties
    ):

        packer = CityBlockPacker(
            layout_properties=properties,
            file_visual_resolver=self.visual_resolver
        )

        engine = CityLayoutEngine(
            layout_properties=properties,
            block_packer=packer
        )

        return engine


    def create_files(
        self,
        count,
        size_bytes=10 ** 30
    ):

        files = []

        for index in range(count):

            metadata = FileMetadata(
                name=f"file_{index:06d}.dat",
                size_bytes=size_bytes,
                created_at=self.timestamp,
                modified_at=self.timestamp
            )

            files.append(
                metadata
            )

        return files


    def bounds_overlap(
        self,
        first,
        second
    ):

        overlap_x = (

            first.minimum_x < second.maximum_x

            and

            first.maximum_x > second.minimum_x
        )

        overlap_y = (

            first.minimum_y < second.maximum_y

            and

            first.maximum_y > second.minimum_y
        )

        return (
            overlap_x
            and overlap_y
        )


    def assert_bounds_contained(
        self,
        outer,
        inner
    ):

        self.assertLessEqual(
            outer.minimum_x,
            inner.minimum_x
        )

        self.assertGreaterEqual(
            outer.maximum_x,
            inner.maximum_x
        )

        self.assertLessEqual(
            outer.minimum_y,
            inner.minimum_y
        )

        self.assertGreaterEqual(
            outer.maximum_y,
            inner.maximum_y
        )


    def test_environment_bounds(self):

        bounds = EnvironmentBounds(
            minimum_x=-10,
            maximum_x=10,
            minimum_y=-20,
            maximum_y=20
        )

        self.assertEqual(
            bounds.width,
            20
        )

        self.assertEqual(
            bounds.depth,
            40
        )

        self.assertEqual(
            bounds.area,
            800
        )

        self.assertEqual(
            bounds.centre,
            (0.0, 0.0, 0.0)
        )

        self.assertTrue(
            bounds.contains(5, 10)
        )

        self.assertFalse(
            bounds.contains(11, 10)
        )


    def test_invalid_environment_bounds(self):

        configurations = (

            (10, -10, -20, 20),

            (-10, 10, 20, -20),

            (0, 0, -20, 20),

            (-10, float("inf"), -20, 20),

            (float("nan"), 10, -20, 20)
        )

        for configuration in configurations:

            with self.subTest(configuration=configuration):

                with self.assertRaises(ValueError):

                    EnvironmentBounds(
                        *configuration
                    )


    def test_empty_layout(self):

        layout = self.engine.create_layout(
            []
        )

        self.assertEqual(
            layout.block_count,
            0
        )

        self.assertEqual(
            layout.file_count,
            0
        )

        self.assertEqual(
            layout.ring_count,
            0
        )

        self.assertEqual(
            layout.street_count,
            2
        )

        self.assertEqual(
            layout.width,
            8.0
        )

        self.assertEqual(
            layout.depth,
            8.0
        )


    def test_single_block_layout(self):

        files = self.create_files(
            1
        )

        layout = self.engine.create_layout(
            files
        )

        self.assertEqual(
            layout.block_count,
            1
        )

        self.assertEqual(
            layout.ring_count,
            1
        )

        self.assertEqual(
            layout.blocks[0].position,
            (24.0, 24.0, 0.0)
        )


    def test_first_ring_coordinates(self):

        coordinates = tuple(
            islice(
                self.engine.generate_grid_coordinates(),
                4
            )
        )

        expected = (

            (1, 1),

            (-1, 1),

            (-1, -1),

            (1, -1)
        )

        self.assertEqual(
            coordinates,
            expected
        )


    def test_second_ring_coordinates(self):

        coordinates = tuple(
            islice(
                self.engine.generate_grid_coordinates(),
                4,
                16
            )
        )

        expected = (

            (2, 1),

            (1, 2),

            (-1, 2),

            (-2, 1),

            (-2, -1),

            (-1, -2),

            (1, -2),

            (2, -1),

            (2, 2),

            (-2, 2),

            (-2, -2),

            (2, -2)
        )

        self.assertEqual(
            coordinates,
            expected
        )


    def test_unique_grid_coordinates(self):

        coordinates = tuple(
            islice(
                self.engine.generate_grid_coordinates(),
                10000
            )
        )

        self.assertEqual(
            len(set(coordinates)),
            10000
        )

        for grid_x, grid_y in coordinates:

            self.assertNotEqual(
                grid_x,
                0
            )

            self.assertNotEqual(
                grid_y,
                0
            )


    def test_ring_capacity(self):

        coordinates = tuple(
            islice(
                self.engine.generate_grid_coordinates(),
                400
            )
        )

        for ring in range(1, 11):

            ring_coordinates = [

                coordinate

                for coordinate in coordinates

                if max(
                    abs(coordinate[0]),
                    abs(coordinate[1])
                ) <= ring
            ]

            self.assertEqual(
                len(ring_coordinates),
                4 * ring ** 2
            )


    def test_world_coordinate_conversion(self):

        configurations = (

            ((1, 1), (24.0, 24.0, 0.0)),

            ((-1, 1), (-24.0, 24.0, 0.0)),

            ((-1, -1), (-24.0, -24.0, 0.0)),

            ((1, -1), (24.0, -24.0, 0.0)),

            ((2, 1), (72.0, 24.0, 0.0)),

            ((-2, -3), (-72.0, -120.0, 0.0))
        )

        for grid, expected in configurations:

            with self.subTest(grid=grid):

                position = self.engine.grid_to_world(
                    *grid
                )

                self.assertEqual(
                    position,
                    expected
                )


    def test_invalid_grid_coordinates(self):

        coordinates = (

            (0, 0),

            (1, 0),

            (0, -1)
        )

        for coordinate in coordinates:

            with self.subTest(coordinate=coordinate):

                with self.assertRaises(ValueError):

                    self.engine.grid_to_world(
                        *coordinate
                    )


    def test_environment_dimensions(self):

        configurations = (

            (0, 0, 8.0),

            (1, 1, 104.0),

            (36, 1, 104.0),

            (37, 2, 200.0),

            (144, 2, 200.0),

            (145, 3, 296.0)
        )

        for file_count, rings, dimensions in configurations:

            with self.subTest(file_count=file_count):

                layout = self.engine.create_layout(
                    self.create_files(file_count)
                )

                self.assertEqual(
                    layout.ring_count,
                    rings
                )

                self.assertEqual(
                    layout.width,
                    dimensions
                )

                self.assertEqual(
                    layout.depth,
                    dimensions
                )


    def test_street_count(self):

        files = self.create_files(
            145
        )

        layout = self.engine.create_layout(
            files
        )

        self.assertEqual(
            layout.ring_count,
            3
        )

        self.assertEqual(
            layout.street_count,
            14
        )


    def test_street_widths(self):

        layout = self.engine.create_layout(
            self.create_files(500)
        )

        for street in layout.streets:

            self.assertEqual(
                street.width,
                self.properties.street_width
            )


    def test_central_streets(self):

        layout = self.engine.create_layout(
            self.create_files(100)
        )

        central_streets = [

            street

            for street in layout.streets

            if street.is_central
        ]

        self.assertEqual(
            len(central_streets),
            2
        )

        for street in central_streets:

            self.assertTrue(
                street.bounds.contains(0, 0)
            )


    def test_street_lengths(self):

        layout = self.engine.create_layout(
            self.create_files(100)
        )

        for street in layout.streets:

            if street.orientation == StreetOrientation.NORTH_SOUTH:

                expected_length = layout.depth

            else:

                expected_length = layout.width

            self.assertEqual(
                street.length,
                expected_length
            )


    def test_block_boundaries(self):

        layout = self.engine.create_layout(
            self.create_files(1000)
        )

        for block in layout.blocks:

            self.assert_bounds_contained(
                layout.bounds,
                block.bounds
            )


    def test_street_boundaries(self):

        layout = self.engine.create_layout(
            self.create_files(1000)
        )

        for street in layout.streets:

            self.assert_bounds_contained(
                layout.bounds,
                street.bounds
            )


    def test_blocks_do_not_overlap(self):

        layout = self.engine.create_layout(
            self.create_files(1000)
        )

        for index, first in enumerate(layout.blocks):

            remaining = layout.blocks[index + 1:]

            for second in remaining:

                self.assertFalse(
                    self.bounds_overlap(
                        first.bounds,
                        second.bounds
                    )
                )


    def test_streets_do_not_overlap_blocks(self):

        layout = self.engine.create_layout(
            self.create_files(1000)
        )

        for block in layout.blocks:

            for street in layout.streets:

                self.assertFalse(
                    self.bounds_overlap(
                        block.bounds,
                        street.bounds
                    )
                )


    def test_world_file_positions(self):

        layout = self.engine.create_layout(
            self.create_files(100)
        )

        for block in layout.blocks:

            world_placements = (
                block.get_world_file_placements()
            )

            for local, world in zip(
                block.block.files,
                world_placements
            ):

                expected_position = tuple(

                    block.position[index]
                    + local.position[index]

                    for index in range(3)
                )

                self.assertEqual(
                    world.position,
                    expected_position
                )

                self.assertEqual(
                    world.metadata,
                    local.metadata
                )

                self.assertEqual(
                    world.visual_properties,
                    local.visual_properties
                )


    def test_all_files_preserved(self):

        files = self.create_files(
            500
        )

        layout = self.engine.create_layout(
            files
        )

        placements = (
            layout.get_world_file_placements()
        )

        actual_files = [

            placement.metadata

            for placement in placements
        ]

        self.assertEqual(
            layout.file_count,
            500
        )

        self.assertCountEqual(
            actual_files,
            files
        )


    def test_deterministic_layout(self):

        files = self.create_files(
            100
        )

        first = self.engine.create_layout(
            files
        )

        second = self.engine.create_layout(
            reversed(files)
        )

        self.assertEqual(
            first,
            second
        )


    def test_stable_block_positions(self):

        files = self.create_files(
            200
        )

        first = self.engine.create_layout(
            files[:36]
        )

        second = self.engine.create_layout(
            files
        )

        for index, block in enumerate(first.blocks):

            self.assertEqual(
                block.position,
                second.blocks[index].position
            )

            self.assertEqual(
                block.grid_x,
                second.blocks[index].grid_x
            )

            self.assertEqual(
                block.grid_y,
                second.blocks[index].grid_y
            )


    def test_rectangular_blocks(self):

        properties = CityLayoutProperties(
            block_width=40.0,
            block_depth=60.0
        )

        engine = self.create_engine(
            properties
        )

        layout = engine.create_layout(
            self.create_files(1)
        )

        self.assertEqual(
            layout.width,
            104.0
        )

        self.assertEqual(
            layout.depth,
            144.0
        )

        self.assertEqual(
            layout.blocks[0].position,
            (24.0, 34.0, 0.0)
        )


    def test_available_block_count(self):

        layout = self.engine.create_layout(
            self.create_files(37)
        )

        self.assertEqual(
            layout.block_count,
            5
        )

        self.assertEqual(
            layout.block_capacity,
            16
        )

        self.assertEqual(
            layout.available_block_count,
            11
        )


    def test_mismatched_layout_properties(self):

        properties = CityLayoutProperties(
            block_width=50.0
        )

        with self.assertRaises(ValueError):

            CityLayoutEngine(
                layout_properties=properties,
                block_packer=self.engine.block_packer
            )


    def test_large_layout(self):

        files = self.create_files(
            10000
        )

        layout = self.engine.create_layout(
            files
        )

        self.assertEqual(
            layout.file_count,
            10000
        )

        self.assertEqual(
            layout.block_count,
            1112
        )

        self.assertEqual(
            layout.ring_count,
            17
        )

        self.assertEqual(
            layout.street_count,
            70
        )

        self.assertEqual(
            layout.width,
            1640.0
        )

        self.assertEqual(
            layout.depth,
            1640.0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )