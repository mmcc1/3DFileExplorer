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

from spatial.file_metadata_policy import FileMetadataPolicy

from spatial.file_metadata_selector import (
    FileMetadataSelection,
    FileMetadataSelector
)

from spatial.file_metadata_spatial_index import (
    FileMetadataSpatialIndex
)

from spatial.file_visual_properties import FileVisualProperties


class FileMetadataSelectionTests(unittest.TestCase):

    def create_selection(self):

        return FileMetadataSelection(

            desired_file_ids=(
                (0, 0),
                (0, 1),
                (0, 2)
            ),

            creation_file_ids=(
                (0, 2),
            ),

            release_file_ids=(
                (0, 3),
            ),

            retained_file_ids=(
                (0, 0),
                (0, 1)
            ),

            current_materialised_count=3
        )


    def test_selection_counts(self):

        selection = self.create_selection()

        self.assertEqual(
            selection.desired_count,
            3
        )

        self.assertEqual(
            selection.creation_count,
            1
        )

        self.assertEqual(
            selection.release_count,
            1
        )

        self.assertEqual(
            selection.retained_count,
            2
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_selection_has_changes(self):

        selection = self.create_selection()

        self.assertTrue(
            selection.has_changes
        )


    def test_selection_without_changes(self):

        selection = FileMetadataSelection(

            desired_file_ids=((0, 0),),

            creation_file_ids=(),

            release_file_ids=(),

            retained_file_ids=((0, 0),),

            current_materialised_count=1
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_selection_is_immutable(self):

        selection = self.create_selection()

        with self.assertRaises(
            FrozenInstanceError
        ):

            selection.creation_file_ids = ()


class FileMetadataSelectorTests(unittest.TestCase):

    def setUp(self):

        self.camera_position = (
            0.0,
            0.0,
            1.0
        )

        self.policy = FileMetadataPolicy(

            activation_distance=25.0,

            release_distance=35.0,

            maximum_materialised_metadata=64,

            maximum_creations_per_update=1,

            maximum_releases_per_update=8,

            update_interval_seconds=0.1
        )

        self.metadata = FileMetadata(

            name="Example.pdf",

            size_bytes=2048,

            created_at=datetime(2026, 1, 1),

            modified_at=datetime(2026, 2, 1)
        )


    def create_placement(
        self,
        position,
        dimensions=(2.0, 2.0, 2.0)
    ):

        width, depth, height = dimensions

        properties = FileVisualProperties(

            width=width,

            depth=depth,

            height=height,

            colour=(0.0, 0.8, 1.0, 1.0)
        )

        return FilePlacement(

            metadata=self.metadata,

            visual_properties=properties,

            position=position
        )


    def create_distance_placement(
        self,
        distance
    ):

        # With a width of two units, the nearest face
        # is exactly the requested distance from the camera.

        position = (

            distance + 1.0,

            0.0,

            0.0
        )

        return self.create_placement(
            position=position
        )


    def create_block(
        self,
        block_index,
        placements,
        position=(0.0, 0.0, 0.0)
    ):

        block = CityBlock(

            block_index=block_index,

            width=100.0,

            depth=100.0,

            files=tuple(placements)
        )

        return PositionedCityBlock(

            block=block,

            grid_x=block_index,

            grid_y=0,

            position=position
        )


    def create_index(
        self,
        blocks
    ):

        layout = CityLayout(

            blocks=tuple(blocks),

            streets=(),

            bounds=EnvironmentBounds(

                minimum_x=-100000.0,

                maximum_x=100000.0,

                minimum_y=-100000.0,

                maximum_y=100000.0
            ),

            ring_count=100
        )

        return FileMetadataSpatialIndex(
            layout
        )


    def create_distance_index(
        self,
        distances
    ):

        placements = tuple(

            self.create_distance_placement(
                distance
            )

            for distance in distances
        )

        block = self.create_block(

            block_index=0,

            placements=placements
        )

        return self.create_index(
            (block,)
        )


    def create_selector(
        self,
        distances,
        policy=None
    ):

        index = self.create_distance_index(
            distances
        )

        if policy is None:

            policy = self.policy

        return FileMetadataSelector(

            spatial_index=index,

            policy=policy
        )


    def select(
        self,
        distances,
        materialised_file_ids=(),
        camera_position=None,
        policy=None
    ):

        if camera_position is None:

            camera_position = self.camera_position

        selector = self.create_selector(

            distances,

            policy=policy
        )

        return selector.select(

            camera_position=camera_position,

            materialised_file_ids=materialised_file_ids
        )


    def test_default_policy(self):

        index = self.create_index(
            ()
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        self.assertEqual(
            selector.policy,
            FileMetadataPolicy()
        )


    def test_custom_policy_is_retained(self):

        selector = self.create_selector(
            ()
        )

        self.assertIs(
            selector.policy,
            self.policy
        )


    def test_spatial_index_is_retained(self):

        index = self.create_index(
            ()
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        self.assertIs(
            selector.spatial_index,
            index
        )


    def test_invalid_spatial_index(self):

        with self.assertRaises(TypeError):

            FileMetadataSelector(
                spatial_index=None
            )


    def test_invalid_policy(self):

        with self.assertRaises(ValueError):

            self.create_selector(

                (),

                policy={}
            )


    def test_empty_index(self):

        index = self.create_index(
            ()
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        selection = selector.select(
            camera_position=self.camera_position
        )

        self.assertEqual(
            selection.desired_file_ids,
            ()
        )

        self.assertEqual(
            selection.creation_file_ids,
            ()
        )

        self.assertEqual(
            selection.release_file_ids,
            ()
        )

        self.assertEqual(
            selection.retained_file_ids,
            ()
        )

        self.assertEqual(
            selection.projected_materialised_count,
            0
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_invalid_camera_position(self):

        selector = self.create_selector(
            (10.0,)
        )

        positions = (

            None,

            (),

            (0, 0),

            (0, 0, 0, 0),

            (True, 0, 0),

            ("0", 0, 0),

            (float("nan"), 0, 0),

            (float("inf"), 0, 0),

            (float("-inf"), 0, 0),

            (10 ** 1000, 0, 0)
        )

        for position in positions:

            with self.subTest(position=position):

                with self.assertRaises(ValueError):

                    selector.select(
                        camera_position=position
                    )


    def test_list_camera_position(self):

        selection = self.select(

            distances=(10.0,),

            camera_position=[0, 0, 1]
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_invalid_materialised_collection(self):

        selector = self.create_selector(
            (10.0,)
        )

        for value in (None, 1, 1.0):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    selector.select(

                        camera_position=self.camera_position,

                        materialised_file_ids=value
                    )


    def test_invalid_materialised_file_identifier(self):

        selector = self.create_selector(
            (10.0,)
        )

        values = (

            None,

            0,

            (),

            (0,),

            (0, 0, 0),

            [0, 0],

            (-1, 0),

            (0, -1),

            (True, 0),

            (0, False),

            (0.0, 0),

            (0, "0")
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    selector.select(

                        camera_position=self.camera_position,

                        materialised_file_ids=(value,)
                    )


    def test_unknown_materialised_file(self):

        with self.assertRaisesRegex(

            ValueError,

            "Unknown materialised file ID"
        ):

            self.select(

                distances=(10.0,),

                materialised_file_ids=((0, 99),)
            )


    def test_unknown_materialised_block(self):

        with self.assertRaisesRegex(

            ValueError,

            "Unknown materialised file ID"
        ):

            self.select(

                distances=(10.0,),

                materialised_file_ids=((99, 0),)
            )


    def test_duplicate_materialised_file(self):

        with self.assertRaisesRegex(

            ValueError,

            "Duplicate materialised file ID"
        ):

            self.select(

                distances=(10.0,),

                materialised_file_ids=(

                    (0, 0),

                    (0, 0)
                )
            )


    def test_generator_materialised_input(self):

        identifiers = (

            (0, index)

            for index in range(3)
        )

        selection = self.select(

            distances=(5.0, 10.0, 15.0),

            materialised_file_ids=identifiers
        )

        self.assertEqual(

            selection.retained_file_ids,

            (

                (0, 0),

                (0, 1),

                (0, 2)
            )
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_file_at_camera_position(self):

        selection = self.select(
            distances=(0.0,)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_inside_activation_distance(self):

        selection = self.select(
            distances=(24.9,)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_activation_boundary_is_inclusive(self):

        selection = self.select(
            distances=(25.0,)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_outside_activation_distance(self):

        selection = self.select(
            distances=(25.1,)
        )

        self.assertEqual(
            selection.desired_file_ids,
            ()
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_materialised_file_inside_activation_distance(self):

        selection = self.select(

            distances=(10.0,),

            materialised_file_ids=((0, 0),)
        )

        self.assertEqual(
            selection.retained_file_ids,
            ((0, 0),)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_materialised_file_inside_hysteresis_range(self):

        selection = self.select(

            distances=(30.0,),

            materialised_file_ids=((0, 0),)
        )

        self.assertEqual(
            selection.desired_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            selection.retained_file_ids,
            ((0, 0),)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_unmaterialised_file_inside_hysteresis_range(self):

        selection = self.select(
            distances=(30.0,)
        )

        self.assertEqual(
            selection.desired_file_ids,
            ()
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_release_boundary_is_inclusive(self):

        selection = self.select(

            distances=(35.0,),

            materialised_file_ids=((0, 0),)
        )

        self.assertEqual(
            selection.retained_file_ids,
            ((0, 0),)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_outside_release_distance(self):

        selection = self.select(

            distances=(35.1,),

            materialised_file_ids=((0, 0),)
        )

        self.assertEqual(
            selection.release_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            0
        )


    def test_nearest_file_is_created_first(self):

        selection = self.select(
            distances=(20.0, 5.0, 15.0)
        )

        self.assertEqual(

            selection.desired_file_ids,

            (

                (0, 1),

                (0, 2),

                (0, 0)
            )
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 1),)
        )


    def test_equal_distance_prefers_materialised_file(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=1,

            maximum_releases_per_update=1
        )

        selection = self.select(

            distances=(10.0, 10.0),

            materialised_file_ids=((0, 1),),

            policy=policy
        )

        self.assertEqual(
            selection.desired_file_ids,
            ((0, 1),)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_equal_distance_uses_file_identifier(self):

        selection = self.select(
            distances=(10.0, 10.0, 10.0)
        )

        self.assertEqual(

            selection.desired_file_ids,

            (

                (0, 0),

                (0, 1),

                (0, 2)
            )
        )


    def test_equal_distance_uses_composite_identifier(self):

        first = self.create_block(

            block_index=20,

            placements=(

                self.create_distance_placement(10.0),

                self.create_distance_placement(10.0)
            )
        )

        second = self.create_block(

            block_index=10,

            placements=(

                self.create_distance_placement(10.0),
            )
        )

        index = self.create_index(

            (

                first,

                second
            )
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        selection = selector.select(
            camera_position=self.camera_position
        )

        self.assertEqual(

            selection.desired_file_ids,

            (

                (10, 0),

                (20, 0),

                (20, 1)
            )
        )


    def test_desired_residency_limit(self):

        selection = self.select(
            distances=(10.0,) * 100
        )

        self.assertEqual(
            selection.desired_count,
            64
        )

        self.assertEqual(

            selection.desired_file_ids,

            tuple(

                (0, index)

                for index in range(64)
            )
        )


    def test_creation_operation_limit(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=3
        )

        selection = self.select(

            distances=(10.0,) * 10,

            policy=policy
        )

        self.assertEqual(

            selection.creation_file_ids,

            (

                (0, 0),

                (0, 1),

                (0, 2)
            )
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_release_operation_limit(self):

        distances = tuple(

            100.0 + index

            for index in range(10)
        )

        materialised = tuple(

            (0, index)

            for index in range(10)
        )

        selection = self.select(

            distances=distances,

            materialised_file_ids=materialised
        )

        self.assertEqual(

            selection.release_file_ids,

            tuple(

                (0, index)

                for index in range(9, 1, -1)
            )
        )

        self.assertEqual(

            selection.retained_file_ids,

            (

                (0, 0),

                (0, 1)
            )
        )

        self.assertEqual(
            selection.projected_materialised_count,
            2
        )


    def test_equal_release_distances_use_file_identifier(self):

        selection = self.select(

            distances=(100.0, 100.0, 100.0),

            materialised_file_ids=(

                (0, 2),

                (0, 0),

                (0, 1)
            )
        )

        self.assertEqual(

            selection.release_file_ids,

            (

                (0, 0),

                (0, 1),

                (0, 2)
            )
        )


    def test_nearer_file_displaces_resident_file(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=2,

            maximum_releases_per_update=1
        )

        selection = self.select(

            distances=(10.0, 30.0, 20.0),

            materialised_file_ids=(

                (0, 0),

                (0, 1)
            ),

            policy=policy
        )

        self.assertEqual(

            selection.desired_file_ids,

            (

                (0, 0),

                (0, 2)
            )
        )

        self.assertEqual(
            selection.release_file_ids,
            ((0, 1),)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 2),)
        )

        self.assertEqual(
            selection.retained_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            2
        )


    def test_full_residency_without_displacement(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=2,

            maximum_releases_per_update=1
        )

        selection = self.select(

            distances=(5.0, 10.0, 15.0),

            materialised_file_ids=(

                (0, 0),

                (0, 1)
            ),

            policy=policy
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_creation_is_limited_by_available_capacity(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=3,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        selection = self.select(

            distances=(5.0, 10.0, 15.0, 20.0),

            materialised_file_ids=(

                (0, 0),

                (0, 1)
            ),

            policy=policy
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 2),)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_creation_uses_scheduled_release_capacity(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=3,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        selection = self.select(

            distances=(

                100.0,

                110.0,

                120.0,

                5.0,

                10.0,

                15.0
            ),

            materialised_file_ids=(

                (0, 0),

                (0, 1),

                (0, 2)
            ),

            policy=policy
        )

        self.assertEqual(
            selection.release_file_ids,
            ((0, 2),)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 3),)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_exceeded_residency_limit_prevents_creation(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=2,

            maximum_creations_per_update=2,

            maximum_releases_per_update=1
        )

        selection = self.select(

            distances=(

                100.0,

                110.0,

                120.0,

                130.0,

                5.0
            ),

            materialised_file_ids=(

                (0, 0),

                (0, 1),

                (0, 2),

                (0, 3)
            ),

            policy=policy
        )

        self.assertEqual(
            selection.release_file_ids,
            ((0, 3),)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ()
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_camera_above_tall_monolith(self):

        placement = self.create_placement(

            position=(0.0, 0.0, 0.0),

            dimensions=(4.0, 4.0, 100.0)
        )

        block = self.create_block(

            block_index=0,

            placements=(placement,)
        )

        index = self.create_index(
            (block,)
        )

        selector = FileMetadataSelector(

            spatial_index=index,

            policy=self.policy
        )

        selection = selector.select(
            camera_position=(0.0, 0.0, 125.0)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_camera_outside_vertical_activation_distance(self):

        placement = self.create_placement(

            position=(0.0, 0.0, 0.0),

            dimensions=(4.0, 4.0, 100.0)
        )

        block = self.create_block(

            block_index=0,

            placements=(placement,)
        )

        index = self.create_index(
            (block,)
        )

        selector = FileMetadataSelector(

            spatial_index=index,

            policy=self.policy
        )

        selection = selector.select(
            camera_position=(0.0, 0.0, 125.1)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_camera_inside_monolith(self):

        selection = self.select(

            distances=(0.0,),

            camera_position=(1.0, 0.0, 1.0)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_three_dimensional_activation_boundary(self):

        placement = self.create_placement(
            position=(16.0, 21.0, 0.0)
        )

        block = self.create_block(

            block_index=0,

            placements=(placement,)
        )

        index = self.create_index(
            (block,)
        )

        selector = FileMetadataSelector(

            spatial_index=index,

            policy=self.policy
        )

        selection = selector.select(
            camera_position=self.camera_position
        )

        # Nearest point has horizontal offsets 15 and 20.
        # The resulting distance is exactly 25.

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_translated_city_block(self):

        placement = self.create_placement(
            position=(11.0, 0.0, 0.0)
        )

        block = self.create_block(

            block_index=10,

            placements=(placement,),

            position=(100.0, 200.0, 50.0)
        )

        index = self.create_index(
            (block,)
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        selection = selector.select(
            camera_position=(100.0, 200.0, 51.0)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((10, 0),)
        )


    def test_negative_coordinates(self):

        placement = self.create_placement(
            position=(-11.0, 0.0, 0.0)
        )

        block = self.create_block(

            block_index=0,

            placements=(placement,)
        )

        index = self.create_index(
            (block,)
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        selection = selector.select(
            camera_position=self.camera_position
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )


    def test_extreme_camera_coordinates(self):

        selection = self.select(

            distances=(10.0,),

            camera_position=(1e308, 1e308, 1e308),

            materialised_file_ids=((0, 0),)
        )

        self.assertEqual(
            selection.release_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ()
        )


    def test_rapid_movement_between_city_blocks(self):

        first = self.create_block(

            block_index=10,

            placements=(

                self.create_distance_placement(5.0),
            )
        )

        second = self.create_block(

            block_index=20,

            placements=(

                self.create_distance_placement(5.0),
            ),

            position=(1000.0, 0.0, 0.0)
        )

        index = self.create_index(
            (first, second)
        )

        selector = FileMetadataSelector(
            spatial_index=index
        )

        selection = selector.select(

            camera_position=(1000.0, 0.0, 1.0),

            materialised_file_ids=((10, 0),)
        )

        self.assertEqual(
            selection.release_file_ids,
            ((10, 0),)
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((20, 0),)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            1
        )


    def test_resident_file_is_not_evaluated_twice(self):

        selector = self.create_selector(
            (10.0,)
        )

        with patch.object(

            selector,

            "calculate_distance",

            wraps=selector.calculate_distance
        ) as calculate_distance:

            selector.select(

                camera_position=self.camera_position,

                materialised_file_ids=((0, 0),)
            )

        self.assertEqual(
            calculate_distance.call_count,
            1
        )


    def test_only_activation_radius_is_queried(self):

        selector = self.create_selector(
            (10.0, 30.0, 100.0)
        )

        index = selector.spatial_index

        with patch.object(

            index,

            "get_candidate_files",

            wraps=index.get_candidate_files
        ) as query:

            selector.select(

                camera_position=self.camera_position,

                materialised_file_ids=(

                    (0, 1),

                    (0, 2)
                )
            )

        query.assert_called_once_with(

            position=self.camera_position,

            radius=self.policy.activation_distance
        )


    def test_selector_does_not_enumerate_all_files(self):

        selector = self.create_selector(
            (10.0, 30.0, 100.0)
        )

        index = selector.spatial_index

        with patch.object(

            index,

            "get_files",

            side_effect=AssertionError(
                "Exhaustive file enumeration is not permitted."
            )
        ):

            with patch.object(

                index,

                "get_file_ids",

                side_effect=AssertionError(
                    "Exhaustive identifier enumeration is not permitted."
                )
            ):

                selection = selector.select(

                    camera_position=self.camera_position,

                    materialised_file_ids=((0, 2),)
                )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            selection.release_file_ids,
            ((0, 2),)
        )


    def test_selection_is_independent_of_resident_input_order(self):

        selector = self.create_selector(
            (10.0, 20.0, 100.0, 110.0)
        )

        identifiers = (

            (0, 1),

            (0, 2),

            (0, 3)
        )

        first = selector.select(

            camera_position=self.camera_position,

            materialised_file_ids=identifiers
        )

        second = selector.select(

            camera_position=self.camera_position,

            materialised_file_ids=reversed(
                identifiers
            )
        )

        self.assertEqual(
            first,
            second
        )


    def test_selection_does_not_modify_resident_collection(self):

        identifiers = [

            (0, 0),

            (0, 1)
        ]

        original = identifiers.copy()

        self.select(

            distances=(10.0, 100.0),

            materialised_file_ids=identifiers
        )

        self.assertEqual(
            identifiers,
            original
        )


    def test_repeated_selection_is_deterministic(self):

        selector = self.create_selector(
            (5.0, 10.0, 100.0)
        )

        first = selector.select(

            camera_position=self.camera_position,

            materialised_file_ids=((0, 2),)
        )

        for iteration in range(10):

            selection = selector.select(

                camera_position=self.camera_position,

                materialised_file_ids=((0, 2),)
            )

            self.assertEqual(
                selection,
                first
            )


    def test_hysteresis_prevents_boundary_churn(self):

        selector = self.create_selector(
            (25.0,)
        )

        file_id = (0, 0)

        selection = selector.select(
            camera_position=self.camera_position
        )

        self.assertEqual(
            selection.creation_file_ids,
            (file_id,)
        )

        positions = (

            (-1.0, 0.0, 1.0),

            (1.0, 0.0, 1.0),

            (-5.0, 0.0, 1.0),

            (5.0, 0.0, 1.0),

            (-10.0, 0.0, 1.0)
        )

        for position in positions:

            with self.subTest(position=position):

                selection = selector.select(

                    camera_position=position,

                    materialised_file_ids=(file_id,)
                )

                self.assertFalse(
                    selection.has_changes
                )

        selection = selector.select(

            camera_position=(-10.1, 0.0, 1.0),

            materialised_file_ids=(file_id,)
        )

        self.assertEqual(
            selection.release_file_ids,
            (file_id,)
        )

        selection = selector.select(
            camera_position=(-5.0, 0.0, 1.0)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_repeated_updates_converge_to_desired_residency(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=4,

            maximum_creations_per_update=1,

            maximum_releases_per_update=2
        )

        selector = self.create_selector(

            distances=(

                0.0,

                5.0,

                10.0,

                15.0,

                20.0,

                25.0,

                30.0,

                35.0
            ),

            policy=policy
        )

        materialised = {

            (0, index)

            for index in range(4, 8)
        }

        for iteration in range(10):

            selection = selector.select(

                camera_position=self.camera_position,

                materialised_file_ids=materialised
            )

            materialised.difference_update(
                selection.release_file_ids
            )

            materialised.update(
                selection.creation_file_ids
            )

            self.assertLessEqual(

                len(materialised),

                policy.maximum_materialised_metadata
            )

            self.assertEqual(

                len(materialised),

                selection.projected_materialised_count
            )

            if not selection.has_changes:

                break

        final_selection = selector.select(

            camera_position=self.camera_position,

            materialised_file_ids=materialised
        )

        expected = tuple(

            (0, index)

            for index in range(4)
        )

        self.assertEqual(
            final_selection.desired_file_ids,
            expected
        )

        self.assertEqual(
            final_selection.retained_file_ids,
            expected
        )

        self.assertFalse(
            final_selection.has_changes
        )


    def test_over_capacity_residency_converges(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=2,

            maximum_creations_per_update=1,

            maximum_releases_per_update=1
        )

        selector = self.create_selector(

            distances=(

                5.0,

                10.0,

                100.0,

                110.0,

                120.0,

                130.0
            ),

            policy=policy
        )

        materialised = {

            (0, index)

            for index in range(2, 6)
        }

        for iteration in range(10):

            previous_count = len(
                materialised
            )

            selection = selector.select(

                camera_position=self.camera_position,

                materialised_file_ids=materialised
            )

            materialised.difference_update(
                selection.release_file_ids
            )

            materialised.update(
                selection.creation_file_ids
            )

            if previous_count > policy.maximum_materialised_metadata:

                self.assertLess(

                    len(materialised),

                    previous_count
                )

            self.assertEqual(

                len(materialised),

                selection.projected_materialised_count
            )

            if not selection.has_changes:

                break

        self.assertEqual(

            materialised,

            {

                (0, 0),

                (0, 1)
            }
        )


    def test_large_environment_avoids_exhaustive_distance_calculation(self):

        blocks = []

        for block_index in range(500):

            placements = tuple(

                self.create_distance_placement(
                    float(file_index)
                )

                for file_index in range(20)
            )

            block = self.create_block(

                block_index=block_index,

                placements=placements,

                position=(

                    block_index * 100.0,

                    0.0,

                    0.0
                )
            )

            blocks.append(
                block
            )

        index = self.create_index(
            blocks
        )

        selector = FileMetadataSelector(

            spatial_index=index,

            policy=self.policy
        )

        self.assertEqual(
            index.file_count,
            10000
        )

        with patch.object(

            selector,

            "calculate_distance",

            wraps=selector.calculate_distance
        ) as calculate_distance:

            selection = selector.select(

                camera_position=self.camera_position,

                materialised_file_ids=((499, 0),)
            )

        self.assertEqual(
            calculate_distance.call_count,
            21
        )

        self.assertEqual(
            selection.desired_count,
            20
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            selection.release_file_ids,
            ((499, 0),)
        )


    def test_randomised_selection_matches_exhaustive_reference(self):

        generator = random.Random(
            42
        )

        blocks = []

        for block_index in range(100):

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
                    )
                )

                placements.append(
                    placement
                )

            block = self.create_block(

                block_index=block_index,

                placements=placements,

                position=(

                    (block_index % 10) * 40.0 - 200.0,

                    (block_index // 10) * 40.0 - 200.0,

                    generator.uniform(-5.0, 5.0)
                )
            )

            blocks.append(
                block
            )

        index = self.create_index(
            blocks
        )

        policy = replace(

            self.policy,

            maximum_materialised_metadata=16,

            maximum_creations_per_update=3,

            maximum_releases_per_update=4
        )

        selector = FileMetadataSelector(

            spatial_index=index,

            policy=policy
        )

        files = index.get_files()

        identifiers = index.get_file_ids()

        materialised = set()

        for iteration in range(100):

            if iteration % 10 == 0:

                materialised = set(

                    generator.sample(

                        identifiers,

                        generator.randint(0, 32)
                    )
                )

            camera_position = (

                generator.uniform(-220.0, 220.0),

                generator.uniform(-220.0, 220.0),

                generator.uniform(-10.0, 60.0)
            )

            distances = {}

            eligible = []

            for indexed_file in files:

                file_id = indexed_file.file_id

                bounds = indexed_file.bounds

                x, y, z = camera_position

                dx = max(

                    bounds.minimum_x - x,

                    0.0,

                    x - bounds.maximum_x
                )

                dy = max(

                    bounds.minimum_y - y,

                    0.0,

                    y - bounds.maximum_y
                )

                dz = max(

                    bounds.minimum_z - z,

                    0.0,

                    z - bounds.maximum_z
                )

                distance = math.hypot(

                    dx,

                    dy,

                    dz
                )

                distances[file_id] = distance

                if file_id in materialised:

                    threshold = policy.release_distance

                else:

                    threshold = policy.activation_distance

                if distance <= threshold:

                    eligible.append(
                        file_id
                    )

            eligible.sort(
                key=lambda file_id: (

                    distances[file_id],

                    file_id not in materialised,

                    file_id
                )
            )

            expected_desired = tuple(

                eligible[
                    :policy.maximum_materialised_metadata
                ]
            )

            desired_ids = set(
                expected_desired
            )

            release_candidates = sorted(

                materialised - desired_ids,

                key=lambda file_id: (

                    -distances[file_id],

                    file_id
                )
            )

            expected_releases = tuple(

                release_candidates[
                    :policy.maximum_releases_per_update
                ]
            )

            expected_retained = tuple(
                sorted(

                    materialised

                    - set(expected_releases)
                )
            )

            capacity = max(

                0,

                policy.maximum_materialised_metadata

                - len(expected_retained)
            )

            creation_limit = min(

                capacity,

                policy.maximum_creations_per_update
            )

            expected_creations = tuple(

                file_id

                for file_id in expected_desired

                if file_id not in materialised
            )[:creation_limit]

            selection = selector.select(

                camera_position=camera_position,

                materialised_file_ids=materialised
            )

            with self.subTest(
                iteration=iteration
            ):

                self.assertEqual(

                    selection.desired_file_ids,

                    expected_desired
                )

                self.assertEqual(

                    selection.release_file_ids,

                    expected_releases
                )

                self.assertEqual(

                    selection.retained_file_ids,

                    expected_retained
                )

                self.assertEqual(

                    selection.creation_file_ids,

                    expected_creations
                )

                self.assertEqual(

                    selection.current_materialised_count,

                    len(materialised)
                )

                creation_ids = set(
                    selection.creation_file_ids
                )

                release_ids = set(
                    selection.release_file_ids
                )

                retained_ids = set(
                    selection.retained_file_ids
                )

                self.assertTrue(
                    creation_ids.isdisjoint(release_ids)
                )

                self.assertTrue(
                    creation_ids.isdisjoint(retained_ids)
                )

                self.assertTrue(
                    release_ids.isdisjoint(retained_ids)
                )

                materialised.difference_update(
                    release_ids
                )

                materialised.update(
                    creation_ids
                )

                self.assertEqual(

                    len(materialised),

                    selection.projected_materialised_count
                )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )