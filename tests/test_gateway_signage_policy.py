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


class GatewaySignagePolicyTests(unittest.TestCase):

    def test_default_configuration(self):

        policy = GatewaySignagePolicy()

        self.assertEqual(
            policy.activation_distance,
            120.0
        )

        self.assertEqual(
            policy.release_distance,
            160.0
        )

        self.assertEqual(
            policy.maximum_materialised_signage,
            64
        )

        self.assertEqual(
            policy.maximum_creations_per_update,
            1
        )

        self.assertEqual(
            policy.maximum_releases_per_update,
            4
        )

        self.assertEqual(
            policy.update_interval_seconds,
            0.1
        )


    def test_custom_configuration(self):

        policy = GatewaySignagePolicy(

            activation_distance=100.0,

            release_distance=150.0,

            maximum_materialised_signage=64,

            maximum_creations_per_update=2,

            maximum_releases_per_update=8,

            update_interval_seconds=0.25
        )

        self.assertEqual(
            policy.activation_distance,
            100.0
        )

        self.assertEqual(
            policy.release_distance,
            150.0
        )

        self.assertEqual(
            policy.maximum_materialised_signage,
            64
        )

        self.assertEqual(
            policy.maximum_creations_per_update,
            2
        )

        self.assertEqual(
            policy.maximum_releases_per_update,
            8
        )

        self.assertEqual(
            policy.update_interval_seconds,
            0.25
        )


    def test_integer_distances_are_accepted(self):

        policy = GatewaySignagePolicy(

            activation_distance=40,

            release_distance=60
        )

        self.assertEqual(
            policy.activation_distance,
            40
        )

        self.assertEqual(
            policy.release_distance,
            60
        )


    def test_fractional_distances_are_accepted(self):

        policy = GatewaySignagePolicy(

            activation_distance=10.5,

            release_distance=20.75
        )

        self.assertEqual(
            policy.activation_distance,
            10.5
        )

        self.assertEqual(
            policy.release_distance,
            20.75
        )


    def test_invalid_activation_distance(self):

        values = (

            0,

            -1,

            float("inf"),

            float("-inf"),

            float("nan"),

            True,

            False,

            None,

            "60",

            (),

            10 ** 1000
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Activation distance must be"
                ):

                    GatewaySignagePolicy(
                        activation_distance=value
                    )


    def test_invalid_release_distance(self):

        values = (

            0,

            -1,

            float("inf"),

            float("-inf"),

            float("nan"),

            True,

            False,

            None,

            "80",

            (),

            10 ** 1000
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Release distance must be"
                ):

                    GatewaySignagePolicy(
                        release_distance=value
                    )


    def test_equal_activation_and_release_distances(self):

        with self.assertRaisesRegex(

            ValueError,

            "Release distance must be greater"
        ):

            GatewaySignagePolicy(

                activation_distance=60.0,

                release_distance=60.0
            )


    def test_release_distance_less_than_activation_distance(self):

        with self.assertRaisesRegex(

            ValueError,

            "Release distance must be greater"
        ):

            GatewaySignagePolicy(

                activation_distance=80.0,

                release_distance=60.0
            )


    def test_invalid_maximum_materialised_signage(self):

        values = (

            0,

            -1,

            32.0,

            1.5,

            float("inf"),

            float("nan"),

            True,

            False,

            None,

            "32",

            ()
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Maximum materialised signage must be"
                ):

                    GatewaySignagePolicy(
                        maximum_materialised_signage=value
                    )


    def test_invalid_maximum_creations_per_update(self):

        values = (

            0,

            -1,

            1.0,

            1.5,

            float("inf"),

            float("nan"),

            True,

            False,

            None,

            "1",

            ()
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Maximum creations per update must be"
                ):

                    GatewaySignagePolicy(
                        maximum_creations_per_update=value
                    )


    def test_invalid_maximum_releases_per_update(self):

        values = (

            0,

            -1,

            4.0,

            1.5,

            float("inf"),

            float("nan"),

            True,

            False,

            None,

            "4",

            ()
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Maximum releases per update must be"
                ):

                    GatewaySignagePolicy(
                        maximum_releases_per_update=value
                    )


    def test_creation_limit_exceeds_residency_limit(self):

        with self.assertRaisesRegex(

            ValueError,

            "Maximum creations per update must not exceed"
        ):

            GatewaySignagePolicy(

                maximum_materialised_signage=4,

                maximum_creations_per_update=5
            )


    def test_release_limit_exceeds_residency_limit(self):

        with self.assertRaisesRegex(

            ValueError,

            "Maximum releases per update must not exceed"
        ):

            GatewaySignagePolicy(

                maximum_materialised_signage=4,

                maximum_releases_per_update=5
            )


    def test_operation_limits_equal_residency_limit(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=4,

            maximum_creations_per_update=4,

            maximum_releases_per_update=4
        )

        self.assertEqual(
            policy.maximum_materialised_signage,
            4
        )

        self.assertEqual(
            policy.maximum_creations_per_update,
            4
        )

        self.assertEqual(
            policy.maximum_releases_per_update,
            4
        )


    def test_minimum_residency_configuration(self):

        policy = GatewaySignagePolicy(

            maximum_materialised_signage=1,

            maximum_creations_per_update=1,

            maximum_releases_per_update=1
        )

        self.assertEqual(
            policy.maximum_materialised_signage,
            1
        )


    def test_invalid_update_interval(self):

        values = (

            0,

            -0.1,

            float("inf"),

            float("-inf"),

            float("nan"),

            True,

            False,

            None,

            "0.1",

            (),

            10 ** 1000
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Update interval must be"
                ):

                    GatewaySignagePolicy(
                        update_interval_seconds=value
                    )


    def test_integer_update_interval_is_accepted(self):

        policy = GatewaySignagePolicy(
            update_interval_seconds=1
        )

        self.assertEqual(
            policy.update_interval_seconds,
            1
        )


    def test_activation_distance_squared(self):

        policy = GatewaySignagePolicy()

        self.assertEqual(
            policy.activation_distance_squared,
            14400.0
        )


    def test_release_distance_squared(self):

        policy = GatewaySignagePolicy()

        self.assertEqual(
            policy.release_distance_squared,
            25600.0
        )


    def test_hysteresis_distance(self):

        policy = GatewaySignagePolicy()

        self.assertEqual(
            policy.hysteresis_distance,
            40.0
        )


    def test_custom_squared_distances(self):

        policy = GatewaySignagePolicy(

            activation_distance=12.5,

            release_distance=25.5
        )

        self.assertAlmostEqual(
            policy.activation_distance_squared,
            156.25
        )

        self.assertAlmostEqual(
            policy.release_distance_squared,
            650.25
        )


    def test_custom_hysteresis_distance(self):

        policy = GatewaySignagePolicy(

            activation_distance=12.5,

            release_distance=25.5
        )

        self.assertAlmostEqual(
            policy.hysteresis_distance,
            13.0
        )


    def test_policy_is_immutable(self):

        policy = GatewaySignagePolicy()

        values = {

            "activation_distance": 40.0,

            "release_distance": 100.0,

            "maximum_materialised_signage": 64,

            "maximum_creations_per_update": 2,

            "maximum_releases_per_update": 8,

            "update_interval_seconds": 0.5
        }

        for name, value in values.items():

            with self.subTest(name=name):

                with self.assertRaises(
                    FrozenInstanceError
                ):

                    setattr(
                        policy,
                        name,
                        value
                    )


    def test_equivalent_policies_are_equal(self):

        first = GatewaySignagePolicy()

        second = GatewaySignagePolicy()

        self.assertEqual(
            first,
            second
        )

        self.assertEqual(
            hash(first),
            hash(second)
        )


    def test_different_policies_are_not_equal(self):

        first = GatewaySignagePolicy()

        second = GatewaySignagePolicy(
            activation_distance=50.0
        )

        self.assertNotEqual(
            first,
            second
        )


    def test_policy_replacement_preserves_original(self):

        original = GatewaySignagePolicy()

        updated = replace(

            original,

            activation_distance=80.0,

            release_distance=100.0
        )

        self.assertEqual(
            original.activation_distance,
            120.0
        )

        self.assertEqual(
            original.release_distance,
            160.0
        )

        self.assertEqual(
            updated.activation_distance,
            80.0
        )

        self.assertEqual(
            updated.release_distance,
            100.0
        )

        self.assertEqual(
            updated.maximum_materialised_signage,
            original.maximum_materialised_signage
        )

        self.assertIsNot(
            updated,
            original
        )


    def test_policy_replacement_validates_configuration(self):

        original = GatewaySignagePolicy()

        with self.assertRaisesRegex(

            ValueError,

            "Release distance must be greater"
        ):

            replace(
                original,
                activation_distance=original.release_distance + 1.0
            )

        self.assertEqual(
            original.activation_distance,
            120.0
        )

        self.assertEqual(
            original.release_distance,
            160.0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )