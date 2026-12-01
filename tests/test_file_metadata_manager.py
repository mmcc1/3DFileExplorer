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

import unittest

from dataclasses import replace

from datetime import datetime

from unittest.mock import patch

from panda3d.core import NodePath
from panda3d.core import Texture

from layout.city_block import CityBlock
from layout.city_layout import CityLayout
from layout.environment_bounds import EnvironmentBounds
from layout.file_placement import FilePlacement
from layout.positioned_city_block import PositionedCityBlock

from models.file_metadata import FileMetadata

from rendering.batched_file_renderer import BatchedFileRenderer

from rendering.file_metadata_manager import (
    FileMetadataManager,
    FileMetadataStatistics
)

from rendering.file_metadata_surface import FileMetadataSurface

from spatial.file_metadata_policy import FileMetadataPolicy
from spatial.file_visual_properties import FileVisualProperties


class FileMetadataStatisticsTests(unittest.TestCase):

    def test_default_statistics(self):

        statistics = FileMetadataStatistics()

        self.assertEqual(
            statistics.creation_attempt_count,
            0
        )

        self.assertEqual(
            statistics.release_attempt_count,
            0
        )

        self.assertEqual(
            statistics.average_creation_duration,
            0.0
        )

        self.assertEqual(
            statistics.average_release_duration,
            0.0
        )

        self.assertEqual(
            statistics.average_update_duration,
            0.0
        )


    def test_creation_attempt_count(self):

        statistics = FileMetadataStatistics(

            successful_creations=3,

            creation_failures=2
        )

        self.assertEqual(
            statistics.creation_attempt_count,
            5
        )


    def test_release_attempt_count(self):

        statistics = FileMetadataStatistics(

            successful_releases=4,

            release_failures=2
        )

        self.assertEqual(
            statistics.release_attempt_count,
            6
        )


    def test_average_creation_duration(self):

        statistics = FileMetadataStatistics(

            successful_creations=3,

            creation_failures=1,

            total_creation_duration=8.0
        )

        self.assertEqual(
            statistics.average_creation_duration,
            2.0
        )


    def test_average_release_duration(self):

        statistics = FileMetadataStatistics(

            successful_releases=3,

            release_failures=1,

            total_release_duration=4.0
        )

        self.assertEqual(
            statistics.average_release_duration,
            1.0
        )


    def test_average_update_duration(self):

        statistics = FileMetadataStatistics(

            completed_updates=4,

            total_update_duration=2.0
        )

        self.assertEqual(
            statistics.average_update_duration,
            0.5
        )


class FileMetadataManagerTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.renderers = []

        self.managers = []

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

        vertical_patch = patch(

            "rendering.file_metadata_surface."
            "FileMetadataTexture.create_vertical_texture",

            autospec=True,

            side_effect=self.create_test_texture
        )

        top_patch = patch(

            "rendering.file_metadata_surface."
            "FileMetadataTexture.create_top_texture",

            autospec=True,

            side_effect=self.create_test_texture
        )

        self.vertical_texture_mock = vertical_patch.start()

        self.top_texture_mock = top_patch.start()

        self.addCleanup(
            vertical_patch.stop
        )

        self.addCleanup(
            top_patch.stop
        )


    def tearDown(self):

        try:

            for manager in reversed(self.managers):

                manager.destroy()

        finally:

            try:

                for renderer in reversed(self.renderers):

                    renderer.destroy()

            finally:

                self.root.removeNode()


    @staticmethod
    def create_test_texture(
        texture_generator
    ):

        texture = Texture(
            "test_metadata_texture"
        )

        texture.setup2dTexture(

            2,

            2,

            Texture.T_unsigned_byte,

            Texture.F_rgb8
        )

        texture.setRamImageAs(

            bytes([255] * 12),

            "RGB"
        )

        return texture


    def create_placement(
        self,
        position
    ):

        properties = FileVisualProperties(

            width=2.0,

            depth=2.0,

            height=2.0,

            colour=(0.0, 0.8, 1.0, 1.0)
        )

        return FilePlacement(

            metadata=self.metadata,

            visual_properties=properties,

            position=position
        )


    def create_block(
        self,
        block_index,
        distances,
        position=(0.0, 0.0, 0.0)
    ):

        placements = tuple(

            self.create_placement(

                position=(

                    distance + 1.0,

                    0.0,

                    0.0
                )
            )

            for distance in distances
        )

        block = CityBlock(

            block_index=block_index,

            width=100.0,

            depth=100.0,

            files=placements
        )

        return PositionedCityBlock(

            block=block,

            grid_x=block_index,

            grid_y=0,

            position=position
        )


    def create_renderer(
        self,
        blocks,
        surface_brightness=0.08
    ):

        layout = CityLayout(

            blocks=tuple(blocks),

            streets=(),

            bounds=EnvironmentBounds(

                minimum_x=-10000.0,

                maximum_x=10000.0,

                minimum_y=-10000.0,

                maximum_y=10000.0
            ),

            ring_count=100
        )

        renderer = BatchedFileRenderer(

            parent=self.root,

            city_layout=layout,

            surface_brightness=surface_brightness
        )

        self.renderers.append(
            renderer
        )

        return renderer


    def create_manager(
        self,
        distances=(5.0, 10.0, 15.0),
        policy=None,
        renderer=None
    ):

        if renderer is None:

            block = self.create_block(

                block_index=0,

                distances=distances
            )

            renderer = self.create_renderer(
                (block,)
            )

        if policy is None:

            policy = self.policy

        manager = FileMetadataManager(

            file_renderer=renderer,

            policy=policy
        )

        self.managers.append(
            manager
        )

        return manager


    def update_manager(
        self,
        manager,
        current_time=0.0,
        camera_position=None
    ):

        if camera_position is None:

            camera_position = self.camera_position

        return manager.update(

            camera_position=camera_position,

            current_time=current_time
        )


    def test_default_policy(self):

        renderer = self.create_renderer(
            ()
        )

        manager = FileMetadataManager(
            file_renderer=renderer
        )

        self.managers.append(
            manager
        )

        self.assertEqual(
            manager.policy,
            FileMetadataPolicy()
        )


    def test_custom_policy(self):

        manager = self.create_manager(
            policy=self.policy
        )

        self.assertIs(
            manager.policy,
            self.policy
        )


    def test_invalid_renderer(self):

        with self.assertRaises(TypeError):

            FileMetadataManager(
                file_renderer=None
            )


    def test_unmaterialised_renderer(self):

        renderer = self.create_renderer(
            ()
        )

        renderer.destroy()

        with self.assertRaises(ValueError):

            FileMetadataManager(
                file_renderer=renderer
            )


    def test_invalid_policy(self):

        with self.assertRaises(ValueError):

            self.create_manager(
                policy={}
            )


    def test_initial_state(self):

        manager = self.create_manager()

        self.assertEqual(
            manager.file_count,
            3
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )

        self.assertEqual(
            manager.materialised_metadata_count,
            0
        )

        self.assertEqual(
            manager.visible_metadata_count,
            0
        )

        self.assertEqual(
            manager.available_capacity,
            64
        )

        self.assertIsNone(
            manager.last_selection
        )

        self.assertIsNone(
            manager.last_update_time
        )

        self.assertFalse(
            manager.is_destroyed
        )

        self.vertical_texture_mock.assert_not_called()

        self.top_texture_mock.assert_not_called()


    def test_empty_environment(self):

        renderer = self.create_renderer(
            ()
        )

        manager = self.create_manager(
            renderer=renderer
        )

        selection = self.update_manager(
            manager
        )

        self.assertEqual(
            manager.file_count,
            0
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_index_uses_renderer_layout(self):

        manager = self.create_manager()

        self.assertIs(

            manager.spatial_index.city_layout,

            manager.file_renderer.city_layout
        )


    def test_first_update_creates_metadata(self):

        manager = self.create_manager()

        selection = self.update_manager(
            manager
        )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 0),)
        )

        self.assertEqual(
            manager.get_materialised_file_ids(),
            ((0, 0),)
        )

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )

        self.assertEqual(
            manager.visible_metadata_count,
            1
        )

        self.assertEqual(
            manager.available_capacity,
            63
        )

        self.assertIs(
            manager.last_selection,
            selection
        )

        self.assertEqual(
            manager.last_update_time,
            0.0
        )


    def test_metadata_resource_counts(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.geometry_node_count,
            2
        )

        self.assertEqual(
            manager.vertex_count,
            20
        )

        self.assertEqual(
            manager.triangle_count,
            10
        )

        self.assertEqual(
            manager.texture_count,
            2
        )


    def test_metadata_attached_to_owning_block(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        block_renderer = (
            manager.file_renderer.get_block_renderer(0)
        )

        self.assertEqual(

            surface.node.getParent(),

            block_renderer.node
        )

        self.assertNotEqual(

            surface.node.getParent(),

            block_renderer.file_batch.node
        )


    def test_metadata_uses_local_placement(self):

        block = self.create_block(

            block_index=10,

            distances=(5.0,),

            position=(100.0, 200.0, 50.0)
        )

        renderer = self.create_renderer(
            (block,)
        )

        manager = self.create_manager(
            renderer=renderer
        )

        self.update_manager(

            manager,

            camera_position=(100.0, 200.0, 51.0)
        )

        surface = manager.get_metadata_surface(
            (10, 0)
        )

        indexed_file = manager.spatial_index.get_file(
            (10, 0)
        )

        self.assertIs(

            surface.placement,

            indexed_file.local_placement
        )

        position = surface.node.getPos(
            self.root
        )

        self.assertAlmostEqual(
            position.getX(),
            106.0
        )

        self.assertAlmostEqual(
            position.getY(),
            200.0
        )

        self.assertAlmostEqual(
            position.getZ(),
            50.0
        )


    def test_metadata_inherits_surface_brightness(self):

        block = self.create_block(

            block_index=0,

            distances=(5.0,)
        )

        renderer = self.create_renderer(

            (block,),

            surface_brightness=0.15
        )

        manager = self.create_manager(
            renderer=renderer
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        self.assertEqual(
            surface.surface_brightness,
            0.15
        )


    def test_update_interval_throttles_selection(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        with patch.object(

            manager.selector,

            "select",

            wraps=manager.selector.select
        ) as select:

            result = self.update_manager(

                manager,

                current_time=0.05
            )

            self.assertIsNone(
                result
            )

            select.assert_not_called()

        self.assertEqual(
            manager.statistics.skipped_updates,
            1
        )

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )


    def test_update_interval_boundary(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        result = self.update_manager(

            manager,

            current_time=0.1
        )

        self.assertIsNotNone(
            result
        )

        self.assertEqual(
            manager.resident_metadata_count,
            2
        )


    def test_floating_point_interval_boundary(self):

        manager = self.create_manager()

        self.update_manager(

            manager,

            current_time=0.2
        )

        result = self.update_manager(

            manager,

            current_time=0.3
        )

        self.assertIsNotNone(
            result
        )


    def test_custom_update_interval(self):

        policy = replace(

            self.policy,

            update_interval_seconds=0.5
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        result = self.update_manager(

            manager,

            current_time=0.4
        )

        self.assertIsNone(
            result
        )

        result = self.update_manager(

            manager,

            current_time=0.5
        )

        self.assertIsNotNone(
            result
        )


    def test_long_interval_does_not_accumulate_updates(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=1000.0
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            2
        )

        self.assertEqual(
            manager.resident_metadata_count,
            2
        )


    def test_invalid_current_time(self):

        manager = self.create_manager()

        values = (

            None,

            True,

            "1.0",

            -1.0,

            float("nan"),

            float("inf"),

            float("-inf"),

            10 ** 1000
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.update_manager(

                        manager,

                        current_time=value
                    )


    def test_backwards_time_is_rejected(self):

        manager = self.create_manager()

        self.update_manager(

            manager,

            current_time=10.0
        )

        with self.assertRaises(ValueError):

            self.update_manager(

                manager,

                current_time=9.0
            )


    def test_backwards_time_after_skipped_update(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=0.05
        )

        with self.assertRaises(ValueError):

            self.update_manager(

                manager,

                current_time=0.04
            )


    def test_invalid_camera_position(self):

        manager = self.create_manager()

        positions = (

            (),

            (0, 0),

            (True, 0, 0),

            (float("nan"), 0, 0)
        )

        for position in positions:

            with self.subTest(position=position):

                with self.assertRaises(ValueError):

                    self.update_manager(

                        manager,

                        camera_position=position
                    )


    def test_creation_budget(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=2
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.resident_metadata_count,
            2
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            2
        )


    def test_residency_limit(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=2,

            maximum_releases_per_update=2
        )

        manager = self.create_manager(
            policy=policy
        )

        for index in range(10):

            self.update_manager(

                manager,

                current_time=index * 0.1
            )

            self.assertLessEqual(
                manager.resident_metadata_count,
                2
            )

        self.assertEqual(
            manager.resident_metadata_count,
            2
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            2
        )


    def test_release_outside_hysteresis_distance(self):

        manager = self.create_manager(
            distances=(5.0,)
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        self.update_manager(

            manager,

            current_time=0.1,

            camera_position=(-100.0, 0.0, 1.0)
        )

        self.assertFalse(
            surface.is_materialised
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )

        self.assertEqual(
            manager.texture_count,
            0
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            1
        )


    def test_release_budget(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=0.1,

            camera_position=(-100.0, 0.0, 1.0)
        )

        self.assertEqual(
            manager.resident_metadata_count,
            2
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            1
        )


    def test_hysteresis_retains_metadata(self):

        manager = self.create_manager(
            distances=(25.0,)
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        self.update_manager(

            manager,

            current_time=0.1,

            camera_position=(-5.0, 0.0, 1.0)
        )

        self.assertIs(

            manager.get_metadata_surface((0, 0)),

            surface
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            1
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            0
        )


    def test_releases_execute_before_creations(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=1,

            maximum_releases_per_update=1
        )

        manager = self.create_manager(

            distances=(5.0, 100.0),

            policy=policy
        )

        self.update_manager(
            manager
        )

        operations = []

        original_release = manager.release_metadata

        original_create = manager.create_metadata

        def release(file_id):

            operations.append(
                ("release", file_id)
            )

            return original_release(
                file_id
            )

        def create(file_id):

            operations.append(
                ("create", file_id)
            )

            return original_create(
                file_id
            )

        with patch.object(

            manager,

            "release_metadata",

            side_effect=release
        ):

            with patch.object(

                manager,

                "create_metadata",

                side_effect=create
            ):

                self.update_manager(

                    manager,

                    current_time=0.1,

                    camera_position=(100.0, 0.0, 1.0)
                )

        self.assertEqual(

            operations,

            [

                ("release", (0, 0)),

                ("create", (0, 1))
            ]
        )


    def test_rapid_movement_between_blocks(self):

        first = self.create_block(

            block_index=10,

            distances=(5.0,)
        )

        second = self.create_block(

            block_index=20,

            distances=(5.0,),

            position=(1000.0, 0.0, 0.0)
        )

        renderer = self.create_renderer(
            (first, second)
        )

        manager = self.create_manager(
            renderer=renderer
        )

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=0.1,

            camera_position=(1000.0, 0.0, 1.0)
        )

        self.assertEqual(
            manager.get_resident_file_ids(),
            ((20, 0),)
        )

        surface = manager.get_metadata_surface(
            (20, 0)
        )

        self.assertEqual(

            surface.node.getParent(),

            renderer.get_block_renderer(20).node
        )


    def test_renderer_visibility_is_inherited(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        renderer = manager.file_renderer

        renderer.hide()

        self.assertEqual(
            manager.visible_metadata_count,
            0
        )

        self.assertEqual(
            manager.materialised_metadata_count,
            1
        )

        renderer.show()

        self.assertEqual(
            manager.visible_metadata_count,
            1
        )


    def test_block_visibility_is_inherited(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        block = manager.file_renderer.get_block_renderer(
            0
        )

        block.hide()

        self.assertEqual(
            manager.visible_metadata_count,
            0
        )

        block.show()

        self.assertEqual(
            manager.visible_metadata_count,
            1
        )


    def test_batched_geometry_is_unchanged(self):

        manager = self.create_manager()

        renderer = manager.file_renderer

        original_counts = (

            renderer.geometry_node_count,

            renderer.surface_vertex_count,

            renderer.edge_vertex_count,

            renderer.triangle_count,

            renderer.edge_count
        )

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=0.1,

            camera_position=(-100.0, 0.0, 1.0)
        )

        current_counts = (

            renderer.geometry_node_count,

            renderer.surface_vertex_count,

            renderer.edge_vertex_count,

            renderer.triangle_count,

            renderer.edge_count
        )

        self.assertEqual(
            original_counts,
            current_counts
        )


    def test_creation_failure_is_recorded(self):

        manager = self.create_manager()

        with patch(

            "rendering.file_metadata_manager."
            "FileMetadataSurface",

            side_effect=RuntimeError(
                "Simulated creation failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertEqual(
            manager.statistics.creation_failures,
            1
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            0
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            1
        )


    def test_creation_retries_after_failure(self):

        manager = self.create_manager()

        with patch(

            "rendering.file_metadata_manager."
            "FileMetadataSurface",

            side_effect=RuntimeError(
                "Simulated creation failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.update_manager(

            manager,

            current_time=0.1
        )

        self.assertEqual(
            manager.materialised_metadata_count,
            1
        )

        self.assertEqual(
            manager.statistics.creation_attempt_count,
            2
        )


    def test_texture_creation_failure_leaves_no_scene_node(self):

        manager = self.create_manager()

        block = manager.file_renderer.get_block_renderer(
            0
        )

        original_count = block.node.getNumChildren()

        with patch.object(

            FileMetadataSurface,

            "create_textures",

            side_effect=RuntimeError(
                "Simulated texture failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertEqual(

            block.node.getNumChildren(),

            original_count
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )


    def test_failed_release_preserves_registration(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated release failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(

                    manager,

                    current_time=0.1,

                    camera_position=(-100.0, 0.0, 1.0)
                )

        self.assertIs(

            manager.get_metadata_surface((0, 0)),

            surface
        )

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )


    def test_failed_release_prevents_excess_allocation(self):

        policy = replace(

            self.policy,

            maximum_materialised_metadata=1,

            maximum_releases_per_update=1
        )

        manager = self.create_manager(

            distances=(5.0, 100.0),

            policy=policy
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated release failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                selection = self.update_manager(

                    manager,

                    current_time=0.1,

                    camera_position=(100.0, 0.0, 1.0)
                )

        self.assertEqual(
            selection.creation_file_ids,
            ((0, 1),)
        )

        self.assertEqual(
            manager.get_resident_file_ids(),
            ((0, 0),)
        )

        self.assertEqual(
            manager.available_capacity,
            0
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            1
        )


    def test_release_retries_after_failure(self):

        manager = self.create_manager(
            distances=(5.0,)
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        position = (
            -100.0,
            0.0,
            1.0
        )

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated release failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(

                    manager,

                    current_time=0.1,

                    camera_position=position
                )

        self.update_manager(

            manager,

            current_time=0.2,

            camera_position=position
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )

        self.assertEqual(
            manager.statistics.release_attempt_count,
            2
        )


    def test_release_postcondition_is_verified(self):

        manager = self.create_manager(
            distances=(5.0,)
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        with patch.object(

            surface,

            "destroy",

            return_value=None
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(

                    manager,

                    current_time=0.1,

                    camera_position=(-100.0, 0.0, 1.0)
                )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )


    def test_incomplete_surface_is_recovered(self):

        manager = self.create_manager(
            distances=(5.0,)
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        surface.destroy()

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )

        self.assertEqual(
            manager.materialised_metadata_count,
            0
        )

        self.update_manager(

            manager,

            current_time=0.1
        )

        replacement = manager.get_metadata_surface(
            (0, 0)
        )

        self.assertIsNot(
            replacement,
            surface
        )

        self.assertTrue(
            replacement.is_materialised
        )

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )


    def test_incomplete_surface_cleanup_respects_release_budget(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        surface.destroy()

        self.update_manager(

            manager,

            current_time=0.1,

            camera_position=(-100.0, 0.0, 1.0)
        )

        self.assertEqual(
            manager.statistics.release_attempt_count,
            1
        )

        self.assertEqual(
            manager.resident_metadata_count,
            2
        )


    def test_incomplete_surface_is_not_released_twice_per_update(self):

        manager = self.create_manager(
            distances=(5.0,)
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        surface.destroy()

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated cleanup failure."
            )
        ) as destroy:

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                self.update_manager(

                    manager,

                    current_time=0.1,

                    camera_position=(-100.0, 0.0, 1.0)
                )

            destroy.assert_called_once()

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )


    def test_statistics_are_snapshots(self):

        manager = self.create_manager()

        statistics = manager.statistics

        statistics.successful_creations = 100

        self.assertEqual(
            manager.statistics.successful_creations,
            0
        )


    def test_statistics_record_update_durations(self):

        manager = self.create_manager()

        with patch(

            "rendering.file_metadata_manager.perf_counter",

            side_effect=(10.0, 11.0, 11.25, 12.0)
        ):

            self.update_manager(
                manager
            )

        statistics = manager.statistics

        self.assertEqual(
            statistics.completed_updates,
            1
        )

        self.assertEqual(
            statistics.total_creation_duration,
            0.25
        )

        self.assertEqual(
            statistics.total_update_duration,
            2.0
        )

        self.assertEqual(
            statistics.last_update_duration,
            2.0
        )

        self.assertEqual(
            statistics.maximum_update_duration,
            2.0
        )


    def test_peak_residency_is_preserved_after_release(self):

        manager = self.create_manager()

        for index in range(3):

            self.update_manager(

                manager,

                current_time=index * 0.1
            )

        self.update_manager(

            manager,

            current_time=0.3,

            camera_position=(-100.0, 0.0, 1.0)
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )

        self.assertEqual(
            manager.statistics.peak_materialised_count,
            3
        )


    def test_destroy_releases_all_metadata(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        manager.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )

        self.assertEqual(
            manager.geometry_node_count,
            0
        )

        self.assertEqual(
            manager.texture_count,
            0
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            3
        )


    def test_destroy_preserves_batched_renderer(self):

        manager = self.create_manager()

        renderer = manager.file_renderer

        original_count = renderer.geometry_node_count

        self.update_manager(
            manager
        )

        manager.destroy()

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.geometry_node_count,
            original_count
        )


    def test_destroy_clears_references(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        manager.destroy()

        self.assertIsNone(
            manager.file_renderer
        )

        self.assertIsNone(
            manager.spatial_index
        )

        self.assertIsNone(
            manager.selector
        )

        self.assertIsNone(
            manager.last_selection
        )

        self.assertIsNone(
            manager.last_update_time
        )

        self.assertEqual(
            manager.file_count,
            0
        )


    def test_destroy_is_idempotent(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        manager.destroy()

        statistics = manager.statistics

        manager.destroy()

        self.assertEqual(
            manager.statistics,
            statistics
        )


    def test_update_after_destruction_is_rejected(self):

        manager = self.create_manager()

        manager.destroy()

        with self.assertRaises(RuntimeError):

            self.update_manager(
                manager
            )


    def test_update_after_renderer_destruction_is_rejected(self):

        manager = self.create_manager()

        manager.file_renderer.destroy()

        with self.assertRaises(RuntimeError):

            self.update_manager(
                manager
            )


    def test_failed_destruction_can_be_retried(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=3
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated destruction failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                with self.assertRaises(RuntimeError):

                    manager.destroy()

        self.assertFalse(
            manager.is_destroyed
        )

        self.assertEqual(
            manager.get_resident_file_ids(),
            ((0, 0),)
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            2
        )

        manager.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(
            manager.resident_metadata_count,
            0
        )


    def test_update_during_failed_destruction_is_rejected(self):

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        surface = manager.get_metadata_surface(
            (0, 0)
        )

        with patch.object(

            surface,

            "destroy",

            side_effect=RuntimeError(
                "Simulated destruction failure."
            )
        ):

            with self.assertLogs(

                "rendering.file_metadata_manager",

                level="ERROR"
            ):

                with self.assertRaises(RuntimeError):

                    manager.destroy()

        with self.assertRaises(RuntimeError):

            self.update_manager(

                manager,

                current_time=0.1
            )


    def test_repeated_creation_and_release(self):

        manager = self.create_manager(
            distances=(5.0,)
        )

        block = manager.file_renderer.get_block_renderer(
            0
        )

        original_count = block.node.getNumChildren()

        for index in range(20):

            current_time = index * 0.2

            self.update_manager(

                manager,

                current_time=current_time
            )

            self.assertEqual(
                manager.resident_metadata_count,
                1
            )

            self.update_manager(

                manager,

                current_time=current_time + 0.1,

                camera_position=(-100.0, 0.0, 1.0)
            )

            self.assertEqual(
                manager.resident_metadata_count,
                0
            )

            self.assertEqual(
                manager.texture_count,
                0
            )

            self.assertEqual(

                block.node.getNumChildren(),

                original_count
            )

        self.assertEqual(
            manager.statistics.successful_creations,
            20
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            20
        )


    def test_manager_does_not_enumerate_all_files_during_update(self):

        manager = self.create_manager()

        with patch.object(

            manager.spatial_index,

            "get_files",

            side_effect=AssertionError(
                "Exhaustive enumeration is not permitted."
            )
        ):

            with patch.object(

                manager.spatial_index,

                "get_file_ids",

                side_effect=AssertionError(
                    "Exhaustive enumeration is not permitted."
                )
            ):

                self.update_manager(
                    manager
                )

        self.assertEqual(
            manager.resident_metadata_count,
            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )