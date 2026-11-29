import unittest

from types import SimpleNamespace

from unittest.mock import Mock
from unittest.mock import call

from models.camera_pose import CameraPose

from models.camera_state import CameraState

from models.gateway_arrival import GatewayArrival

from models.gateway_type import GatewayType

from models.gateway_metadata import GatewayMetadata

from models.gateway_intersection import GatewayIntersection

from models.gateway_crossing_event import GatewayCrossingEvent

from models.gateway_crossing_direction import (
    GatewayCrossingDirection
)

from models.environment_transition_result import (
    EnvironmentTransitionResult
)

from navigation.navigation_mode import NavigationMode

from navigation.environment_transition_controller import (
    EnvironmentTransitionController
)

from models.environment_location import EnvironmentLocation


class TransitionEnvironmentManager:

    def __init__(
        self,
        previous_environment,
        destination_environment
    ):

        self.active_environment = previous_environment

        self.destination_environment = destination_environment

        self.pending_environment = None

        self.previous_environment = None

        self.replacement_committed = False


    @property
    def active_location(self):

        if self.active_environment is None:

            return None

        if not self.active_environment.is_materialised:

            return None

        return self.active_environment.location


    @property
    def has_pending_replacement(self):

        return self.pending_environment is not None


    @property
    def replacement_in_progress(self):

        return self.has_pending_replacement


    def prepare_environment(
        self,
        location
    ):

        if location != self.destination_environment.location:

            raise ValueError(
                "Unexpected destination location."
            )

        self.previous_environment = (
            self.active_environment
        )

        self.pending_environment = (
            self.destination_environment
        )

        return self.pending_environment


    def commit_replacement(self):

        self.previous_environment.is_visible = False

        self.pending_environment.is_visible = True

        self.active_environment = (
            self.pending_environment
        )

        self.replacement_committed = True

        return self.active_environment


    def finalise_replacement(self):

        self.previous_environment.is_materialised = False

        self.previous_environment.is_visible = False

        self.pending_environment = None

        self.previous_environment = None

        self.replacement_committed = False

        return self.active_environment


    def rollback_replacement(self):

        self.pending_environment.is_visible = False

        self.pending_environment.is_materialised = False

        self.previous_environment.is_visible = True

        self.active_environment = (
            self.previous_environment
        )

        self.pending_environment = None

        self.previous_environment = None

        self.replacement_committed = False

        return self.active_environment


class EnvironmentTransitionControllerTests(unittest.TestCase):

    def setUp(self):

        self.previous_path = (
            r"C:\Projects"
        )

        self.destination_path = (
            r"C:\Projects\Example"
        )

        self.previous_location = EnvironmentLocation.directory(
            self.previous_path
        )

        self.destination_location = EnvironmentLocation.directory(
            self.destination_path
        )

        self.previous_environment = SimpleNamespace(

            location=self.previous_location,

            layout=object(),

            is_visible=True,

            is_materialised=True
        )

        self.destination_environment = SimpleNamespace(

            location=self.destination_location,

            layout=object(),

            is_visible=False,

            is_materialised=True
        )

        self.manager = TransitionEnvironmentManager(
            previous_environment=self.previous_environment,
            destination_environment=self.destination_environment
        )

        self.camera_state = CameraState(
            pose=CameraPose(
                position=(10.0, 20.0, 30.0),
                orientation=(45.0, 0.0, 0.0)
            ),
            reset_pose=CameraPose(
                position=(0.0, -100.0, 100.0),
                orientation=(0.0, -45.0, 0.0)
            ),
            navigation_mode=NavigationMode.FREE_FLIGHT
        )

        self.camera = Mock()

        self.camera.eye_height = 1.7

        self.camera.capture_state.return_value = (
            self.camera_state
        )

        self.monitor = Mock()

        self.monitor.enabled = True

        self.monitor.disable.side_effect = (
            self.disable_monitor
        )

        self.monitor.enable.side_effect = (
            self.enable_monitor
        )

        self.arrival = GatewayArrival(
            position=(0.0, -30.0, 1.7),
            orientation=(0.0, 0.0, 0.0),
            reciprocal_gateway=None
        )

        self.overview = CameraPose(
            position=(0.0, -200.0, 150.0),
            orientation=(0.0, -45.0, 0.0)
        )

        self.arrival_resolver = Mock()

        self.arrival_resolver.resolve_location.return_value = (
            self.arrival
        )

        self.overview_resolver = Mock()

        self.overview_resolver.resolve.return_value = (
            self.overview
        )

        self.operations = Mock()

        self.instrument_manager()

        self.operations.attach_mock(
            self.camera,
            "camera"
        )

        self.operations.attach_mock(
            self.monitor,
            "monitor"
        )

        self.operations.attach_mock(
            self.arrival_resolver,
            "arrival"
        )

        self.operations.attach_mock(
            self.overview_resolver,
            "overview"
        )

        self.controller = EnvironmentTransitionController(
            environment_manager=self.manager,
            camera_controller=self.camera,
            crossing_monitor=self.monitor,
            arrival_resolver=self.arrival_resolver,
            overview_resolver=self.overview_resolver
        )

        self.controller.logger = Mock()


    def instrument_manager(self):

        for method_name in (

            "prepare_environment",

            "commit_replacement",

            "finalise_replacement",

            "rollback_replacement"
        ):

            method = getattr(
                self.manager,
                method_name
            )

            instrumented = Mock(
                side_effect=method
            )

            setattr(
                self.manager,
                method_name,
                instrumented
            )

            self.operations.attach_mock(
                instrumented,
                method_name
            )


    def disable_monitor(self):

        self.monitor.enabled = False


    def enable_monitor(self):

        self.monitor.enabled = True


    def create_event(
        self,
        destination_path=None,
        gateway_type=GatewayType.CHILD_DIRECTORY
    ):

        if gateway_type == GatewayType.DRIVE_HUB:

            destination_path = None

            name = "Drive Hub"

        else:

            if destination_path is None:

                destination_path = (
                    self.destination_path
                )

            name = "Example"

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination_path,

            gateway_type=gateway_type
        )

        intersection = GatewayIntersection(

            position=(0.0, 0.0, 1.7),

            direction=GatewayCrossingDirection.FRONT_TO_BACK,

            segment_fraction=0.5
        )

        event = GatewayCrossingEvent(

            metadata=metadata,

            intersection=intersection,

            world_position=(0.0, -50.0, 1.7)
        )

        return event


    def execute_transition(self):

        result = self.controller.transition(
            self.create_event()
        )

        return result


    def assert_previous_environment_restored(self):

        self.assertIs(
            self.manager.active_environment,
            self.previous_environment
        )

        self.assertTrue(
            self.previous_environment.is_visible
        )

        self.assertTrue(
            self.previous_environment.is_materialised
        )

        self.assertFalse(
            self.manager.has_pending_replacement
        )


    def assert_recoverable_failure(
        self,
        result
    ):

        self.assertFalse(
            result.successful
        )

        self.assertTrue(
            result.failed
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertFalse(
            result.destination_committed
        )

        self.assertFalse(
            self.controller.recovery_required
        )

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertTrue(
            self.monitor.enabled
        )

        self.assert_previous_environment_restored()


    def assert_unrecoverable_failure(
        self,
        result
    ):

        self.assertFalse(
            result.successful
        )

        self.assertTrue(
            result.recovery_failed
        )

        self.assertTrue(
            self.controller.recovery_required
        )

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertFalse(
            self.monitor.enabled
        )

        self.assertTrue(
            result.recovery_errors
        )


    def test_initial_controller_state(self):

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertFalse(
            self.controller.recovery_required
        )


    def test_default_resolvers(self):

        controller = EnvironmentTransitionController(
            environment_manager=self.manager,
            camera_controller=self.camera,
            crossing_monitor=self.monitor
        )

        self.assertEqual(
            controller.arrival_resolver.arrival_height,
            1.7
        )

        self.assertEqual(
            controller.overview_resolver.distance_multiplier,
            0.8
        )


    def test_default_arrival_height_matches_camera(self):

        self.camera.eye_height = 2.0

        controller = EnvironmentTransitionController(
            environment_manager=self.manager,
            camera_controller=self.camera,
            crossing_monitor=self.monitor
        )

        self.assertEqual(
            controller.arrival_resolver.arrival_height,
            2.0
        )


    def test_injected_resolvers_preserved(self):

        self.assertIs(
            self.controller.arrival_resolver,
            self.arrival_resolver
        )

        self.assertIs(
            self.controller.overview_resolver,
            self.overview_resolver
        )


    def test_successful_transition_returns_result(self):

        result = self.execute_transition()

        self.assertIsInstance(
            result,
            EnvironmentTransitionResult
        )

        self.assertTrue(
            result.successful
        )

        self.assertFalse(
            result.failed
        )

        self.assertFalse(
            result.rejected
        )

        self.assertTrue(
            result.destination_committed
        )


    def test_successful_transition_locations(self):

        result = self.execute_transition()

        self.assertEqual(

            result.previous_location,

            self.previous_location
        )

        self.assertEqual(

            result.destination_location,

            self.destination_location
        )

        self.assertEqual(

            result.active_location,

            self.destination_location
        )


    def test_successful_transition_arrival(self):

        result = self.execute_transition()

        self.assertIs(
            result.arrival,
            self.arrival
        )

        self.assertTrue(
            result.used_fallback_arrival
        )


    def test_successful_transition_activates_destination(self):

        self.execute_transition()

        self.assertIs(
            self.manager.active_environment,
            self.destination_environment
        )

        self.assertTrue(
            self.destination_environment.is_visible
        )


    def test_successful_transition_releases_previous(self):

        self.execute_transition()

        self.assertFalse(
            self.previous_environment.is_materialised
        )

        self.assertFalse(
            self.previous_environment.is_visible
        )

        self.assertFalse(
            self.manager.has_pending_replacement
        )


    def test_successful_transition_clears_busy_state(self):

        self.execute_transition()

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertFalse(
            self.controller.recovery_required
        )


    def test_successful_transition_restores_monitoring(self):

        self.execute_transition()

        self.assertTrue(
            self.monitor.enabled
        )

        self.monitor.disable.assert_called_once_with()

        self.monitor.enable.assert_called_once_with()


    def test_previously_disabled_monitor_remains_disabled(self):

        self.monitor.enabled = False

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )

        self.assertFalse(
            self.monitor.enabled
        )

        self.monitor.enable.assert_not_called()


    def test_successful_transition_operation_order(self):

        self.execute_transition()

        expected_calls = [

            call.monitor.disable(),

            call.camera.capture_state(),

            call.prepare_environment(
                self.destination_location
            ),

            call.arrival.resolve_location(

                previous_location=self.previous_location,

                destination_layout=self.destination_environment.layout,

                departure_gateway_type=GatewayType.CHILD_DIRECTORY
            ),

            call.overview.resolve(
                self.destination_environment.layout
            ),

            call.commit_replacement(),

            call.camera.reposition(
                position=self.arrival.position,
                orientation=self.arrival.orientation,
                navigation_mode=NavigationMode.FREE_FLIGHT
            ),

            call.camera.set_reset_position(
                position=self.overview.position,
                orientation=self.overview.orientation
            ),

            call.monitor.enable(),

            call.finalise_replacement()
        ]

        self.assertEqual(
            self.operations.mock_calls,
            expected_calls
        )


    def test_parent_gateway_supported(self):

        event = self.create_event(
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.successful
        )

        self.arrival_resolver.resolve_location.assert_called_once_with(

            previous_location=self.previous_location,

            destination_layout=self.destination_environment.layout,

            departure_gateway_type=GatewayType.PARENT_DIRECTORY
        )


    def test_ground_navigation_mode_preserved(self):

        self.camera.capture_state.return_value = (
            CameraState(
                pose=self.camera_state.pose,
                reset_pose=self.camera_state.reset_pose,
                navigation_mode=NavigationMode.GROUND_LEVEL
            )
        )

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )

        self.camera.reposition.assert_called_once_with(
            position=self.arrival.position,
            orientation=self.arrival.orientation,
            navigation_mode=NavigationMode.GROUND_LEVEL
        )


    def test_reset_target_uses_overview(self):

        self.execute_transition()

        self.camera.set_reset_position.assert_called_once_with(
            position=self.overview.position,
            orientation=self.overview.orientation
        )


    def test_successful_transition_does_not_restore_camera(self):

        self.execute_transition()

        self.camera.restore_state.assert_not_called()


    def test_successful_transition_does_not_rollback(self):

        self.execute_transition()

        self.manager.rollback_replacement.assert_not_called()


    def test_invalid_event_rejected(self):

        with self.assertRaises(TypeError):

            self.controller.transition(
                None
            )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_drive_gateway_rejected_from_directory(self):

        event = self.create_event(
            gateway_type=GatewayType.DRIVE
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )

        self.assertFalse(
            result.successful
        )

        self.assertFalse(
            result.failed
        )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_same_directory_rejected(self):

        event = self.create_event(
            destination_path=self.previous_path
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_same_directory_case_insensitive(self):

        event = self.create_event(
            destination_path=r"c:\PROJECTS"
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )


    def test_same_directory_normalised_path(self):

        event = self.create_event(
            destination_path=r"C:\Projects\Example\.."
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )


    def test_no_active_environment_rejected(self):

        self.manager.active_environment = None

        result = self.execute_transition()

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_pending_replacement_rejected(self):

        self.manager.pending_environment = (
            self.destination_environment
        )

        result = self.execute_transition()

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_busy_controller_rejected(self):

        self.controller.transition_in_progress = True

        result = self.execute_transition()

        self.assertTrue(
            result.rejected
        )

        self.assertTrue(
            self.controller.transition_in_progress
        )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_recovery_required_rejects_transition(self):

        self.controller.recovery_required = True

        result = self.execute_transition()

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(
            self.operations.mock_calls,
            []
        )


    def test_reentrant_transition_rejected(self):

        nested_results = []

        def resolve(**kwargs):

            nested_result = self.execute_transition()

            nested_results.append(
                nested_result
            )

            return self.arrival

        self.arrival_resolver.resolve_location.side_effect = (
            resolve
        )

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )

        self.assertEqual(
            len(nested_results),
            1
        )

        self.assertTrue(
            nested_results[0].rejected
        )

        self.manager.prepare_environment.assert_called_once()


    def test_camera_capture_failure(self):

        self.camera.capture_state.side_effect = (
            RuntimeError("Camera capture failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.manager.prepare_environment.assert_not_called()

        self.camera.restore_state.assert_not_called()


    def test_preparation_failure(self):

        self.manager.prepare_environment.side_effect = (
            RuntimeError("Preparation failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.assertEqual(
            result.error_message,
            "Preparation failed."
        )

        self.manager.commit_replacement.assert_not_called()

        self.manager.rollback_replacement.assert_not_called()

        self.camera.reposition.assert_not_called()


    def test_arrival_resolution_failure(self):

        self.arrival_resolver.resolve_location.side_effect = (
            RuntimeError("Arrival resolution failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.manager.rollback_replacement.assert_called_once()

        self.manager.commit_replacement.assert_not_called()

        self.camera.restore_state.assert_not_called()


    def test_overview_resolution_failure(self):

        self.overview_resolver.resolve.side_effect = (
            RuntimeError("Overview resolution failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.manager.rollback_replacement.assert_called_once()

        self.manager.commit_replacement.assert_not_called()


    def test_commit_failure_with_pending_replacement(self):

        self.manager.commit_replacement.side_effect = (
            RuntimeError("Commit failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.manager.rollback_replacement.assert_called_once()

        self.camera.reposition.assert_not_called()


    def test_commit_failure_with_internal_rollback(self):

        def commit():

            self.manager.rollback_replacement()

            raise RuntimeError(
                "Commit failed."
            )

        self.manager.commit_replacement.side_effect = (
            commit
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.manager.rollback_replacement.assert_called_once()


    def test_commit_failure_with_hidden_previous_environment(self):

        def commit():

            self.manager.rollback_replacement()

            self.previous_environment.is_visible = False

            raise RuntimeError(
                "Commit recovery failed."
            )

        self.manager.commit_replacement.side_effect = (
            commit
        )

        result = self.execute_transition()

        self.assert_unrecoverable_failure(
            result
        )


    def test_camera_reposition_failure(self):

        self.camera.reposition.side_effect = (
            RuntimeError("Camera reposition failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.camera.restore_state.assert_called_once_with(
            self.camera_state
        )

        self.manager.rollback_replacement.assert_called_once()

        self.manager.finalise_replacement.assert_not_called()


    def test_reset_target_failure(self):

        self.camera.set_reset_position.side_effect = (
            RuntimeError("Reset target failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.camera.restore_state.assert_called_once_with(
            self.camera_state
        )

        self.manager.rollback_replacement.assert_called_once()


    def test_monitor_enable_failure_can_be_recovered(self):

        self.monitor.enable.side_effect = [

            RuntimeError("Monitor reset failed."),

            None
        ]

        def enable():

            if self.monitor.enable.call_count == 1:

                raise RuntimeError(
                    "Monitor reset failed."
                )

            self.enable_monitor()

        self.monitor.enable.side_effect = (
            enable
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.assertEqual(
            self.monitor.enable.call_count,
            2
        )

        self.manager.finalise_replacement.assert_not_called()


    def test_persistent_monitor_enable_failure(self):

        self.monitor.enable.side_effect = (
            RuntimeError("Monitor reset failed.")
        )

        result = self.execute_transition()

        self.assert_unrecoverable_failure(
            result
        )

        self.assert_previous_environment_restored()


    def test_finalisation_failure_before_release(self):

        self.manager.finalise_replacement.side_effect = (
            RuntimeError("Finalisation failed.")
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )

        self.camera.restore_state.assert_called_once_with(
            self.camera_state
        )

        self.manager.rollback_replacement.assert_called_once()


    def test_finalisation_failure_after_release(self):

        finalise = (
            self.manager.finalise_replacement.side_effect
        )

        def fail_after_finalisation():

            finalise()

            raise RuntimeError(
                "Finalisation failed after release."
            )

        self.manager.finalise_replacement.side_effect = (
            fail_after_finalisation
        )

        result = self.execute_transition()

        self.assert_unrecoverable_failure(
            result
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertEqual(

            result.active_location,

            self.destination_location
        )

        self.manager.rollback_replacement.assert_not_called()

        self.camera.restore_state.assert_not_called()


    def test_environment_rollback_failure(self):

        self.arrival_resolver.resolve_location.side_effect = (
            RuntimeError("Arrival resolution failed.")
        )

        self.manager.rollback_replacement.side_effect = (
            RuntimeError("Rollback failed.")
        )

        result = self.execute_transition()

        self.assert_unrecoverable_failure(
            result
        )

        self.assertIn(
            "Restore previous environment: Rollback failed.",
            result.recovery_errors
        )


    def test_camera_restoration_failure(self):

        self.camera.reposition.side_effect = (
            RuntimeError("Reposition failed.")
        )

        self.camera.restore_state.side_effect = (
            RuntimeError("Camera restoration failed.")
        )

        result = self.execute_transition()

        self.assert_unrecoverable_failure(
            result
        )

        self.assert_previous_environment_restored()

        self.assertIn(
            "Restore camera state: Camera restoration failed.",
            result.recovery_errors
        )


    def test_multiple_recovery_failures_reported(self):

        self.camera.reposition.side_effect = (
            RuntimeError("Reposition failed.")
        )

        self.manager.rollback_replacement.side_effect = (
            RuntimeError("Rollback failed.")
        )

        self.camera.restore_state.side_effect = (
            RuntimeError("Camera restoration failed.")
        )

        result = self.execute_transition()

        self.assert_unrecoverable_failure(
            result
        )

        self.assertEqual(
            len(result.recovery_errors),
            2
        )


    def test_recovery_restores_environment_before_camera(self):

        self.camera.reposition.side_effect = (
            RuntimeError("Reposition failed.")
        )

        def restore(state):

            self.assert_previous_environment_restored()

        self.camera.restore_state.side_effect = (
            restore
        )

        result = self.execute_transition()

        self.assert_recoverable_failure(
            result
        )


    def test_recovery_does_not_enable_previously_disabled_monitor(self):

        self.monitor.enabled = False

        self.manager.prepare_environment.side_effect = (
            RuntimeError("Preparation failed.")
        )

        result = self.execute_transition()

        self.assertFalse(
            result.successful
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertFalse(
            self.monitor.enabled
        )

        self.monitor.enable.assert_not_called()


    def test_retry_after_preparation_failure(self):

        prepare = (
            self.manager.prepare_environment.side_effect
        )

        self.manager.prepare_environment.side_effect = (
            RuntimeError("Preparation failed.")
        )

        first_result = self.execute_transition()

        self.assert_recoverable_failure(
            first_result
        )

        self.manager.prepare_environment.side_effect = (
            prepare
        )

        second_result = self.execute_transition()

        self.assertTrue(
            second_result.successful
        )


    def test_retry_after_recovery_failure_rejected(self):

        self.arrival_resolver.resolve_location.side_effect = (
            RuntimeError("Arrival resolution failed.")
        )

        self.manager.rollback_replacement.side_effect = (
            RuntimeError("Rollback failed.")
        )

        first_result = self.execute_transition()

        self.assert_unrecoverable_failure(
            first_result
        )

        second_result = self.execute_transition()

        self.assertTrue(
            second_result.rejected
        )

        self.manager.prepare_environment.assert_called_once()


    def test_monitor_disabled_during_preparation(self):

        prepare = (
            self.manager.prepare_environment.side_effect
        )

        def prepare_environment(directory_path):

            self.assertFalse(
                self.monitor.enabled
            )

            return prepare(
                directory_path
            )

        self.manager.prepare_environment.side_effect = (
            prepare_environment
        )

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )


    def test_monitor_disabled_during_camera_reposition(self):

        def reposition(**kwargs):

            self.assertFalse(
                self.monitor.enabled
            )

        self.camera.reposition.side_effect = (
            reposition
        )

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )


    def test_monitor_enabled_against_destination(self):

        def enable():

            self.assertIs(
                self.manager.active_environment,
                self.destination_environment
            )

            self.assertTrue(
                self.manager.has_pending_replacement
            )

            self.enable_monitor()

        self.monitor.enable.side_effect = (
            enable
        )

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )


    def test_previous_environment_retained_during_reposition(self):

        def reposition(**kwargs):

            self.assertTrue(
                self.previous_environment.is_materialised
            )

            self.assertFalse(
                self.previous_environment.is_visible
            )

        self.camera.reposition.side_effect = (
            reposition
        )

        result = self.execute_transition()

        self.assertTrue(
            result.successful
        )


    def configure_hub_to_directory(self):

        self.previous_location = (
            EnvironmentLocation.drive_hub()
        )

        self.destination_path = "C:\\"

        self.destination_location = (
            EnvironmentLocation.directory(
                self.destination_path
            )
        )

        self.previous_environment.location = (
            self.previous_location
        )

        self.destination_environment.location = (
            self.destination_location
        )

        event = self.create_event(

            destination_path=self.destination_path,

            gateway_type=GatewayType.DRIVE
        )

        return event


    def configure_directory_to_hub(self):

        self.previous_path = "C:\\"

        self.previous_location = (
            EnvironmentLocation.directory(
                self.previous_path
            )
        )

        self.destination_location = (
            EnvironmentLocation.drive_hub()
        )

        self.previous_environment.location = (
            self.previous_location
        )

        self.destination_environment.location = (
            self.destination_location
        )

        event = self.create_event(

            gateway_type=GatewayType.DRIVE_HUB
        )

        return event


    def assert_successful_mixed_transition(
        self,
        result
    ):

        self.assertTrue(
            result.successful
        )

        self.assertFalse(
            result.rejected
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertEqual(

            result.previous_location,

            self.previous_location
        )

        self.assertEqual(

            result.destination_location,

            self.destination_location
        )

        self.assertEqual(

            result.active_location,

            self.destination_location
        )

        self.assertIs(

            self.manager.active_environment,

            self.destination_environment
        )

        self.assertTrue(
            self.destination_environment.is_visible
        )

        self.assertTrue(
            self.destination_environment.is_materialised
        )

        self.assertFalse(
            self.previous_environment.is_visible
        )

        self.assertFalse(
            self.previous_environment.is_materialised
        )

        self.assertFalse(
            self.manager.replacement_in_progress
        )

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertFalse(
            self.controller.recovery_required
        )


    def test_drive_hub_to_directory_transition(self):

        event = self.configure_hub_to_directory()

        result = self.controller.transition(
            event
        )

        self.assert_successful_mixed_transition(
            result
        )


    def test_directory_to_drive_hub_transition(self):

        event = self.configure_directory_to_hub()

        result = self.controller.transition(
            event
        )

        self.assert_successful_mixed_transition(
            result
        )


    def test_drive_hub_transition_prepares_directory_location(self):

        event = self.configure_hub_to_directory()

        self.controller.transition(
            event
        )

        self.manager.prepare_environment.assert_called_once_with(

            self.destination_location
        )


    def test_directory_transition_prepares_virtual_location(self):

        event = self.configure_directory_to_hub()

        self.controller.transition(
            event
        )

        self.manager.prepare_environment.assert_called_once_with(

            EnvironmentLocation.drive_hub()
        )


    def test_drive_hub_departure_arrival_resolution(self):

        event = self.configure_hub_to_directory()

        self.controller.transition(
            event
        )

        self.arrival_resolver.resolve_location.assert_called_once_with(

            previous_location=self.previous_location,

            destination_layout=self.destination_environment.layout,

            departure_gateway_type=GatewayType.DRIVE
        )


    def test_directory_departure_arrival_resolution(self):

        event = self.configure_directory_to_hub()

        self.controller.transition(
            event
        )

        self.arrival_resolver.resolve_location.assert_called_once_with(

            previous_location=self.previous_location,

            destination_layout=self.destination_environment.layout,

            departure_gateway_type=GatewayType.DRIVE_HUB
        )


    def test_drive_hub_transition_preserves_ground_navigation(self):

        event = self.configure_hub_to_directory()

        self.camera.capture_state.return_value = CameraState(

            pose=self.camera_state.pose,

            reset_pose=self.camera_state.reset_pose,

            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        result = self.controller.transition(
            event
        )

        self.assert_successful_mixed_transition(
            result
        )

        self.camera.reposition.assert_called_once_with(

            position=self.arrival.position,

            orientation=self.arrival.orientation,

            navigation_mode=NavigationMode.GROUND_LEVEL
        )


    def test_return_to_hub_preserves_disabled_monitor(self):

        event = self.configure_directory_to_hub()

        self.monitor.enabled = False

        result = self.controller.transition(
            event
        )

        self.assert_successful_mixed_transition(
            result
        )

        self.assertFalse(
            self.monitor.enabled
        )

        self.monitor.enable.assert_not_called()


    def test_return_to_hub_updates_camera_reset_target(self):

        event = self.configure_directory_to_hub()

        result = self.controller.transition(
            event
        )

        self.assert_successful_mixed_transition(
            result
        )

        self.camera.set_reset_position.assert_called_once_with(

            position=self.overview.position,

            orientation=self.overview.orientation
        )


    def test_gateway_transition_compatibility_matrix(self):

        directory = EnvironmentLocation.directory(
            "C:\\"
        )

        hub = EnvironmentLocation.drive_hub()

        supported = {

            (
                GatewayType.CHILD_DIRECTORY,
                directory,
                directory
            ),

            (
                GatewayType.PARENT_DIRECTORY,
                directory,
                directory
            ),

            (
                GatewayType.DRIVE,
                hub,
                directory
            ),

            (
                GatewayType.DRIVE_HUB,
                directory,
                hub
            )
        }

        for gateway_type in GatewayType:

            for previous_location in (directory, hub):

                for destination_location in (directory, hub):

                    with self.subTest(

                        gateway_type=gateway_type,

                        previous_location=previous_location,

                        destination_location=destination_location
                    ):

                        expected = (

                            gateway_type,

                            previous_location,

                            destination_location

                        ) in supported

                        actual = self.controller.is_supported_transition(

                            previous_location=previous_location,

                            destination_location=destination_location,

                            gateway_type=gateway_type
                        )

                        self.assertEqual(

                            actual,

                            expected
                        )


    def test_child_gateway_rejected_from_hub(self):

        self.configure_hub_to_directory()

        event = self.create_event(

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(

            result.active_location,

            self.previous_location
        )

        self.assertEqual(

            self.operations.mock_calls,

            []
        )


    def test_parent_gateway_rejected_from_hub(self):

        self.configure_hub_to_directory()

        event = self.create_event(

            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(

            self.operations.mock_calls,

            []
        )


    def test_drive_hub_gateway_rejected_from_hub(self):

        self.configure_hub_to_directory()

        event = self.create_event(

            gateway_type=GatewayType.DRIVE_HUB
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )

        self.assertEqual(

            result.destination_location,

            EnvironmentLocation.drive_hub()
        )

        self.assertEqual(

            self.operations.mock_calls,

            []
        )


    def test_relative_gateway_destination_rejected(self):

        event = self.create_event(

            destination_path="Projects"
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.rejected
        )

        self.assertFalse(
            result.failed
        )

        self.assertIsNone(
            result.destination_location
        )

        self.assertIn(

            "Invalid gateway destination",

            result.error_message
        )

        self.assertEqual(

            self.operations.mock_calls,

            []
        )


    def test_unmaterialised_active_environment_rejected(self):

        self.previous_environment.is_materialised = False

        result = self.execute_transition()

        self.assertTrue(
            result.rejected
        )

        self.assertIsNone(
            result.active_location
        )

        self.assertEqual(

            self.operations.mock_calls,

            []
        )


    def test_drive_enumeration_failure_restores_directory(self):

        event = self.configure_directory_to_hub()

        self.manager.prepare_environment.side_effect = (

            RuntimeError("Drive enumeration failed.")
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            result
        )

        self.assertEqual(

            result.active_location,

            self.previous_location
        )

        self.assertEqual(

            result.destination_location,

            EnvironmentLocation.drive_hub()
        )

        self.assertIsNone(
            result.arrival
        )

        self.camera.reposition.assert_not_called()


    def test_directory_enumeration_failure_restores_hub(self):

        event = self.configure_hub_to_directory()

        self.manager.prepare_environment.side_effect = (

            RuntimeError("Directory enumeration failed.")
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            result
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )

        self.assertIsNone(
            result.arrival
        )

        self.manager.commit_replacement.assert_not_called()


    def test_hub_arrival_resolution_failure(self):

        event = self.configure_directory_to_hub()

        self.arrival_resolver.resolve_location.side_effect = (

            RuntimeError("Arrival resolution failed.")
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            result
        )

        self.manager.rollback_replacement.assert_called_once()

        self.manager.commit_replacement.assert_not_called()

        self.assertFalse(
            self.destination_environment.is_materialised
        )


    def test_directory_arrival_resolution_failure_restores_hub(self):

        event = self.configure_hub_to_directory()

        self.arrival_resolver.resolve_location.side_effect = (

            RuntimeError("Arrival resolution failed.")
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            result
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )

        self.manager.rollback_replacement.assert_called_once()


    def test_camera_failure_when_entering_directory(self):

        event = self.configure_hub_to_directory()

        self.camera.reposition.side_effect = (

            RuntimeError("Camera reposition failed.")
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            result
        )

        self.camera.restore_state.assert_called_once_with(

            self.camera_state
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )


    def test_camera_failure_when_returning_to_hub(self):

        event = self.configure_directory_to_hub()

        self.camera.reposition.side_effect = (

            RuntimeError("Camera reposition failed.")
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            result
        )

        self.camera.restore_state.assert_called_once_with(

            self.camera_state
        )

        self.assertEqual(

            result.active_location,

            self.previous_location
        )


    def test_hub_transition_failure_after_finalisation(self):

        event = self.configure_directory_to_hub()

        finalise = (
            self.manager.finalise_replacement.side_effect
        )

        def fail_after_finalisation():

            finalise()

            raise RuntimeError(
                "Finalisation failed after release."
            )

        self.manager.finalise_replacement.side_effect = (

            fail_after_finalisation
        )

        result = self.controller.transition(
            event
        )

        self.assert_unrecoverable_failure(
            result
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )

        self.assertIs(

            result.arrival,

            self.arrival
        )

        self.manager.rollback_replacement.assert_not_called()

        self.camera.restore_state.assert_not_called()


    def test_directory_transition_failure_after_finalisation(self):

        event = self.configure_hub_to_directory()

        finalise = (
            self.manager.finalise_replacement.side_effect
        )

        def fail_after_finalisation():

            finalise()

            raise RuntimeError(
                "Finalisation failed after release."
            )

        self.manager.finalise_replacement.side_effect = (

            fail_after_finalisation
        )

        result = self.controller.transition(
            event
        )

        self.assert_unrecoverable_failure(
            result
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertEqual(

            result.active_location,

            self.destination_location
        )

        self.manager.rollback_replacement.assert_not_called()

        self.camera.restore_state.assert_not_called()


    def test_retry_hub_transition_after_preparation_failure(self):

        event = self.configure_directory_to_hub()

        prepare = (
            self.manager.prepare_environment.side_effect
        )

        self.manager.prepare_environment.side_effect = (

            RuntimeError("Preparation failed.")
        )

        first_result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(
            first_result
        )

        self.manager.prepare_environment.side_effect = (
            prepare
        )

        second_result = self.controller.transition(
            event
        )

        self.assert_successful_mixed_transition(
            second_result
        )


    def test_mixed_transition_rejected_after_recovery_failure(self):

        event = self.configure_hub_to_directory()

        self.camera.reposition.side_effect = (

            RuntimeError("Camera reposition failed.")
        )

        self.manager.rollback_replacement.side_effect = (

            RuntimeError("Rollback failed.")
        )

        first_result = self.controller.transition(
            event
        )

        self.assert_unrecoverable_failure(
            first_result
        )

        second_result = self.controller.transition(
            event
        )

        self.assertTrue(
            second_result.rejected
        )

        self.manager.prepare_environment.assert_called_once()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )