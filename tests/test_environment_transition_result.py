import unittest

from dataclasses import FrozenInstanceError

from unittest.mock import Mock

from models.environment_location import EnvironmentLocation

from models.gateway_arrival import GatewayArrival

from models.environment_transition_result import (
    EnvironmentTransitionResult
)


class EnvironmentTransitionResultTests(unittest.TestCase):

    def setUp(self):

        self.directory_location = EnvironmentLocation.directory(
            "C:\\"
        )

        self.hub_location = EnvironmentLocation.drive_hub()


    def test_default_properties(self):

        result = EnvironmentTransitionResult(
            successful=False
        )

        self.assertFalse(result.successful)

        self.assertTrue(result.failed)

        self.assertFalse(result.rejected)

        self.assertFalse(result.recovery_failed)

        self.assertFalse(result.destination_committed)

        self.assertFalse(result.used_fallback_arrival)

        self.assertIsNone(result.previous_location)

        self.assertIsNone(result.destination_location)

        self.assertIsNone(result.active_location)

        self.assertIsNone(result.arrival)

        self.assertIsNone(result.error_message)

        self.assertEqual(result.recovery_errors, ())


    def test_successful_result(self):

        result = EnvironmentTransitionResult(

            successful=True,

            destination_committed=True
        )

        self.assertTrue(result.successful)

        self.assertFalse(result.failed)

        self.assertFalse(result.rejected)

        self.assertTrue(result.destination_committed)


    def test_rejected_result(self):

        result = EnvironmentTransitionResult(

            successful=False,

            rejected=True,

            error_message="Transition rejected."
        )

        self.assertFalse(result.successful)

        self.assertFalse(result.failed)

        self.assertTrue(result.rejected)

        self.assertEqual(

            result.error_message,

            "Transition rejected."
        )


    def test_directory_to_hub_locations(self):

        result = EnvironmentTransitionResult(

            successful=True,

            previous_location=self.directory_location,

            destination_location=self.hub_location,

            active_location=self.hub_location,

            destination_committed=True
        )

        self.assertEqual(

            result.previous_location,

            self.directory_location
        )

        self.assertEqual(

            result.destination_location,

            self.hub_location
        )

        self.assertEqual(

            result.active_location,

            self.hub_location
        )


    def test_hub_to_directory_locations(self):

        result = EnvironmentTransitionResult(

            successful=True,

            previous_location=self.hub_location,

            destination_location=self.directory_location,

            active_location=self.directory_location,

            destination_committed=True
        )

        self.assertEqual(

            result.previous_location,

            self.hub_location
        )

        self.assertEqual(

            result.destination_location,

            self.directory_location
        )

        self.assertEqual(

            result.active_location,

            self.directory_location
        )


    def test_virtual_location_is_not_missing_location(self):

        result = EnvironmentTransitionResult(

            successful=True,

            active_location=self.hub_location
        )

        self.assertIsNotNone(
            result.active_location
        )

        self.assertTrue(
            result.active_location.is_drive_hub
        )

        self.assertIsNone(
            result.active_location.directory_path
        )


    def test_missing_arrival_is_not_fallback(self):

        result = EnvironmentTransitionResult(

            successful=False,

            arrival=None
        )

        self.assertFalse(
            result.used_fallback_arrival
        )


    def test_fallback_arrival(self):

        arrival = GatewayArrival(

            position=(0.0, 0.0, 1.7),

            orientation=(0.0, 0.0, 0.0)
        )

        result = EnvironmentTransitionResult(

            successful=True,

            arrival=arrival
        )

        self.assertTrue(
            result.used_fallback_arrival
        )

        self.assertIs(

            result.arrival,

            arrival
        )


    def test_reciprocal_arrival(self):

        arrival = GatewayArrival(

            position=(0.0, 0.0, 1.7),

            orientation=(0.0, 0.0, 0.0),

            reciprocal_gateway=Mock()
        )

        result = EnvironmentTransitionResult(

            successful=True,

            arrival=arrival
        )

        self.assertFalse(
            result.used_fallback_arrival
        )


    def test_recoverable_failure(self):

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.hub_location,

            destination_location=self.directory_location,

            active_location=self.hub_location,

            error_message="Preparation failed."
        )

        self.assertTrue(result.failed)

        self.assertFalse(result.recovery_failed)

        self.assertFalse(result.destination_committed)

        self.assertEqual(

            result.active_location,

            result.previous_location
        )


    def test_unrecoverable_failure(self):

        errors = (

            "Environment restoration failed.",

            "Camera restoration failed."
        )

        result = EnvironmentTransitionResult(

            successful=False,

            recovery_failed=True,

            recovery_errors=errors
        )

        self.assertTrue(result.failed)

        self.assertTrue(result.recovery_failed)

        self.assertEqual(

            result.recovery_errors,

            errors
        )


    def test_failure_after_destination_committed(self):

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.directory_location,

            destination_location=self.hub_location,

            active_location=self.hub_location,

            destination_committed=True,

            recovery_failed=True,

            error_message="Finalisation failed."
        )

        self.assertTrue(result.failed)

        self.assertTrue(result.destination_committed)

        self.assertTrue(result.recovery_failed)

        self.assertEqual(

            result.active_location,

            self.hub_location
        )


    def test_result_is_immutable(self):

        result = EnvironmentTransitionResult(
            successful=True
        )

        with self.assertRaises(FrozenInstanceError):

            result.successful = False


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )