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

from unittest.mock import patch

from panda3d.core import NodePath

from filesystem.synthetic_filesystem import SyntheticFilesystem

from rendering.directory_gateway import DirectoryGateway

from rendering.gateway_metadata_texture import (
    GatewayMetadataTexture
)

from rendering.gateway_signage_manager import (
    GatewaySignageManager,
    GatewaySignageStatistics
)

from spatial.gateway_energy_properties import (
    GatewayEnergyProperties
)

from spatial.gateway_signage_policy import GatewaySignagePolicy


class GatewaySignageStatisticsTests(unittest.TestCase):

    def test_default_statistics(self):

        statistics = GatewaySignageStatistics()

        self.assertEqual(
            statistics.completed_updates,
            0
        )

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


    def test_creation_statistics(self):

        statistics = GatewaySignageStatistics(

            successful_creations=3,

            creation_failures=1,

            total_creation_duration=0.8
        )

        self.assertEqual(
            statistics.creation_attempt_count,
            4
        )

        self.assertAlmostEqual(
            statistics.average_creation_duration,
            0.2
        )


    def test_release_statistics(self):

        statistics = GatewaySignageStatistics(

            successful_releases=2,

            release_failures=2,

            total_release_duration=0.4
        )

        self.assertEqual(
            statistics.release_attempt_count,
            4
        )

        self.assertAlmostEqual(
            statistics.average_release_duration,
            0.1
        )


    def test_update_statistics(self):

        statistics = GatewaySignageStatistics(

            completed_updates=4,

            skipped_updates=10,

            total_update_duration=0.8
        )

        self.assertAlmostEqual(
            statistics.average_update_duration,
            0.2
        )


class GatewaySignageManagerTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        filesystem = SyntheticFilesystem(
            seed=42
        )

        items = filesystem.create_gateways(

            count=1,

            include_parent=False,

            include_drive=False
        )

        self.item = items[0]

        self.gateways = []

        self.managers = []

        self.camera_position = (
            0.0,
            0.0,
            0.0
        )


    def tearDown(self):

        try:

            for manager in reversed(self.managers):

                manager.destroy()

        finally:

            try:

                for gateway in reversed(self.gateways):

                    gateway.destroy()

            finally:

                self.root.removeNode()


    def create_gateway(
        self,
        distance=0.0,
        **arguments
    ):

        parameters = {

            "parent": self.root,

            "position": (
                distance,
                0.0,
                0.0
            ),

            "visual_properties":
                self.item.visual_properties,

            "metadata": self.item.metadata,

            "include_structure": False,

            "include_signage": False,

            "energy_properties":
                GatewayEnergyProperties(
                    enabled=False
                )
        }

        parameters.update(
            arguments
        )

        gateway = DirectoryGateway(
            **parameters
        )

        self.gateways.append(
            gateway
        )

        return gateway


    def create_manager(
        self,
        gateways=None,
        policy=None
    ):

        if gateways is None:

            gateways = self.gateways

        if policy is None:

            policy = GatewaySignagePolicy(

                activation_distance=60.0,

                release_distance=80.0,

                maximum_materialised_signage=32,

                maximum_creations_per_update=1,

                maximum_releases_per_update=4,

                update_interval_seconds=0.1
            )

        manager = GatewaySignageManager(

            gateways=gateways,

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


    def create_limited_policy(
        self,
        maximum=2,
        creations=1,
        releases=1
    ):

        return GatewaySignagePolicy(

            activation_distance=60.0,

            release_distance=80.0,

            maximum_materialised_signage=maximum,

            maximum_creations_per_update=creations,

            maximum_releases_per_update=releases,

            update_interval_seconds=0.1
        )


    def test_default_policy(self):

        manager = GatewaySignageManager(
            gateways=self.gateways
        )

        self.managers.append(
            manager
        )

        self.assertEqual(
            manager.policy,
            GatewaySignagePolicy()
        )


    def test_custom_policy(self):

        policy = self.create_limited_policy()

        manager = self.create_manager(
            policy=policy
        )

        self.assertIs(
            manager.policy,
            policy
        )

        self.assertIs(
            manager.selector.policy,
            policy
        )


    def test_invalid_policy(self):

        with self.assertRaisesRegex(

            ValueError,

            "Policy must be"
        ):

            GatewaySignageManager(

                gateways=(),

                policy={}
            )


    def test_invalid_gateway_collection(self):

        with self.assertRaisesRegex(

            ValueError,

            "Gateways must be iterable"
        ):

            GatewaySignageManager(
                gateways=None
            )


    def test_invalid_gateway_type(self):

        with self.assertRaisesRegex(

            TypeError,

            "Expected a directory gateway"
        ):

            GatewaySignageManager(
                gateways=({},)
            )


    def test_duplicate_gateway_registration(self):

        gateway = self.create_gateway()

        with self.assertRaisesRegex(

            ValueError,

            "Duplicate gateway registration"
        ):

            GatewaySignageManager(
                gateways=(gateway, gateway)
            )


    def test_gateway_registration(self):

        first = self.create_gateway(10)

        second = self.create_gateway(20)

        manager = self.create_manager()

        self.assertEqual(
            manager.gateway_count,
            2
        )

        self.assertEqual(
            manager.get_gateway_ids(),
            (0, 1)
        )

        self.assertEqual(
            manager.get_gateways(),
            (first, second)
        )

        self.assertIs(
            manager.get_gateway(0),
            first
        )

        self.assertIs(
            manager.get_gateway(1),
            second
        )

        self.assertIsNone(
            manager.get_gateway(99)
        )


    def test_registry_is_independent_of_input_collection(self):

        first = self.create_gateway()

        gateways = [
            first
        ]

        manager = self.create_manager(
            gateways=gateways
        )

        gateways.clear()

        self.assertEqual(
            manager.gateway_count,
            1
        )

        self.assertIs(
            manager.get_gateway(0),
            first
        )


    def test_empty_manager(self):

        manager = self.create_manager()

        selection = self.update_manager(
            manager
        )

        self.assertEqual(
            manager.gateway_count,
            0
        )

        self.assertEqual(
            manager.materialised_signage_count,
            0
        )

        self.assertFalse(
            selection.has_changes
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            1
        )


    def test_construction_does_not_materialise_signage(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            manager.materialised_signage_count,
            0
        )

        self.assertIsNone(
            manager.last_selection
        )

        self.assertIsNone(
            manager.last_update_time
        )


    def test_existing_signage_is_counted(self):

        self.create_gateway(
            include_signage=True
        )

        manager = self.create_manager()

        self.assertEqual(
            manager.materialised_signage_count,
            1
        )

        self.assertEqual(
            manager.statistics.peak_materialised_count,
            1
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            0
        )


    def test_gateway_without_metadata_is_ineligible(self):

        gateway = self.create_gateway(
            metadata=None
        )

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.eligible_gateway_count,
            0
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )


    def test_destroyed_gateway_is_ineligible(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        gateway.destroy()

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.eligible_gateway_count,
            0
        )

        self.assertEqual(
            manager.statistics.creation_attempt_count,
            0
        )


    def test_collect_gateway_states(self):

        self.create_gateway(10)

        self.create_gateway(

            20,

            include_signage=True
        )

        self.create_gateway(

            30,

            metadata=None
        )

        manager = self.create_manager()

        states = manager.collect_gateway_states()

        self.assertEqual(
            len(states),
            3
        )

        self.assertEqual(
            states[0].gateway_id,
            0
        )

        self.assertEqual(
            states[0].position,
            (10.0, 0.0, 0.0)
        )

        self.assertFalse(
            states[0].is_materialised
        )

        self.assertTrue(
            states[1].is_materialised
        )

        self.assertFalse(
            states[2].has_metadata
        )


    def test_initial_update_materialises_signage(self):

        gateway = self.create_gateway(10)

        manager = self.create_manager()

        selection = self.update_manager(
            manager
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (0,)
        )

        self.assertEqual(
            manager.materialised_signage_count,
            1
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            1
        )

        self.assertIs(
            manager.last_selection,
            selection
        )


    def test_nearest_gateway_is_materialised_first(self):

        first = self.create_gateway(50)

        second = self.create_gateway(10)

        third = self.create_gateway(30)

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.assertFalse(
            first.is_signage_materialised
        )

        self.assertTrue(
            second.is_signage_materialised
        )

        self.assertFalse(
            third.is_signage_materialised
        )


    def test_distant_gateway_is_not_materialised(self):

        gateway = self.create_gateway(100)

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )


    def test_camera_movement_materialises_signage(self):

        gateway = self.create_gateway(100)

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=1.0,

            camera_position=(100, 0, 0)
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )


    def test_camera_movement_releases_signage(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        signage = gateway.signage

        self.update_manager(

            manager,

            current_time=1.0,

            camera_position=(100, 0, 0)
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            signage.node
        )

        self.assertIsNone(
            signage.header_texture
        )

        self.assertIsNone(
            signage.top_texture
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            1
        )


    def test_hysteresis_preserves_existing_signage(self):

        gateway = self.create_gateway(60)

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        signage = gateway.signage

        self.update_manager(

            manager,

            current_time=1.0,

            camera_position=(-10, 0, 0)
        )

        self.assertIs(
            gateway.signage,
            signage
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            1
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            0
        )


    def test_creation_budget(self):

        for index in range(5):

            self.create_gateway(
                distance=index
            )

        policy = self.create_limited_policy(

            maximum=5,

            creations=2
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.materialised_signage_count,
            2
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            2
        )


    def test_release_budget(self):

        for index in range(5):

            self.create_gateway(

                distance=100 + index,

                include_signage=True
            )

        policy = self.create_limited_policy(

            maximum=5,

            releases=2
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.materialised_signage_count,
            3
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            2
        )


    def test_maximum_residency(self):

        for index in range(10):

            self.create_gateway(
                distance=index
            )

        policy = self.create_limited_policy(
            maximum=3
        )

        manager = self.create_manager(
            policy=policy
        )

        for index in range(10):

            self.update_manager(

                manager,

                current_time=float(index)
            )

            self.assertLessEqual(
                manager.materialised_signage_count,
                3
            )

        self.assertEqual(
            manager.get_materialised_gateway_ids(),
            (0, 1, 2)
        )

        self.assertEqual(
            manager.statistics.peak_materialised_count,
            3
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            3
        )


    def test_release_precedes_creation(self):

        distant = self.create_gateway(

            70,

            include_signage=True
        )

        nearby = self.create_gateway(10)

        policy = self.create_limited_policy(
            maximum=1
        )

        manager = self.create_manager(
            policy=policy
        )

        operations = []

        original_release = distant.destroy_signage

        original_creation = nearby.create_signage

        def release():

            operations.append(
                "release"
            )

            original_release()

        def create():

            operations.append(
                "create"
            )

            original_creation()

        with patch.object(

            distant,

            "destroy_signage",

            side_effect=release
        ):

            with patch.object(

                nearby,

                "create_signage",

                side_effect=create
            ):

                self.update_manager(
                    manager
                )

        self.assertEqual(
            operations,
            ["release", "create"]
        )

        self.assertFalse(
            distant.is_signage_materialised
        )

        self.assertTrue(
            nearby.is_signage_materialised
        )


    def test_update_interval(self):

        self.create_gateway(10)

        self.create_gateway(20)

        manager = self.create_manager()

        first = self.update_manager(
            manager
        )

        skipped = self.update_manager(

            manager,

            current_time=0.05
        )

        second = self.update_manager(

            manager,

            current_time=0.1
        )

        self.assertIsNotNone(
            first
        )

        self.assertIsNone(
            skipped
        )

        self.assertIsNotNone(
            second
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            2
        )

        self.assertEqual(
            manager.statistics.skipped_updates,
            1
        )


    def test_skipped_update_preserves_last_selection(self):

        self.create_gateway()

        manager = self.create_manager()

        selection = self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=0.05
        )

        self.assertIs(
            manager.last_selection,
            selection
        )

        self.assertEqual(
            manager.last_update_time,
            0.0
        )


    def test_update_interval_rounding(self):

        manager = self.create_manager()

        for current_time in (
            0.0,
            0.1,
            0.2,
            0.3
        ):

            selection = self.update_manager(

                manager,

                current_time=current_time
            )

            self.assertIsNotNone(
                selection
            )

        self.assertEqual(
            manager.statistics.completed_updates,
            4
        )


    def test_long_interval_does_not_trigger_catch_up(self):

        for index in range(5):

            self.create_gateway(
                distance=index
            )

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=100.0
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            2
        )

        self.assertEqual(
            manager.materialised_signage_count,
            2
        )


    def test_invalid_current_time(self):

        manager = self.create_manager()

        values = (

            -1,

            True,

            False,

            None,

            "0",

            float("nan"),

            float("inf"),

            float("-inf"),

            10 ** 1000
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Current time must be"
                ):

                    self.update_manager(

                        manager,

                        current_time=value
                    )

        self.assertEqual(
            manager.statistics.completed_updates,
            0
        )


    def test_backwards_time_is_rejected(self):

        manager = self.create_manager()

        self.update_manager(

            manager,

            current_time=10.0
        )

        with self.assertRaisesRegex(

            ValueError,

            "Current time must not move backwards"
        ):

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

        with self.assertRaisesRegex(

            ValueError,

            "Current time must not move backwards"
        ):

            self.update_manager(

                manager,

                current_time=0.02
            )


    def test_invalid_camera_position(self):

        manager = self.create_manager()

        with self.assertRaisesRegex(

            ValueError,

            "Camera position must contain"
        ):

            self.update_manager(

                manager,

                camera_position=(0, 0)
            )

        self.assertIsNone(
            manager.last_update_time
        )


    def test_creation_failure_is_isolated(self):

        first = self.create_gateway(10)

        second = self.create_gateway(20)

        policy = self.create_limited_policy(

            maximum=2,

            creations=2
        )

        manager = self.create_manager(
            policy=policy
        )

        with patch.object(

            first,

            "create_signage",

            side_effect=RuntimeError(
                "Creation failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertFalse(
            first.is_signage_materialised
        )

        self.assertTrue(
            second.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.creation_failures,
            1
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            1
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            1
        )


    def test_creation_failure_recovery(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        with patch.object(

            GatewayMetadataTexture,

            "create_top_texture",

            side_effect=RuntimeError(
                "Texture creation failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertTrue(
            gateway.is_materialised
        )

        self.update_manager(

            manager,

            current_time=1.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.creation_failures,
            1
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            1
        )


    def test_creation_without_materialisation_is_failure(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        with patch.object(

            gateway,

            "create_signage"
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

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


    def test_failed_release_prevents_excess_creation(self):

        distant = self.create_gateway(

            100,

            include_signage=True
        )

        nearby = self.create_gateway(10)

        policy = self.create_limited_policy(
            maximum=1
        )

        manager = self.create_manager(
            policy=policy
        )

        with patch.object(

            distant,

            "destroy_signage",

            side_effect=RuntimeError(
                "Release failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                selection = self.update_manager(
                    manager
                )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )

        self.assertTrue(
            distant.is_signage_materialised
        )

        self.assertFalse(
            nearby.is_signage_materialised
        )

        self.assertEqual(
            manager.materialised_signage_count,
            1
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )

        self.assertEqual(
            manager.statistics.creation_attempt_count,
            0
        )


    def test_failed_release_preserves_signage_reference(self):

        gateway = self.create_gateway(

            100,

            include_signage=True
        )

        signage = gateway.signage

        manager = self.create_manager()

        with patch.object(

            signage,

            "destroy",

            side_effect=RuntimeError(
                "Signage destruction failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertIs(
            gateway.signage,
            signage
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )


    def test_release_failure_recovery(self):

        distant = self.create_gateway(

            100,

            include_signage=True
        )

        nearby = self.create_gateway(10)

        policy = self.create_limited_policy(
            maximum=1
        )

        manager = self.create_manager(
            policy=policy
        )

        with patch.object(

            distant,

            "destroy_signage",

            side_effect=RuntimeError(
                "Release failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.update_manager(

            manager,

            current_time=1.0
        )

        self.assertFalse(
            distant.is_signage_materialised
        )

        self.assertTrue(
            nearby.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            1
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )


    def test_release_without_resource_removal_is_failure(self):

        gateway = self.create_gateway(

            100,

            include_signage=True
        )

        manager = self.create_manager()

        with patch.object(

            gateway,

            "destroy_signage"
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            0
        )


    def test_release_failure_does_not_prevent_other_releases(self):

        first = self.create_gateway(

            100,

            include_signage=True
        )

        second = self.create_gateway(

            110,

            include_signage=True
        )

        manager = self.create_manager()

        with patch.object(

            second,

            "destroy_signage",

            side_effect=RuntimeError(
                "Release failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                self.update_manager(
                    manager
                )

        self.assertFalse(
            first.is_signage_materialised
        )

        self.assertTrue(
            second.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            1
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )


    def test_exceeded_initial_residency(self):

        for index in range(4):

            self.create_gateway(

                100 + index,

                include_signage=True
            )

        nearby = self.create_gateway(10)

        policy = self.create_limited_policy(
            maximum=2
        )

        manager = self.create_manager(
            policy=policy
        )

        self.update_manager(
            manager
        )

        self.assertEqual(
            manager.materialised_signage_count,
            3
        )

        self.assertFalse(
            nearby.is_signage_materialised
        )

        self.update_manager(

            manager,

            current_time=1.0
        )

        self.assertEqual(
            manager.materialised_signage_count,
            2
        )

        self.assertFalse(
            nearby.is_signage_materialised
        )

        self.update_manager(

            manager,

            current_time=2.0
        )

        self.assertTrue(
            nearby.is_signage_materialised
        )

        self.assertLessEqual(
            manager.materialised_signage_count,
            2
        )


    def test_external_signage_release_is_detected(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        gateway.destroy_signage()

        self.assertEqual(
            manager.materialised_signage_count,
            0
        )

        self.update_manager(

            manager,

            current_time=1.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.successful_creations,
            2
        )


    def test_gateway_position_change_is_detected(self):

        gateway = self.create_gateway(100)

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        gateway.set_position(
            (10, 0, 0)
        )

        self.update_manager(

            manager,

            current_time=1.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )


    def test_hidden_signage_remains_resident(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        signage = gateway.signage

        gateway.hide_signage()

        self.update_manager(

            manager,

            current_time=1.0
        )

        self.assertEqual(
            manager.materialised_signage_count,
            1
        )

        self.assertEqual(
            manager.visible_signage_count,
            0
        )

        self.assertIs(
            gateway.signage,
            signage
        )


    def test_hidden_environment_preserves_visibility(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        self.root.hide()

        self.update_manager(
            manager
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            manager.visible_signage_count,
            0
        )

        self.root.show()

        self.assertEqual(
            manager.visible_signage_count,
            1
        )


    def test_statistics_are_snapshots(self):

        manager = self.create_manager()

        statistics = manager.statistics

        statistics.completed_updates = 100

        self.assertEqual(
            manager.statistics.completed_updates,
            0
        )


    def test_duration_statistics(self):

        self.create_gateway()

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=1.0,

            camera_position=(100, 0, 0)
        )

        statistics = manager.statistics

        self.assertGreaterEqual(
            statistics.total_creation_duration,
            0.0
        )

        self.assertGreaterEqual(
            statistics.total_release_duration,
            0.0
        )

        self.assertGreaterEqual(
            statistics.total_update_duration,
            statistics.last_update_duration
        )

        self.assertGreaterEqual(
            statistics.maximum_update_duration,
            statistics.last_update_duration
        )

        self.assertAlmostEqual(

            statistics.average_update_duration,

            statistics.total_update_duration / 2
        )


    def test_gateway_components_are_preserved(self):

        gateway = self.create_gateway(

            include_structure=True,

            energy_properties=GatewayEnergyProperties()
        )

        manager = self.create_manager()

        node = gateway.node

        left_pillar = gateway.left_pillar

        right_pillar = gateway.right_pillar

        header = gateway.header

        energy_field = gateway.energy_field

        metadata = gateway.metadata

        self.update_manager(
            manager
        )

        self.update_manager(

            manager,

            current_time=1.0,

            camera_position=(100, 0, 0)
        )

        self.assertIs(
            gateway.node,
            node
        )

        self.assertIs(
            gateway.left_pillar,
            left_pillar
        )

        self.assertIs(
            gateway.right_pillar,
            right_pillar
        )

        self.assertIs(
            gateway.header,
            header
        )

        self.assertIs(
            gateway.energy_field,
            energy_field
        )

        self.assertIs(
            gateway.metadata,
            metadata
        )


    def test_geometry_counts_follow_residency(self):

        for index in range(5):

            self.create_gateway(
                distance=index
            )

        policy = self.create_limited_policy(
            maximum=3
        )

        manager = self.create_manager(
            policy=policy
        )

        for index in range(5):

            self.update_manager(

                manager,

                current_time=float(index)
            )

            geometry = self.root.findAllMatches(
                "**/+GeomNode"
            )

            expected = (
                manager.materialised_signage_count
                * 3
            )

            self.assertEqual(
                geometry.getNumPaths(),
                expected
            )


    def test_manager_destruction_releases_signage(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        self.update_manager(
            manager
        )

        signage = gateway.signage

        manager.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(
            manager.gateway_count,
            0
        )

        self.assertEqual(
            manager.get_gateways(),
            ()
        )

        self.assertEqual(
            manager.materialised_signage_count,
            0
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            signage.node
        )

        self.assertIsNone(
            signage.header_texture
        )

        self.assertIsNone(
            signage.top_texture
        )

        self.assertTrue(
            gateway.is_materialised
        )


    def test_destruction_ignores_release_budget(self):

        for index in range(5):

            self.create_gateway(

                distance=index,

                include_signage=True
            )

        policy = self.create_limited_policy(

            maximum=5,

            releases=1
        )

        manager = self.create_manager(
            policy=policy
        )

        manager.destroy()

        self.assertEqual(
            manager.statistics.successful_releases,
            5
        )

        for gateway in self.gateways:

            self.assertFalse(
                gateway.is_signage_materialised
            )


    def test_repeated_destruction(self):

        self.create_gateway(
            include_signage=True
        )

        manager = self.create_manager()

        manager.destroy()

        manager.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            1
        )


    def test_update_after_destruction(self):

        manager = self.create_manager()

        manager.destroy()

        with self.assertRaisesRegex(

            RuntimeError,

            "Cannot update a destroyed signage manager"
        ):

            self.update_manager(
                manager
            )


    def test_destruction_failure_is_recoverable(self):

        first = self.create_gateway(
            include_signage=True
        )

        second = self.create_gateway(
            include_signage=True
        )

        manager = self.create_manager()

        with patch.object(

            first,

            "destroy_signage",

            side_effect=RuntimeError(
                "Release failed."
            )
        ):

            with self.assertLogs(

                "rendering.gateway_signage_manager",

                level="ERROR"
            ):

                with self.assertRaisesRegex(

                    RuntimeError,

                    "Failed to release signage"
                ):

                    manager.destroy()

        self.assertFalse(
            manager.is_destroyed
        )

        self.assertEqual(
            manager.gateway_count,
            2
        )

        self.assertTrue(
            first.is_signage_materialised
        )

        self.assertFalse(
            second.is_signage_materialised
        )

        manager.destroy()

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertFalse(
            first.is_signage_materialised
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            2
        )

        self.assertEqual(
            manager.statistics.release_failures,
            1
        )


    def test_destruction_preserves_unmanaged_gateway(self):

        managed = self.create_gateway(
            include_signage=True
        )

        unmanaged = self.create_gateway(
            include_signage=True
        )

        manager = self.create_manager(
            gateways=(managed,)
        )

        manager.destroy()

        self.assertFalse(
            managed.is_signage_materialised
        )

        self.assertTrue(
            unmanaged.is_signage_materialised
        )


    def test_independent_managers(self):

        first = self.create_gateway()

        second = self.create_gateway()

        first_manager = self.create_manager(
            gateways=(first,)
        )

        second_manager = self.create_manager(
            gateways=(second,)
        )

        self.update_manager(
            first_manager
        )

        self.update_manager(
            second_manager
        )

        first_manager.destroy()

        self.assertFalse(
            first.is_signage_materialised
        )

        self.assertTrue(
            second.is_signage_materialised
        )

        self.assertEqual(
            second_manager.materialised_signage_count,
            1
        )


    def test_repeated_materialisation_and_release(self):

        gateway = self.create_gateway()

        manager = self.create_manager()

        original_node = gateway.node

        original_energy_field = gateway.energy_field

        for index in range(10):

            with self.subTest(iteration=index):

                self.update_manager(

                    manager,

                    current_time=float(index * 2)
                )

                signage = gateway.signage

                self.assertTrue(
                    gateway.is_signage_materialised
                )

                self.update_manager(

                    manager,

                    current_time=float(index * 2 + 1),

                    camera_position=(100, 0, 0)
                )

                self.assertFalse(
                    gateway.is_signage_materialised
                )

                self.assertIsNone(
                    signage.node
                )

                self.assertIsNone(
                    signage.header_texture
                )

                self.assertIsNone(
                    signage.top_texture
                )

                self.assertIs(
                    gateway.node,
                    original_node
                )

                self.assertIs(
                    gateway.energy_field,
                    original_energy_field
                )

        self.assertEqual(
            manager.statistics.successful_creations,
            10
        )

        self.assertEqual(
            manager.statistics.successful_releases,
            10
        )

        self.assertEqual(
            manager.statistics.peak_materialised_count,
            1
        )

        self.assertEqual(
            manager.statistics.completed_updates,
            20
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )