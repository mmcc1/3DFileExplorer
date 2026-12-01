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

import math
import random
import unittest

from dataclasses import FrozenInstanceError
from dataclasses import replace

from datetime import datetime

from unittest.mock import patch

from layout.city_block import CityBlock
from layout.city_layout import CityLayout
from layout.environment_bounds import EnvironmentBounds
from layout.file_placement import FilePlacement
from layout.positioned_city_block import PositionedCityBlock

from models.file_metadata import FileMetadata

from spatial.file_metadata_spatial_index import FileMetadataSpatialIndex
from spatial.file_metadata_spatial_index import IndexedCityBlock
from spatial.file_metadata_spatial_index import IndexedFile

from spatial.file_spatial_bounds import FileSpatialBounds
from spatial.file_visual_properties import FileVisualProperties


class FileMetadataSpatialIndexTests(unittest.TestCase):

    def setUp(self):

        self.first_block = self.create_block(

            block_index=10,

            position=(0.0, 0.0, 0.0),

            files=(

                self.create_placement(
                    position=(-5.0, 0.0, 0.0)
                ),

                self.create_placement(
                    position=(5.0, 0.0, 0.0)
                )
            )
        )

        self.second_block = self.create_block(

            block_index=20,

            position=(100.0, 50.0, 10.0),

            files=(

                self.create_placement(
                    position=(-5.0, 0.0, 0.0)
                ),

                self.create_placement(
                    position=(5.0, 0.0, 2.0)
                )
            )
        )

        self.empty_block = self.create_block(

            block_index=30,

            position=(200.0, 200.0, 0.0),

            files=()
        )

        self.layout = self.create_layout(

            blocks=(

                self.first_block,

                self.second_block,

                self.empty_block
            )
        )

        self.index = FileMetadataSpatialIndex(
            self.layout
        )


    def create_placement(
        self,
        position=(0.0, 0.0, 0.0),
        dimensions=(4.0, 6.0, 8.0),
        name="Example.pdf"
    ):

        metadata = FileMetadata(

            name=name,

            size_bytes=2048,

            created_at=datetime(2026, 1, 1),

            modified_at=datetime(2026, 2, 1)
        )

        width, depth, height = dimensions

        properties = FileVisualProperties(

            width=width,

            depth=depth,

            height=height,

            colour=(0.0, 0.8, 1.0, 1.0)
        )

        placement = FilePlacement(

            metadata=metadata,

            visual_properties=properties,

            position=position
        )

        return placement


    def create_block(
        self,
        block_index,
        position,
        files
    ):

        block = CityBlock(

            block_index=block_index,

            width=40.0,

            depth=40.0,

            files=tuple(files)
        )

        positioned_block = PositionedCityBlock(

            block=block,

            grid_x=block_index,

            grid_y=0,

            position=position
        )

        return positioned_block


    def create_layout(
        self,
        blocks
    ):

        bounds = EnvironmentBounds(

            minimum_x=-10000.0,

            maximum_x=10000.0,

            minimum_y=-10000.0,

            maximum_y=10000.0
        )

        layout = CityLayout(

            blocks=tuple(blocks),

            streets=(),

            bounds=bounds,

            ring_count=100
        )

        return layout


    def get_candidate_file_ids(
        self,
        position,
        radius,
        index=None
    ):

        if index is None:

            index = self.index

        candidates = index.get_candidate_files(

            position=position,

            radius=radius
        )

        return tuple(

            indexed_file.file_id

            for indexed_file in candidates
        )


    def get_candidate_block_ids(
        self,
        position,
        radius,
        index=None
    ):

        if index is None:

            index = self.index

        candidates = index.get_candidate_blocks(

            position=position,

            radius=radius
        )

        return tuple(

            indexed_block.block_index

            for indexed_block in candidates
        )


    def test_layout_reference(self):

        self.assertIs(
            self.index.city_layout,
            self.layout
        )


    def test_block_count(self):

        self.assertEqual(
            self.index.block_count,
            2
        )


    def test_file_count(self):

        self.assertEqual(
            self.index.file_count,
            4
        )


    def test_index_is_not_empty(self):

        self.assertFalse(
            self.index.is_empty
        )


    def test_empty_layout(self):

        layout = self.create_layout(
            blocks=()
        )

        index = FileMetadataSpatialIndex(
            layout
        )

        self.assertTrue(
            index.is_empty
        )

        self.assertEqual(
            index.block_count,
            0
        )

        self.assertEqual(
            index.file_count,
            0
        )

        self.assertEqual(
            index.get_blocks(),
            ()
        )

        self.assertEqual(
            index.get_files(),
            ()
        )

        self.assertEqual(
            index.get_block_ids(),
            ()
        )

        self.assertEqual(
            index.get_file_ids(),
            ()
        )


    def test_layout_containing_only_empty_blocks(self):

        layout = self.create_layout(

            blocks=(
                self.empty_block,
            )
        )

        index = FileMetadataSpatialIndex(
            layout
        )

        self.assertTrue(
            index.is_empty
        )

        self.assertEqual(
            index.block_count,
            0
        )

        self.assertEqual(
            index.file_count,
            0
        )


    def test_empty_block_is_not_indexed(self):

        self.assertIsNone(
            self.index.get_block(30)
        )


    def test_get_block_ids(self):

        self.assertEqual(

            self.index.get_block_ids(),

            (10, 20)
        )


    def test_get_file_ids(self):

        self.assertEqual(

            self.index.get_file_ids(),

            (

                (10, 0),

                (10, 1),

                (20, 0),

                (20, 1)
            )
        )


    def test_get_blocks(self):

        blocks = self.index.get_blocks()

        self.assertEqual(
            len(blocks),
            2
        )

        for block in blocks:

            self.assertIsInstance(
                block,
                IndexedCityBlock
            )


    def test_get_files(self):

        files = self.index.get_files()

        self.assertEqual(
            len(files),
            4
        )

        for indexed_file in files:

            self.assertIsInstance(
                indexed_file,
                IndexedFile
            )


    def test_get_existing_block(self):

        block = self.index.get_block(
            10
        )

        self.assertEqual(
            block.block_index,
            10
        )

        self.assertIs(
            block.positioned_block,
            self.first_block
        )


    def test_get_unknown_block(self):

        self.assertIsNone(
            self.index.get_block(999)
        )


    def test_get_existing_file(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        self.assertEqual(
            indexed_file.file_id,
            (20, 1)
        )

        self.assertEqual(
            indexed_file.block_index,
            20
        )

        self.assertEqual(
            indexed_file.file_index,
            1
        )


    def test_get_unknown_file(self):

        identifiers = (

            (999, 0),

            (10, 999),

            (30, 0)
        )

        for file_id in identifiers:

            with self.subTest(file_id=file_id):

                self.assertIsNone(
                    self.index.get_file(file_id)
                )


    def test_invalid_block_lookup(self):

        values = (

            -1,

            True,

            False,

            10.0,

            "10",

            None
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.index.get_block(
                        value
                    )


    def test_invalid_file_lookup(self):

        values = (

            None,

            10,

            (),

            (10,),

            (10, 0, 1),

            [10, 0],

            (-1, 0),

            (10, -1),

            (True, 0),

            (10, False),

            (10.0, 0),

            (10, 0.0),

            ("10", 0),

            (10, "0")
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.index.get_file(
                        value
                    )


    def test_indexed_block_file_count(self):

        block = self.index.get_block(
            20
        )

        self.assertEqual(
            block.file_count,
            2
        )


    def test_indexed_block_position(self):

        block = self.index.get_block(
            20
        )

        self.assertEqual(
            block.position,
            (100.0, 50.0, 10.0)
        )


    def test_indexed_block_file_ids(self):

        block = self.index.get_block(
            20
        )

        self.assertEqual(

            block.get_file_ids(),

            (

                (20, 0),

                (20, 1)
            )
        )


    def test_indexed_block_is_immutable(self):

        block = self.index.get_block(
            10
        )

        with self.assertRaises(
            FrozenInstanceError
        ):

            block.block_index = 999


    def test_indexed_file_is_immutable(self):

        indexed_file = self.index.get_file(
            (10, 0)
        )

        with self.assertRaises(
            FrozenInstanceError
        ):

            indexed_file.file_id = (999, 0)


    def test_local_placement_reference_is_preserved(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        original = self.second_block.block.files[1]

        self.assertIs(
            indexed_file.local_placement,
            original
        )


    def test_metadata_reference_is_preserved(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        original = self.second_block.block.files[1]

        self.assertIs(
            indexed_file.metadata,
            original.metadata
        )

        self.assertIs(
            indexed_file.world_placement.metadata,
            original.metadata
        )


    def test_visual_properties_reference_is_preserved(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        original = self.second_block.block.files[1]

        self.assertIs(
            indexed_file.visual_properties,
            original.visual_properties
        )

        self.assertIs(
            indexed_file.world_placement.visual_properties,
            original.visual_properties
        )


    def test_local_position(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        self.assertEqual(
            indexed_file.local_position,
            (5.0, 0.0, 2.0)
        )


    def test_world_position(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        self.assertEqual(
            indexed_file.world_position,
            (105.0, 50.0, 12.0)
        )


    def test_world_placements_agree_with_layout(self):

        for positioned_block in self.layout.blocks:

            world_placements = (
                positioned_block.get_world_file_placements()
            )

            for file_index, placement in enumerate(
                world_placements
            ):

                file_id = (

                    positioned_block.block_index,

                    file_index
                )

                indexed_file = self.index.get_file(
                    file_id
                )

                self.assertEqual(
                    indexed_file.world_placement,
                    placement
                )


    def test_translated_file_bounds(self):

        indexed_file = self.index.get_file(
            (20, 1)
        )

        expected = FileSpatialBounds(

            minimum_x=103.0,

            maximum_x=107.0,

            minimum_y=47.0,

            maximum_y=53.0,

            minimum_z=12.0,

            maximum_z=20.0
        )

        self.assertEqual(
            indexed_file.bounds,
            expected
        )


    def test_combined_block_bounds(self):

        block = self.index.get_block(
            20
        )

        expected = FileSpatialBounds(

            minimum_x=93.0,

            maximum_x=107.0,

            minimum_y=47.0,

            maximum_y=53.0,

            minimum_z=10.0,

            maximum_z=20.0
        )

        self.assertEqual(
            block.bounds,
            expected
        )


    def test_combined_bounds_contain_every_file(self):

        for block in self.index.get_blocks():

            for indexed_file in block.files:

                bounds = indexed_file.bounds

                minimum = (

                    bounds.minimum_x,

                    bounds.minimum_y,

                    bounds.minimum_z
                )

                maximum = (

                    bounds.maximum_x,

                    bounds.maximum_y,

                    bounds.maximum_z
                )

                self.assertTrue(
                    block.bounds.contains(minimum)
                )

                self.assertTrue(
                    block.bounds.contains(maximum)
                )


    def test_duplicate_filenames_have_distinct_ids(self):

        files = self.index.get_files()

        names = {

            indexed_file.metadata.name

            for indexed_file in files
        }

        identifiers = {

            indexed_file.file_id

            for indexed_file in files
        }

        self.assertEqual(
            len(names),
            1
        )

        self.assertEqual(
            len(identifiers),
            4
        )


    def test_deterministic_file_identifiers(self):

        second_index = FileMetadataSpatialIndex(
            self.layout
        )

        self.assertEqual(

            self.index.get_file_ids(),

            second_index.get_file_ids()
        )


    def test_block_order_does_not_change_file_identifiers(self):

        reversed_layout = replace(

            self.layout,

            blocks=tuple(
                reversed(self.layout.blocks)
            )
        )

        second_index = FileMetadataSpatialIndex(
            reversed_layout
        )

        self.assertEqual(

            set(self.index.get_file_ids()),

            set(second_index.get_file_ids())
        )


    def test_invalid_layout(self):

        with self.assertRaises(TypeError):

            FileMetadataSpatialIndex(
                None
            )


    def test_invalid_positioned_block(self):

        layout = self.create_layout(

            blocks=(
                None,
            )
        )

        with self.assertRaises(TypeError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_invalid_city_block(self):

        positioned_block = replace(

            self.first_block,

            block=None
        )

        layout = self.create_layout(

            blocks=(
                positioned_block,
            )
        )

        with self.assertRaises(TypeError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_invalid_block_index(self):

        values = (

            -1,

            True,

            False,

            10.0,

            "10",

            None
        )

        for value in values:

            with self.subTest(value=value):

                block = replace(

                    self.first_block.block,

                    block_index=value
                )

                positioned_block = replace(

                    self.first_block,

                    block=block
                )

                layout = self.create_layout(

                    blocks=(
                        positioned_block,
                    )
                )

                with self.assertRaises(ValueError):

                    FileMetadataSpatialIndex(
                        layout
                    )


    def test_duplicate_block_index(self):

        duplicate = replace(

            self.first_block,

            position=(500.0, 500.0, 0.0)
        )

        layout = self.create_layout(

            blocks=(

                self.first_block,

                duplicate
            )
        )

        with self.assertRaisesRegex(

            ValueError,

            "Duplicate block index"
        ):

            FileMetadataSpatialIndex(
                layout
            )


    def test_duplicate_empty_block_index(self):

        duplicate = replace(

            self.empty_block,

            position=(500.0, 500.0, 0.0)
        )

        layout = self.create_layout(

            blocks=(

                self.empty_block,

                duplicate
            )
        )

        with self.assertRaisesRegex(

            ValueError,

            "Duplicate block index"
        ):

            FileMetadataSpatialIndex(
                layout
            )


    def test_duplicate_occupied_and_empty_block_index(self):

        empty = replace(

            self.first_block.block,

            files=()
        )

        positioned_empty = replace(

            self.first_block,

            block=empty
        )

        layouts = (

            (

                self.first_block,

                positioned_empty
            ),

            (

                positioned_empty,

                self.first_block
            )
        )

        for blocks in layouts:

            with self.subTest(blocks=blocks):

                layout = self.create_layout(
                    blocks=blocks
                )

                with self.assertRaisesRegex(

                    ValueError,

                    "Duplicate block index"
                ):

                    FileMetadataSpatialIndex(
                        layout
                    )


    def test_invalid_block_position(self):

        positioned_block = replace(

            self.first_block,

            position=(0.0, float("nan"), 0.0)
        )

        layout = self.create_layout(

            blocks=(
                positioned_block,
            )
        )

        with self.assertRaises(ValueError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_invalid_empty_block_position(self):

        positioned_block = replace(

            self.empty_block,

            position=(0.0, 0.0, float("inf"))
        )

        layout = self.create_layout(

            blocks=(
                positioned_block,
            )
        )

        with self.assertRaises(ValueError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_invalid_file_placement(self):

        block = self.create_block(

            block_index=10,

            position=(0.0, 0.0, 0.0),

            files=(None,)
        )

        layout = self.create_layout(

            blocks=(block,)
        )

        with self.assertRaises(TypeError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_invalid_file_position(self):

        placement = self.create_placement(

            position=(0.0, float("nan"), 0.0)
        )

        block = self.create_block(

            block_index=10,

            position=(0.0, 0.0, 0.0),

            files=(placement,)
        )

        layout = self.create_layout(

            blocks=(block,)
        )

        with self.assertRaises(ValueError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_invalid_file_dimensions(self):

        placement = self.create_placement(

            dimensions=(0.0, 6.0, 8.0)
        )

        block = self.create_block(

            block_index=10,

            position=(0.0, 0.0, 0.0),

            files=(placement,)
        )

        layout = self.create_layout(

            blocks=(block,)
        )

        with self.assertRaises(ValueError):

            FileMetadataSpatialIndex(
                layout
            )


    def test_candidate_blocks_near_origin(self):

        identifiers = self.get_candidate_block_ids(

            position=(0.0, 0.0, 4.0),

            radius=25.0
        )

        self.assertEqual(
            identifiers,
            (10,)
        )


    def test_candidate_blocks_near_translated_block(self):

        identifiers = self.get_candidate_block_ids(

            position=(100.0, 50.0, 15.0),

            radius=25.0
        )

        self.assertEqual(
            identifiers,
            (20,)
        )


    def test_candidate_blocks_outside_environment(self):

        identifiers = self.get_candidate_block_ids(

            position=(1000.0, 1000.0, 1000.0),

            radius=25.0
        )

        self.assertEqual(
            identifiers,
            ()
        )


    def test_candidate_blocks_large_radius(self):

        identifiers = self.get_candidate_block_ids(

            position=(0.0, 0.0, 0.0),

            radius=1000.0
        )

        self.assertEqual(
            identifiers,
            (10, 20)
        )


    def test_candidate_block_boundary_intersection(self):

        identifiers = self.get_candidate_block_ids(

            position=(10.0, 0.0, 4.0),

            radius=3.0
        )

        self.assertEqual(
            identifiers,
            (10,)
        )


    def test_candidate_files_near_origin(self):

        identifiers = self.get_candidate_file_ids(

            position=(0.0, 0.0, 4.0),

            radius=25.0
        )

        self.assertEqual(

            identifiers,

            (

                (10, 0),

                (10, 1)
            )
        )


    def test_candidate_files_near_single_file(self):

        identifiers = self.get_candidate_file_ids(

            position=(-5.0, 0.0, 4.0),

            radius=1.0
        )

        self.assertEqual(

            identifiers,

            (
                (10, 0),
            )
        )


    def test_candidate_block_without_candidate_files(self):

        position = (
            0.0,
            0.0,
            4.0
        )

        block_ids = self.get_candidate_block_ids(

            position=position,

            radius=1.0
        )

        file_ids = self.get_candidate_file_ids(

            position=position,

            radius=1.0
        )

        self.assertEqual(
            block_ids,
            (10,)
        )

        self.assertEqual(
            file_ids,
            ()
        )


    def test_candidate_files_near_translated_block(self):

        identifiers = self.get_candidate_file_ids(

            position=(105.0, 50.0, 16.0),

            radius=1.0
        )

        self.assertEqual(

            identifiers,

            (
                (20, 1),
            )
        )


    def test_candidate_files_at_exact_boundary(self):

        identifiers = self.get_candidate_file_ids(

            position=(0.0, 0.0, 4.0),

            radius=3.0
        )

        self.assertEqual(

            identifiers,

            (

                (10, 0),

                (10, 1)
            )
        )


    def test_candidate_files_just_outside_boundary(self):

        identifiers = self.get_candidate_file_ids(

            position=(0.0, 0.0, 4.0),

            radius=2.99
        )

        self.assertEqual(
            identifiers,
            ()
        )


    def test_candidate_files_zero_radius_inside(self):

        identifiers = self.get_candidate_file_ids(

            position=(-5.0, 0.0, 4.0),

            radius=0.0
        )

        self.assertEqual(

            identifiers,

            (
                (10, 0),
            )
        )


    def test_candidate_files_zero_radius_on_boundary(self):

        identifiers = self.get_candidate_file_ids(

            position=(-3.0, 0.0, 4.0),

            radius=0.0
        )

        self.assertEqual(

            identifiers,

            (
                (10, 0),
            )
        )


    def test_candidate_files_zero_radius_outside(self):

        identifiers = self.get_candidate_file_ids(

            position=(0.0, 0.0, 4.0),

            radius=0.0
        )

        self.assertEqual(
            identifiers,
            ()
        )


    def test_candidate_files_above_monolith(self):

        identifiers = self.get_candidate_file_ids(

            position=(105.0, 50.0, 25.0),

            radius=5.0
        )

        self.assertEqual(

            identifiers,

            (
                (20, 1),
            )
        )


    def test_candidate_files_below_monolith(self):

        identifiers = self.get_candidate_file_ids(

            position=(95.0, 50.0, 5.0),

            radius=5.0
        )

        self.assertEqual(

            identifiers,

            (
                (20, 0),
            )
        )


    def test_candidate_files_high_above_environment(self):

        identifiers = self.get_candidate_file_ids(

            position=(0.0, 0.0, 1000.0),

            radius=25.0
        )

        self.assertEqual(
            identifiers,
            ()
        )


    def test_candidate_files_near_tall_monolith(self):

        placement = self.create_placement(

            dimensions=(4.0, 6.0, 100.0)
        )

        block = self.create_block(

            block_index=50,

            position=(100.0, 200.0, 10.0),

            files=(placement,)
        )

        layout = self.create_layout(

            blocks=(block,)
        )

        index = FileMetadataSpatialIndex(
            layout
        )

        identifiers = self.get_candidate_file_ids(

            position=(100.0, 200.0, 115.0),

            radius=5.0,

            index=index
        )

        self.assertEqual(

            identifiers,

            (
                (50, 0),
            )
        )


    def test_candidate_files_large_radius(self):

        identifiers = self.get_candidate_file_ids(

            position=(0.0, 0.0, 0.0),

            radius=1000.0
        )

        self.assertEqual(

            identifiers,

            self.index.get_file_ids()
        )


    def test_queries_against_empty_index(self):

        layout = self.create_layout(
            blocks=()
        )

        index = FileMetadataSpatialIndex(
            layout
        )

        self.assertEqual(

            index.get_candidate_blocks(

                position=(0.0, 0.0, 0.0),

                radius=25.0
            ),

            ()
        )

        self.assertEqual(

            index.get_candidate_files(

                position=(0.0, 0.0, 0.0),

                radius=25.0
            ),

            ()
        )


    def test_invalid_query_positions(self):

        positions = (

            None,

            1.0,

            (),

            (0.0, 0.0),

            (0.0, 0.0, 0.0, 0.0),

            (float("nan"), 0.0, 0.0),

            (0.0, float("inf"), 0.0),

            (0.0, 0.0, float("-inf")),

            (True, 0.0, 0.0),

            (0.0, "1.0", 0.0),

            (0.0, 0.0, None)
        )

        operations = (

            self.index.get_candidate_blocks,

            self.index.get_candidate_files
        )

        for operation in operations:

            for position in positions:

                with self.subTest(

                    operation=operation.__name__,

                    position=position
                ):

                    with self.assertRaises(ValueError):

                        operation(

                            position=position,

                            radius=25.0
                        )


    def test_invalid_query_radii(self):

        values = (

            -1.0,

            float("nan"),

            float("inf"),

            float("-inf"),

            True,

            False,

            None,

            "25.0",

            10 ** 1000
        )

        operations = (

            self.index.get_candidate_blocks,

            self.index.get_candidate_files
        )

        for operation in operations:

            for radius in values:

                with self.subTest(

                    operation=operation.__name__,

                    radius=radius
                ):

                    with self.assertRaises(ValueError):

                        operation(

                            position=(0.0, 0.0, 0.0),

                            radius=radius
                        )


    def test_invalid_query_against_empty_index(self):

        layout = self.create_layout(
            blocks=()
        )

        index = FileMetadataSpatialIndex(
            layout
        )

        operations = (

            index.get_candidate_blocks,

            index.get_candidate_files
        )

        for operation in operations:

            with self.assertRaises(ValueError):

                operation(

                    position=(0.0, 0.0, 0.0),

                    radius=-1.0
                )


    def test_query_accepts_integer_coordinates(self):

        identifiers = self.get_candidate_file_ids(

            position=(-5, 0, 4),

            radius=1
        )

        self.assertEqual(

            identifiers,

            (
                (10, 0),
            )
        )


    def test_query_accepts_list_coordinates(self):

        identifiers = self.get_candidate_file_ids(

            position=[-5.0, 0.0, 4.0],

            radius=1.0
        )

        self.assertEqual(

            identifiers,

            (
                (10, 0),
            )
        )


    def test_query_returns_cached_file_instances(self):

        candidates = self.index.get_candidate_files(

            position=(0.0, 0.0, 4.0),

            radius=25.0
        )

        for candidate in candidates:

            registered = self.index.get_file(
                candidate.file_id
            )

            self.assertIs(
                candidate,
                registered
            )


    def test_query_returns_cached_block_instances(self):

        candidates = self.index.get_candidate_blocks(

            position=(0.0, 0.0, 4.0),

            radius=25.0
        )

        for candidate in candidates:

            registered = self.index.get_block(
                candidate.block_index
            )

            self.assertIs(
                candidate,
                registered
            )


    def test_queries_do_not_reconstruct_bounds(self):

        with patch.object(

            FileSpatialBounds,

            "from_placement",

            side_effect=AssertionError(
                "File bounds must not be reconstructed."
            )
        ):

            with patch.object(

                FileSpatialBounds,

                "combine",

                side_effect=AssertionError(
                    "Block bounds must not be reconstructed."
                )
            ):

                for iteration in range(10):

                    self.index.get_candidate_blocks(

                        position=(0.0, 0.0, 4.0),

                        radius=25.0
                    )

                    self.index.get_candidate_files(

                        position=(0.0, 0.0, 4.0),

                        radius=25.0
                    )


    def test_queries_do_not_reconstruct_world_placements(self):

        with patch.object(

            PositionedCityBlock,

            "get_world_file_placements",

            side_effect=AssertionError(
                "World placements must not be reconstructed."
            )
        ):

            self.index.get_candidate_files(

                position=(0.0, 0.0, 4.0),

                radius=25.0
            )


    def test_queries_preserve_index_contents(self):

        original_blocks = self.index.get_blocks()

        original_files = self.index.get_files()

        for radius in (

            0.0,

            1.0,

            25.0,

            1000.0
        ):

            self.index.get_candidate_files(

                position=(0.0, 0.0, 4.0),

                radius=radius
            )

        for original, current in zip(

            original_blocks,

            self.index.get_blocks(),

            strict=True
        ):

            self.assertIs(
                original,
                current
            )

        for original, current in zip(

            original_files,

            self.index.get_files(),

            strict=True
        ):

            self.assertIs(
                original,
                current
            )


    def test_broad_phase_skips_distant_file_bounds(self):

        examined_bounds = []

        original_method = (
            FileSpatialBounds.intersects_sphere
        )

        def track_intersection(
            bounds,
            position,
            radius
        ):

            examined_bounds.append(
                bounds
            )

            return original_method(

                bounds,

                position,

                radius
            )

        with patch.object(

            FileSpatialBounds,

            "intersects_sphere",

            new=track_intersection
        ):

            candidates = self.index.get_candidate_files(

                position=(0.0, 0.0, 4.0),

                radius=25.0
            )

        self.assertEqual(
            len(candidates),
            2
        )

        self.assertEqual(
            len(examined_bounds),
            4
        )

        distant_block = self.index.get_block(
            20
        )

        self.assertTrue(

            any(

                bounds is distant_block.bounds

                for bounds in examined_bounds
            )
        )

        for indexed_file in distant_block.files:

            self.assertFalse(

                any(

                    bounds is indexed_file.bounds

                    for bounds in examined_bounds
                )
            )


    def test_repeated_queries_are_deterministic(self):

        expected = self.get_candidate_file_ids(

            position=(0.0, 0.0, 4.0),

            radius=25.0
        )

        for iteration in range(20):

            actual = self.get_candidate_file_ids(

                position=(0.0, 0.0, 4.0),

                radius=25.0
            )

            self.assertEqual(
                actual,
                expected
            )


    def test_rebuilding_index_preserves_identifiers(self):

        original_ids = self.index.get_file_ids()

        self.index.build_index()

        self.assertEqual(

            self.index.get_file_ids(),

            original_ids
        )

        self.assertEqual(
            self.index.file_count,
            4
        )


    def test_failed_rebuild_preserves_existing_index(self):

        original_blocks = self.index.get_blocks()

        original_files = self.index.get_files()

        with patch.object(

            self.index,

            "create_indexed_block",

            side_effect=RuntimeError(
                "Simulated construction failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                self.index.build_index()

        for original, current in zip(

            original_blocks,

            self.index.get_blocks(),

            strict=True
        ):

            self.assertIs(
                original,
                current
            )

        for original, current in zip(

            original_files,

            self.index.get_files(),

            strict=True
        ):

            self.assertIs(
                original,
                current
            )


    def test_spatial_query_matches_exhaustive_search(self):

        positions = (

            (0.0, 0.0, 4.0),

            (-5.0, 0.0, 4.0),

            (100.0, 50.0, 15.0),

            (105.0, 50.0, 25.0),

            (0.0, 0.0, 1000.0),

            (-100.0, -100.0, -100.0)
        )

        radii = (

            0.0,

            1.0,

            3.0,

            5.0,

            25.0,

            35.0,

            1000.0
        )

        for position in positions:

            for radius in radii:

                with self.subTest(

                    position=position,

                    radius=radius
                ):

                    expected = {

                        indexed_file.file_id

                        for indexed_file in self.index.get_files()

                        if indexed_file.bounds.intersects_sphere(

                            position=position,

                            radius=radius
                        )
                    }

                    actual = set(

                        self.get_candidate_file_ids(

                            position=position,

                            radius=radius
                        )
                    )

                    self.assertEqual(
                        actual,
                        expected
                    )


    def test_randomised_queries_match_exhaustive_search(self):

        generator = random.Random(
            42
        )

        blocks = []

        for block_index in range(100):

            grid_x = (
                block_index % 10
            )

            grid_y = (
                block_index // 10
            )

            block_position = (

                grid_x * 60.0 - 300.0,

                grid_y * 60.0 - 300.0,

                generator.uniform(-5.0, 5.0)
            )

            placements = []

            for file_index in range(20):

                placement = self.create_placement(

                    position=(

                        generator.uniform(-15.0, 15.0),

                        generator.uniform(-15.0, 15.0),

                        generator.uniform(0.0, 5.0)
                    ),

                    dimensions=(

                        generator.uniform(1.0, 5.0),

                        generator.uniform(1.0, 5.0),

                        generator.uniform(2.0, 30.0)
                    ),

                    name=f"File_{file_index}.pdf"
                )

                placements.append(
                    placement
                )

            block = self.create_block(

                block_index=block_index,

                position=block_position,

                files=placements
            )

            blocks.append(
                block
            )

        layout = self.create_layout(
            blocks=blocks
        )

        index = FileMetadataSpatialIndex(
            layout
        )

        self.assertEqual(
            index.block_count,
            100
        )

        self.assertEqual(
            index.file_count,
            2000
        )

        files = index.get_files()

        for iteration in range(100):

            position = (

                generator.uniform(-350.0, 350.0),

                generator.uniform(-350.0, 350.0),

                generator.uniform(-10.0, 100.0)
            )

            radius = generator.uniform(

                0.0,

                100.0
            )

            expected = set()

            for indexed_file in files:

                bounds = indexed_file.bounds

                x, y, z = position

                nearest_x = max(

                    bounds.minimum_x,

                    min(x, bounds.maximum_x)
                )

                nearest_y = max(

                    bounds.minimum_y,

                    min(y, bounds.maximum_y)
                )

                nearest_z = max(

                    bounds.minimum_z,

                    min(z, bounds.maximum_z)
                )

                nearest_point = (

                    nearest_x,

                    nearest_y,

                    nearest_z
                )

                distance = math.dist(

                    position,

                    nearest_point
                )

                if distance <= radius:

                    expected.add(
                        indexed_file.file_id
                    )

            candidates = index.get_candidate_files(

                position=position,

                radius=radius
            )

            actual = {

                indexed_file.file_id

                for indexed_file in candidates
            }

            with self.subTest(

                iteration=iteration,

                position=position,

                radius=radius
            ):

                self.assertEqual(
                    actual,
                    expected
                )

                self.assertEqual(
                    len(candidates),
                    len(actual)
                )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )