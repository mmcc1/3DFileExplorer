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

from dataclasses import FrozenInstanceError
from dataclasses import replace

from spatial.gateway_signage_policy import GatewaySignagePolicy

from spatial.gateway_signage_selector import (
    GatewaySignageState,
    GatewaySignageSelection,
    GatewaySignageSelector
)


class GatewaySignageStateTests(unittest.TestCase):

    def test_default_state(self):

        state = GatewaySignageState(
            gateway_id=0,
            position=(10, 20, 30)
        )

        self.assertEqual(
            state.gateway_id,
            0
        )

        self.assertEqual(
            state.position,
            (10.0, 20.0, 30.0)
        )

        self.assertFalse(
            state.is_materialised
        )

        self.assertTrue(
            state.has_metadata
        )


    def test_custom_state(self):

        state = GatewaySignageState(

            gateway_id=12,

            position=(-10, 20, -30),

            is_materialised=True,

            has_metadata=False
        )

        self.assertTrue(
            state.is_materialised
        )

        self.assertFalse(
            state.has_metadata
        )


    def test_invalid_gateway_id(self):

        values = (

            -1,

            True,

            False,

            1.0,

            "1",

            None
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Gateway ID must be"
                ):

                    GatewaySignageState(
                        gateway_id=value,
                        position=(0, 0, 0)
                    )


    def test_invalid_position(self):

        values = (

            None,

            (),

            (0, 0),

            (0, 0, 0, 0),

            (True, 0, 0),

            ("1", 0, 0),

            (float("nan"), 0, 0),

            (float("inf"), 0, 0),

            (float("-inf"), 0, 0),

            (10 ** 1000, 0, 0)
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Gateway position must contain"
                ):

                    GatewaySignageState(
                        gateway_id=0,
                        position=value
                    )


    def test_position_is_copied(self):

        position = [
            10,
            20,
            30
        ]

        state = GatewaySignageState(
            gateway_id=0,
            position=position
        )

        position[0] = 100

        self.assertEqual(
            state.position,
            (10.0, 20.0, 30.0)
        )


    def test_invalid_materialised_state(self):

        values = (
            0,
            1,
            None,
            "true"
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Materialised state must be"
                ):

                    GatewaySignageState(

                        gateway_id=0,

                        position=(0, 0, 0),

                        is_materialised=value
                    )


    def test_invalid_metadata_state(self):

        values = (
            0,
            1,
            None,
            "true"
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Metadata state must be"
                ):

                    GatewaySignageState(

                        gateway_id=0,

                        position=(0, 0, 0),

                        has_metadata=value
                    )


    def test_state_is_immutable(self):

        state = GatewaySignageState(
            gateway_id=0,
            position=(0, 0, 0)
        )

        with self.assertRaises(
            FrozenInstanceError
        ):

            state.is_materialised = True


class GatewaySignageSelectionTests(unittest.TestCase):

    def create_selection(self):

        return GatewaySignageSelection(

            desired_gateway_ids=(1, 2, 3),

            creation_gateway_ids=(3,),

            release_gateway_ids=(4,),

            retained_gateway_ids=(1, 2),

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

        selection = GatewaySignageSelection(

            desired_gateway_ids=(1,),

            creation_gateway_ids=(),

            release_gateway_ids=(),

            retained_gateway_ids=(1,),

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

            selection.creation_gateway_ids = ()


class GatewaySignageSelectorTests(unittest.TestCase):

    def setUp(self):

        self.camera_position = (
            0.0,
            0.0,
            0.0
        )

        self.policy = GatewaySignagePolicy(

            activation_distance=60.0,

            release_distance=80.0,

            maximum_materialised_signage=32,

            maximum_creations_per_update=1,

            maximum_releases_per_update=4,

            update_interval_seconds=0.1
        )

        self.selector = GatewaySignageSelector(
            policy=self.policy
        )


    def create_state(
        self,
        gateway_id,
        distance,
        is_materialised=False,
        has_metadata=True
    ):

        return GatewaySignageState(

            gateway_id=gateway_id,

            position=(distance, 0, 0),

            is_materialised=is_materialised,

            has_metadata=has_metadata
        )


    def select(
        self,
        states,
        camera_position=None,
        policy=None
    ):

        if camera_position is None:

            camera_position = self.camera_position

        if policy is None:

            selector = self.selector

        else:

            selector = GatewaySignageSelector(
                policy=policy
            )

        return selector.select(

            camera_position=camera_position,

            gateway_states=states
        )


    def test_default_policy(self):

        selector = GatewaySignageSelector()

        self.assertEqual(
            selector.policy,
            GatewaySignagePolicy()
        )


    def test_custom_policy_is_retained(self):

        self.assertIs(
            self.selector.policy,
            self.policy
        )


    def test_invalid_policy(self):

        with self.assertRaisesRegex(

            ValueError,

            "Policy must be"
        ):

            GatewaySignageSelector(
                policy={}
            )


    def test_empty_gateway_collection(self):

        selection = self.select(
            ()
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            ()
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            ()
        )

        self.assertEqual(
            selection.release_gateway_ids,
            ()
        )

        self.assertEqual(
            selection.retained_gateway_ids,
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

        values = (

            (0, 0),

            (0, 0, 0, 0),

            (float("nan"), 0, 0),

            (float("inf"), 0, 0),

            (True, 0, 0),

            ("0", 0, 0)
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Camera position must contain"
                ):

                    self.selector.select(

                        camera_position=value,

                        gateway_states=()
                    )


    def test_invalid_gateway_collection(self):

        with self.assertRaisesRegex(

            ValueError,

            "Gateway states must be iterable"
        ):

            self.select(
                None
            )


    def test_invalid_gateway_state(self):

        with self.assertRaisesRegex(

            ValueError,

            "Gateway states must contain"
        ):

            self.select(
                ({},)
            )


    def test_duplicate_gateway_ids(self):

        states = (

            self.create_state(1, 10),

            self.create_state(1, 20)
        )

        with self.assertRaisesRegex(

            ValueError,

            "Duplicate gateway ID: 1"
        ):

            self.select(
                states
            )


    def test_generator_input(self):

        states = (

            self.create_state(index, index)

            for index in range(3)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (0, 1, 2)
        )


    def test_gateway_at_camera_position(self):

        selection = self.select(
            (self.create_state(1, 0),)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )


    def test_gateway_inside_activation_distance(self):

        selection = self.select(
            (self.create_state(1, 59.9),)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )


    def test_activation_boundary_is_inclusive(self):

        selection = self.select(
            (self.create_state(1, 60),)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )


    def test_gateway_outside_activation_distance(self):

        selection = self.select(
            (self.create_state(1, 60.1),)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            ()
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            ()
        )


    def test_materialised_gateway_inside_activation_distance(self):

        selection = self.select(
            (self.create_state(1, 30, True),)
        )

        self.assertEqual(
            selection.retained_gateway_ids,
            (1,)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_materialised_gateway_inside_hysteresis_range(self):

        selection = self.select(
            (self.create_state(1, 70, True),)
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (1,)
        )

        self.assertEqual(
            selection.retained_gateway_ids,
            (1,)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_unmaterialised_gateway_inside_hysteresis_range(self):

        selection = self.select(
            (self.create_state(1, 70),)
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            ()
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_release_boundary_is_inclusive(self):

        selection = self.select(
            (self.create_state(1, 80, True),)
        )

        self.assertEqual(
            selection.retained_gateway_ids,
            (1,)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_gateway_outside_release_distance(self):

        selection = self.select(
            (self.create_state(1, 80.1, True),)
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (1,)
        )

        self.assertEqual(
            selection.retained_gateway_ids,
            ()
        )

        self.assertEqual(
            selection.projected_materialised_count,
            0
        )


    def test_gateway_without_metadata_is_not_created(self):

        state = self.create_state(

            gateway_id=1,

            distance=10,

            has_metadata=False
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            ()
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_materialised_gateway_without_metadata_is_released(self):

        state = self.create_state(

            gateway_id=1,

            distance=10,

            is_materialised=True,

            has_metadata=False
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (1,)
        )


    def test_three_dimensional_distance(self):

        state = GatewaySignageState(

            gateway_id=1,

            position=(20, 20, 60)
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            ()
        )


    def test_three_dimensional_activation_boundary(self):

        state = GatewaySignageState(

            gateway_id=1,

            position=(36, 48, 0)
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )


    def test_non_origin_camera_position(self):

        state = GatewaySignageState(

            gateway_id=1,

            position=(130, 140, 100)
        )

        selection = self.select(

            (state,),

            camera_position=(100, 100, 100)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )


    def test_negative_coordinates(self):

        state = GatewaySignageState(

            gateway_id=1,

            position=(-30, -40, 0)
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )


    def test_extreme_coordinates_do_not_cause_creation(self):

        state = GatewaySignageState(

            gateway_id=1,

            position=(1e308, 1e308, 1e308)
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            ()
        )


    def test_nearest_gateway_is_created_first(self):

        states = (

            self.create_state(1, 50),

            self.create_state(2, 10),

            self.create_state(3, 30)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (2, 3, 1)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (2,)
        )


    def test_equal_distance_prefers_materialised_gateway(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=1,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 20),

            self.create_state(2, 20, True)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (2,)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_equal_distance_uses_gateway_id(self):

        states = (

            self.create_state(9, 20),

            self.create_state(2, 20),

            self.create_state(5, 20)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (2, 5, 9)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (2,)
        )


    def test_selection_is_independent_of_input_order(self):

        states = (

            self.create_state(9, 20),

            self.create_state(2, 20),

            self.create_state(5, 90, True),

            self.create_state(3, 30, True)
        )

        first = self.select(
            states
        )

        second = self.select(
            reversed(states)
        )

        self.assertEqual(
            first,
            second
        )


    def test_desired_residency_limit(self):

        states = tuple(

            self.create_state(index, index)

            for index in range(60)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.desired_count,
            32
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            tuple(range(32))
        )


    def test_creation_operation_limit(self):

        policy = replace(

            self.policy,

            maximum_creations_per_update=3
        )

        states = tuple(

            self.create_state(index, index)

            for index in range(10)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (0, 1, 2)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_release_operation_limit(self):

        states = tuple(

            self.create_state(

                index,

                100 + index,

                True
            )

            for index in range(10)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (9, 8, 7, 6)
        )

        self.assertEqual(
            selection.retained_gateway_ids,
            (0, 1, 2, 3, 4, 5)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            6
        )


    def test_missing_metadata_has_release_priority(self):

        policy = replace(

            self.policy,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 100, True),

            self.create_state(2, 10, True, False)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (2,)
        )


    def test_equal_release_distances_use_gateway_id(self):

        states = (

            self.create_state(9, 100, True),

            self.create_state(2, 100, True),

            self.create_state(5, 100, True)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (2, 5, 9)
        )


    def test_nearer_gateway_displaces_resident_gateway(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=2,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 10, True),

            self.create_state(2, 70, True),

            self.create_state(3, 20)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (1, 3)
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (2,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (3,)
        )

        self.assertEqual(
            selection.retained_gateway_ids,
            (1,)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            2
        )


    def test_full_residency_without_displacement(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=2,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 10, True),

            self.create_state(2, 20, True),

            self.create_state(3, 30)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.desired_gateway_ids,
            (1, 2)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_creation_is_limited_by_available_capacity(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=3,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 10, True),

            self.create_state(2, 20, True),

            self.create_state(3, 30),

            self.create_state(4, 40)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (3,)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_creation_uses_capacity_from_scheduled_release(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=3,

            maximum_creations_per_update=3,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 90, True),

            self.create_state(2, 100, True),

            self.create_state(3, 110, True),

            self.create_state(4, 10),

            self.create_state(5, 20),

            self.create_state(6, 30)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (3,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (4,)
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_exceeded_residency_limit_prevents_creation(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=2,

            maximum_creations_per_update=2,

            maximum_releases_per_update=1
        )

        states = (

            self.create_state(1, 100, True),

            self.create_state(2, 110, True),

            self.create_state(3, 120, True),

            self.create_state(4, 130, True),

            self.create_state(5, 10)
        )

        selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (4,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            ()
        )

        self.assertEqual(
            selection.projected_materialised_count,
            3
        )


    def test_selection_does_not_modify_gateway_states(self):

        states = (

            self.create_state(1, 10),

            self.create_state(2, 100, True)
        )

        self.select(
            states
        )

        self.assertFalse(
            states[0].is_materialised
        )

        self.assertTrue(
            states[1].is_materialised
        )


    def test_repeated_selection_is_deterministic(self):

        states = (

            self.create_state(1, 10),

            self.create_state(2, 100, True)
        )

        first = self.select(
            states
        )

        for index in range(10):

            selection = self.select(
                states
            )

            self.assertEqual(
                selection,
                first
            )


    def test_repeated_updates_converge_to_desired_residency(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=4,

            maximum_creations_per_update=1,

            maximum_releases_per_update=2
        )

        states = tuple(

            self.create_state(

                index,

                index * 5,

                index >= 4
            )

            for index in range(8)
        )

        for index in range(10):

            selection = self.select(

                states,

                policy=policy
            )

            creation_ids = set(
                selection.creation_gateway_ids
            )

            release_ids = set(
                selection.release_gateway_ids
            )

            updated_states = []

            for state in states:

                is_materialised = (
                    state.is_materialised
                )

                if state.gateway_id in release_ids:

                    is_materialised = False

                if state.gateway_id in creation_ids:

                    is_materialised = True

                updated_state = replace(

                    state,

                    is_materialised=is_materialised
                )

                updated_states.append(
                    updated_state
                )

            states = tuple(
                updated_states
            )

            materialised_count = sum(

                state.is_materialised

                for state in states
            )

            self.assertLessEqual(

                materialised_count,

                policy.maximum_materialised_signage
            )

            self.assertEqual(

                materialised_count,

                selection.projected_materialised_count
            )

            if not selection.has_changes:

                break

        final_selection = self.select(

            states,

            policy=policy
        )

        self.assertEqual(
            final_selection.desired_gateway_ids,
            (0, 1, 2, 3)
        )

        self.assertEqual(
            final_selection.retained_gateway_ids,
            (0, 1, 2, 3)
        )

        self.assertFalse(
            final_selection.has_changes
        )


    def test_hysteresis_prevents_boundary_churn(self):

        state = self.create_state(
            1,
            60
        )

        selection = self.select(
            (state,)
        )

        self.assertEqual(
            selection.creation_gateway_ids,
            (1,)
        )

        state = replace(

            state,

            is_materialised=True
        )

        camera_positions = (

            (-1, 0, 0),

            (1, 0, 0),

            (-5, 0, 0),

            (5, 0, 0),

            (-20, 0, 0)
        )

        for position in camera_positions:

            with self.subTest(position=position):

                selection = self.select(

                    (state,),

                    camera_position=position
                )

                self.assertFalse(
                    selection.has_changes
                )

        selection = self.select(

            (state,),

            camera_position=(-21, 0, 0)
        )

        self.assertEqual(
            selection.release_gateway_ids,
            (1,)
        )

        state = replace(

            state,

            is_materialised=False
        )

        selection = self.select(

            (state,),

            camera_position=(-10, 0, 0)
        )

        self.assertFalse(
            selection.has_changes
        )


    def test_large_gateway_collection(self):

        states = tuple(

            self.create_state(

                gateway_id=index,

                distance=index % 120,

                is_materialised=index >= 9968
            )

            for index in range(10000)
        )

        selection = self.select(
            states
        )

        self.assertEqual(
            selection.desired_count,
            32
        )

        self.assertLessEqual(
            selection.creation_count,
            1
        )

        self.assertLessEqual(
            selection.release_count,
            4
        )

        self.assertLessEqual(
            selection.projected_materialised_count,
            32
        )

        creation_ids = set(
            selection.creation_gateway_ids
        )

        release_ids = set(
            selection.release_gateway_ids
        )

        retained_ids = set(
            selection.retained_gateway_ids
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


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )