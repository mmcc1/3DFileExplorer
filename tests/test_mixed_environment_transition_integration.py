import math

import unittest

from dataclasses import replace

from unittest.mock import Mock
from unittest.mock import patch

import test_mixed_environment_integration as integration

from models.camera_pose import CameraPose

from models.camera_state import CameraState

from models.directory_snapshot import DirectorySnapshot

from models.environment_location import EnvironmentLocation

from models.gateway_type import GatewayType

from models.gateway_intersection import GatewayIntersection

from models.gateway_crossing_event import GatewayCrossingEvent

from models.gateway_crossing_direction import (
    GatewayCrossingDirection
)

from navigation.navigation_mode import NavigationMode

from navigation.gateway_arrival_resolver import (
    GatewayArrivalResolver
)

from navigation.environment_overview_resolver import (
    EnvironmentOverviewResolver
)

from navigation.environment_transition_controller import (
    EnvironmentTransitionController
)

from rendering.environment_renderer import EnvironmentRenderer

from rendering.drive_hub_renderer import DriveHubRenderer

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)

class MixedEnvironmentTransitionIntegrationTests(unittest.TestCase):

    file_rendering_mode = FileRenderingMode.INDIVIDUAL

    gateway_structure_rendering_mode = (
        GatewayStructureRenderingMode.INDIVIDUAL
    )

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.EAGER
    )

    def setUp(self):

        self.fixture = integration.MixedEnvironmentIntegrationTests()

        self.fixture.file_rendering_mode = (
            self.file_rendering_mode
        )

        self.fixture.gateway_structure_rendering_mode = (
            self.gateway_structure_rendering_mode
        )

        self.fixture.gateway_signage_rendering_mode = (
            self.gateway_signage_rendering_mode
        )

        self.fixture.setUp()

        self.addCleanup(
            self.fixture.tearDown
        )

        self.manager = self.fixture.manager

        self.hub_location = self.fixture.hub_location

        self.root_location = self.fixture.root_location

        self.child_location = self.fixture.child_location

        self.second_drive_location = EnvironmentLocation.directory(
            "D:\\"
        )

        self.fixture.directory_snapshots[
            self.second_drive_location
        ] = DirectorySnapshot(

            directory_path="D:\\",

            parent_path=None,

            enumerated_at=self.fixture.timestamp
        )

        self.arrival_resolver = GatewayArrivalResolver()

        self.overview_resolver = EnvironmentOverviewResolver()

        self.camera = Mock()

        self.camera.eye_height = 1.7

        self.camera.capture_state.side_effect = (
            self.capture_camera_state
        )

        self.camera.restore_state.side_effect = (
            self.restore_camera_state
        )

        self.camera.reposition.side_effect = (
            self.reposition_camera
        )

        self.camera.set_reset_position.side_effect = (
            self.set_camera_reset_position
        )

        self.monitor = Mock()

        self.monitor.enabled = True

        self.monitor.enable.side_effect = (
            self.enable_monitoring
        )

        self.monitor.disable.side_effect = (
            self.disable_monitoring
        )

        self.camera_state = None

        self.monitored_gateways = ()

        self.controller = EnvironmentTransitionController(

            environment_manager=self.manager,

            camera_controller=self.camera,

            crossing_monitor=self.monitor,

            arrival_resolver=self.arrival_resolver,

            overview_resolver=self.overview_resolver
        )


    def capture_camera_state(self):

        return self.camera_state


    def restore_camera_state(
        self,
        state
    ):

        self.camera_state = state


    def reposition_camera(
        self,
        position,
        orientation,
        navigation_mode
    ):

        pose = CameraPose(

            position=position,

            orientation=orientation
        )

        self.camera_state = replace(

            self.camera_state,

            pose=pose,

            navigation_mode=navigation_mode
        )


    def set_camera_reset_position(
        self,
        position,
        orientation
    ):

        reset_pose = CameraPose(

            position=position,

            orientation=orientation
        )

        self.camera_state = replace(

            self.camera_state,

            reset_pose=reset_pose
        )


    def enable_monitoring(self):

        self.monitored_gateways = (
            self.manager.get_directory_gateways()
        )

        self.monitor.enabled = True


    def disable_monitoring(self):

        self.monitored_gateways = ()

        self.monitor.enabled = False


    def load_initial_environment(
        self,
        location,
        navigation_mode=NavigationMode.FREE_FLIGHT
    ):

        environment = self.manager.load_environment(
            location
        )

        overview = self.overview_resolver.resolve(
            environment.layout
        )

        if navigation_mode == NavigationMode.GROUND_LEVEL:

            x, y, z = environment.layout.navigation_origin

            pose = CameraPose(

                position=(
                    x,
                    y,
                    z + self.camera.eye_height
                ),

                orientation=(0.0, 0.0, 0.0)
            )

        else:

            pose = overview

        self.camera_state = CameraState(

            pose=pose,

            reset_pose=overview,

            navigation_mode=navigation_mode
        )

        self.enable_monitoring()

        self.fixture.assert_stable_environment(
            environment
        )

        return environment


    def find_gateway(
        self,
        destination_location,
        gateway_type
    ):

        gateways = self.manager.get_directory_gateways()

        matches = tuple(

            gateway

            for gateway in gateways

            if (
                gateway.metadata.gateway_type == gateway_type

                and gateway.metadata.destination_location
                == destination_location
            )
        )

        self.assertEqual(

            len(matches),

            1,

            (
                f"Expected exactly one {gateway_type.value} "
                f"gateway to "
                f"{destination_location.display_name}."
            )
        )

        return matches[0]


    def create_crossing_event(
        self,
        destination_location,
        gateway_type
    ):

        gateway = self.find_gateway(

            destination_location=destination_location,

            gateway_type=gateway_type
        )

        environment = self.manager.active_environment

        placements = tuple(

            placement

            for placement in environment.layout.get_gateway_placements()

            if placement.metadata is gateway.metadata
        )

        self.assertEqual(

            len(placements),

            1
        )

        placement = placements[0]

        x, y, z = placement.position

        intersection = GatewayIntersection(

            position=(0.0, 0.0, self.camera.eye_height),

            direction=GatewayCrossingDirection.FRONT_TO_BACK,

            segment_fraction=0.5
        )

        event = GatewayCrossingEvent(

            metadata=gateway.metadata,

            intersection=intersection,

            world_position=(
                x,
                y,
                z + self.camera.eye_height
            )
        )

        return event


    def assert_position_equal(
        self,
        actual,
        expected
    ):

        self.assertEqual(

            len(actual),

            len(expected)
        )

        for actual_value, expected_value in zip(
            actual,
            expected
        ):

            self.assertAlmostEqual(

                actual_value,

                expected_value,

                places=6
            )


    def assert_reciprocal_arrival(
        self,
        result,
        expected_gateway_type
    ):

        arrival = result.arrival

        environment = self.manager.active_environment

        layout = environment.layout

        self.assertIsNotNone(
            arrival
        )

        self.assertFalse(
            arrival.is_fallback
        )

        self.assertFalse(
            result.used_fallback_arrival
        )

        self.assertTrue(
            arrival.has_reciprocal_gateway
        )

        gateway = arrival.reciprocal_gateway

        self.assertEqual(

            gateway.gateway_type,

            expected_gateway_type
        )

        self.assertEqual(

            gateway.metadata.destination_location,

            result.previous_location
        )

        self.assertTrue(

            any(

                placement is gateway

                for placement in layout.get_gateway_placements()
            )
        )

        # Verify that the reciprocal placement also has
        # a corresponding rendered gateway.

        self.assertTrue(

            any(

                rendered_gateway.metadata is gateway.metadata

                for rendered_gateway
                in environment.get_directory_gateways()
            )
        )

        x, y, z = arrival.position

        gateway_x, gateway_y, gateway_z = gateway.position

        self.assertTrue(

            layout.bounds.contains(
                x,
                y
            )
        )

        self.assertTrue(
            gateway.has_reserved_plot
        )

        self.assertTrue(

            gateway.reserved_plot.contains(
                x,
                y
            )
        )

        self.assertTrue(

            gateway.reserved_bounds.contains(
                x,
                y
            )
        )

        # Project the arrival offset onto the gateway's
        # local depth axis. An axis-aligned bounding box
        # is insufficient for rotated drive gateways.

        radians = math.radians(
            gateway.heading
        )

        forward_x = -math.sin(
            radians
        )

        forward_y = math.cos(
            radians
        )

        offset_x = x - gateway_x

        offset_y = y - gateway_y

        depth_offset = (

            offset_x * forward_x

            + offset_y * forward_y
        )

        lateral_offset = (

            offset_x * forward_y

            - offset_y * forward_x
        )

        self.assertAlmostEqual(

            lateral_offset,

            0.0,

            places=6
        )

        half_depth = (
            gateway.visual_properties.depth / 2.0
        )

        clearance = (
            abs(depth_offset) - half_depth
        )

        self.assertGreaterEqual(

            clearance + 1e-9,

            self.arrival_resolver.minimum_clearance
        )

        self.assertLessEqual(

            clearance,

            self.arrival_resolver.arrival_clearance + 1e-9
        )

        self.assertAlmostEqual(

            z,

            gateway_z + self.camera.eye_height,

            places=6
        )

        # The camera must face away from the gateway.

        heading, pitch, roll = arrival.orientation

        radians = math.radians(
            heading
        )

        facing_x = -math.sin(
            radians
        )

        facing_y = math.cos(
            radians
        )

        alignment = (

            facing_x * offset_x

            + facing_y * offset_y
        )

        self.assertGreater(

            alignment,

            0.0
        )

        self.assertAlmostEqual(

            pitch,

            0.0
        )

        self.assertAlmostEqual(

            roll,

            0.0
        )


    def assert_fallback_arrival(
        self,
        result
    ):

        arrival = result.arrival

        layout = self.manager.active_environment.layout

        self.assertIsNotNone(
            arrival
        )

        self.assertTrue(
            arrival.is_fallback
        )

        self.assertTrue(
            result.used_fallback_arrival
        )

        self.assertIsNone(
            arrival.reciprocal_gateway
        )

        x, y, z = layout.navigation_origin

        self.assert_position_equal(

            arrival.position,

            (
                x,
                y,
                z + self.camera.eye_height
            )
        )

        self.assertEqual(

            arrival.orientation,

            (0.0, 0.0, 0.0)
        )


    def assert_successful_transition(
        self,
        result,
        previous,
        destination_location,
        navigation_mode,
        monitoring_was_enabled
    ):

        environment = self.manager.active_environment

        self.assertTrue(
            result.successful
        )

        self.assertFalse(
            result.failed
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

        self.assertIsNone(
            result.error_message
        )

        self.assertEqual(

            result.recovery_errors,

            ()
        )

        self.assertEqual(

            result.previous_location,

            previous.location
        )

        self.assertEqual(

            result.destination_location,

            destination_location
        )

        self.assertEqual(

            result.active_location,

            destination_location
        )

        self.assertIsNot(

            environment,

            previous
        )

        self.fixture.assert_environment_type(

            environment,

            destination_location
        )

        self.fixture.assert_destroyed_environment(
            previous
        )

        self.fixture.assert_stable_environment(
            environment
        )

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertFalse(
            self.controller.recovery_required
        )

        self.assertEqual(

            self.camera_state.navigation_mode,

            navigation_mode
        )

        self.assert_position_equal(

            self.camera_state.pose.position,

            result.arrival.position
        )

        self.assert_position_equal(

            self.camera_state.pose.orientation,

            result.arrival.orientation
        )

        expected_overview = self.overview_resolver.resolve(
            environment.layout
        )

        self.assertEqual(

            self.camera_state.reset_pose,

            expected_overview
        )

        self.assertEqual(

            self.monitor.enabled,

            monitoring_was_enabled
        )

        if monitoring_was_enabled:

            self.assertEqual(

                self.monitored_gateways,

                environment.get_directory_gateways()
            )

        else:

            self.assertEqual(

                self.monitored_gateways,

                ()
            )


    def navigate(
        self,
        destination_location,
        gateway_type,
        expected_reciprocal_type=None
    ):

        previous = self.manager.active_environment

        navigation_mode = (
            self.camera_state.navigation_mode
        )

        monitoring_was_enabled = (
            self.monitor.enabled
        )

        event = self.create_crossing_event(

            destination_location=destination_location,

            gateway_type=gateway_type
        )

        result = self.controller.transition(
            event
        )

        self.assert_successful_transition(

            result=result,

            previous=previous,

            destination_location=destination_location,

            navigation_mode=navigation_mode,

            monitoring_was_enabled=monitoring_was_enabled
        )

        if expected_reciprocal_type is None:

            self.assert_fallback_arrival(
                result
            )

        else:

            self.assert_reciprocal_arrival(

                result=result,

                expected_gateway_type=expected_reciprocal_type
            )

        return result


    def assert_recoverable_failure(
        self,
        result,
        previous,
        previous_camera_state,
        destination_location
    ):

        self.assertFalse(
            result.successful
        )

        self.assertTrue(
            result.failed
        )

        self.assertFalse(
            result.rejected
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertFalse(
            result.destination_committed
        )

        self.assertIsNotNone(
            result.error_message
        )

        self.assertIsNone(
            result.arrival
        )

        self.assertEqual(

            result.recovery_errors,

            ()
        )

        self.assertEqual(

            result.previous_location,

            previous.location
        )

        self.assertEqual(

            result.destination_location,

            destination_location
        )

        self.assertEqual(

            result.active_location,

            previous.location
        )

        self.fixture.assert_stable_environment(
            previous
        )

        self.assertEqual(

            self.camera_state,

            previous_camera_state
        )

        self.assertTrue(
            self.monitor.enabled
        )

        self.assertEqual(

            self.monitored_gateways,

            previous.get_directory_gateways()
        )

        self.assertFalse(
            self.controller.transition_in_progress
        )

        self.assertFalse(
            self.controller.recovery_required
        )


    def test_drive_hub_to_directory(self):

        self.load_initial_environment(
            self.hub_location
        )

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE,

            expected_reciprocal_type=GatewayType.DRIVE_HUB
        )


    def test_directory_to_drive_hub(self):

        self.load_initial_environment(
            self.root_location
        )

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            expected_reciprocal_type=GatewayType.DRIVE
        )


    def test_directory_to_child_directory(self):

        self.load_initial_environment(
            self.root_location
        )

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )


    def test_directory_to_parent_directory(self):

        self.load_initial_environment(
            self.child_location
        )

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.PARENT_DIRECTORY,

            expected_reciprocal_type=GatewayType.CHILD_DIRECTORY
        )


    def test_complete_navigation_journey(self):

        self.load_initial_environment(
            self.hub_location
        )

        journey = (

            (
                self.root_location,
                GatewayType.DRIVE,
                GatewayType.DRIVE_HUB
            ),

            (
                self.child_location,
                GatewayType.CHILD_DIRECTORY,
                GatewayType.PARENT_DIRECTORY
            ),

            (
                self.root_location,
                GatewayType.PARENT_DIRECTORY,
                GatewayType.CHILD_DIRECTORY
            ),

            (
                self.hub_location,
                GatewayType.DRIVE_HUB,
                GatewayType.DRIVE
            ),

            (
                self.second_drive_location,
                GatewayType.DRIVE,
                GatewayType.DRIVE_HUB
            )
        )

        for destination, gateway_type, reciprocal_type in journey:

            with self.subTest(
                destination=destination
            ):

                self.navigate(

                    destination_location=destination,

                    gateway_type=gateway_type,

                    expected_reciprocal_type=reciprocal_type
                )

        self.assertEqual(

            self.manager.active_location,

            self.second_drive_location
        )

        self.fixture.assert_stable_environment(
            self.manager.active_environment
        )


    def test_return_from_second_drive_selects_correct_gateway(self):

        self.load_initial_environment(
            self.second_drive_location
        )

        result = self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            expected_reciprocal_type=GatewayType.DRIVE
        )

        self.assertEqual(

            result.arrival.reciprocal_gateway.metadata.destination_location,

            self.second_drive_location
        )


    def test_empty_directory_environment(self):

        self.load_initial_environment(
            self.hub_location
        )

        self.navigate(

            destination_location=self.second_drive_location,

            gateway_type=GatewayType.DRIVE,

            expected_reciprocal_type=GatewayType.DRIVE_HUB
        )

        environment = self.manager.active_environment

        self.assertTrue(
            environment.snapshot.is_empty
        )

        self.assertEqual(

            environment.renderer.file_monolith_count,

            0
        )

        self.assertEqual(

            environment.renderer.directory_gateway_count,

            1
        )


    def test_ground_navigation_preserved(self):

        self.load_initial_environment(

            location=self.hub_location,

            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE,

            expected_reciprocal_type=GatewayType.DRIVE_HUB
        )

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )

        self.assertEqual(

            self.camera_state.navigation_mode,

            NavigationMode.GROUND_LEVEL
        )


    def test_free_flight_navigation_preserved(self):

        self.load_initial_environment(

            location=self.root_location,

            navigation_mode=NavigationMode.FREE_FLIGHT
        )

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            expected_reciprocal_type=GatewayType.DRIVE
        )

        self.assertEqual(

            self.camera_state.navigation_mode,

            NavigationMode.FREE_FLIGHT
        )


    def test_disabled_monitor_preserved(self):

        self.load_initial_environment(
            self.root_location
        )

        self.disable_monitoring()

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            expected_reciprocal_type=GatewayType.DRIVE
        )

        self.assertFalse(
            self.monitor.enabled
        )

        self.monitor.enable.assert_not_called()


    def test_repeated_navigation_releases_previous_environments(self):

        self.load_initial_environment(
            self.hub_location
        )

        released_environments = []

        for index in range(3):

            with self.subTest(index=index):

                released_environments.append(
                    self.manager.active_environment
                )

                self.navigate(

                    destination_location=self.root_location,

                    gateway_type=GatewayType.DRIVE,

                    expected_reciprocal_type=GatewayType.DRIVE_HUB
                )

                released_environments.append(
                    self.manager.active_environment
                )

                self.navigate(

                    destination_location=self.hub_location,

                    gateway_type=GatewayType.DRIVE_HUB,

                    expected_reciprocal_type=GatewayType.DRIVE
                )

        for environment in released_environments:

            self.fixture.assert_destroyed_environment(
                environment
            )

        self.fixture.assert_stable_environment(
            self.manager.active_environment
        )


    def test_navigation_preserves_unrelated_scene_nodes(self):

        unrelated = self.fixture.root.attachNewNode(
            "unrelated"
        )

        self.load_initial_environment(
            self.hub_location
        )

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE,

            expected_reciprocal_type=GatewayType.DRIVE_HUB
        )

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            expected_reciprocal_type=GatewayType.DRIVE
        )

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            unrelated.getParent(),

            self.fixture.root
        )


    def test_missing_drive_uses_fallback_arrival(self):

        self.load_initial_environment(
            self.second_drive_location
        )

        # The refreshed drive inventory no longer
        # contains D:.

        self.fixture.drive_snapshot = (
            self.fixture.drive_filesystem.create_snapshot(1)
        )

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            self.manager.active_environment.layout.gateway_count,

            1
        )


    def test_empty_drive_hub_uses_fallback_arrival(self):

        self.load_initial_environment(
            self.root_location
        )

        self.fixture.drive_snapshot = (
            self.fixture.drive_filesystem.create_snapshot(0)
        )

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB
        )

        self.assertTrue(
            self.manager.active_environment.layout.is_empty
        )

        self.assertEqual(

            self.monitored_gateways,

            ()
        )


    def test_missing_child_gateway_uses_fallback_arrival(self):

        self.load_initial_environment(
            self.child_location
        )

        # The parent snapshot has changed since
        # the child environment was entered.

        snapshot = replace(

            self.fixture.root_snapshot,

            directories=()
        )

        self.fixture.directory_snapshots[
            self.root_location
        ] = snapshot

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.PARENT_DIRECTORY
        )


    def test_directory_enumeration_failure_preserves_hub(self):

        previous = self.load_initial_environment(
            self.hub_location
        )

        previous_camera_state = self.camera_state

        del self.fixture.directory_snapshots[
            self.root_location
        ]

        event = self.create_crossing_event(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.root_location
        )

        self.camera.reposition.assert_not_called()


    def test_drive_enumeration_failure_preserves_directory(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_camera_state = self.camera_state

        self.fixture.drive_enumerator.enumerate.side_effect = (

            DriveEnumerationError(

                original_exception=OSError(
                    "Drive enumeration failed."
                )
            )
        )

        event = self.create_crossing_event(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.hub_location
        )


    def assert_rendering_failure(
        self,
        source_location,
        destination_location,
        gateway_type,
        renderer_type
    ):

        previous = self.load_initial_environment(
            source_location
        )

        previous_camera_state = self.camera_state

        event = self.create_crossing_event(

            destination_location=destination_location,

            gateway_type=gateway_type
        )

        original_create = renderer_type.create

        created_renderers = []

        def fail_after_materialisation(
            renderer,
            layout
        ):

            created_renderers.append(
                renderer
            )

            original_create(
                renderer,
                layout
            )

            raise RuntimeError(
                "Rendering failed after materialisation."
            )

        with patch.object(

            renderer_type,

            "create",

            new=fail_after_materialisation
        ):

            result = self.controller.transition(
                event
            )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=destination_location
        )

        self.assertEqual(

            len(created_renderers),

            1
        )

        self.assertFalse(
            created_renderers[0].is_materialised
        )

        self.assertIsNone(
            created_renderers[0].node
        )

        self.camera.reposition.assert_not_called()


    def test_directory_rendering_failure_preserves_hub(self):

        self.assert_rendering_failure(

            source_location=self.hub_location,

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE,

            renderer_type=EnvironmentRenderer
        )


    def test_hub_rendering_failure_preserves_directory(self):

        self.assert_rendering_failure(

            source_location=self.root_location,

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            renderer_type=DriveHubRenderer
        )


    def assert_camera_failure(
        self,
        source_location,
        destination_location,
        gateway_type
    ):

        previous = self.load_initial_environment(
            source_location
        )

        previous_camera_state = self.camera_state

        event = self.create_crossing_event(

            destination_location=destination_location,

            gateway_type=gateway_type
        )

        replacements = []

        def fail_after_reposition(
            position,
            orientation,
            navigation_mode
        ):

            replacement = self.manager.active_environment

            replacements.append(
                replacement
            )

            self.assertIsNot(

                replacement,

                previous
            )

            self.assertTrue(
                replacement.is_visible
            )

            self.assertFalse(
                previous.is_visible
            )

            self.assertFalse(
                self.monitor.enabled
            )

            self.reposition_camera(

                position=position,

                orientation=orientation,

                navigation_mode=navigation_mode
            )

            raise RuntimeError(
                "Camera failed after repositioning."
            )

        self.camera.reposition.side_effect = (
            fail_after_reposition
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=destination_location
        )

        self.assertEqual(

            len(replacements),

            1
        )

        self.fixture.assert_destroyed_environment(
            replacements[0]
        )

        self.camera.restore_state.assert_called_once_with(
            previous_camera_state
        )


    def test_camera_failure_when_entering_directory(self):

        self.assert_camera_failure(

            source_location=self.hub_location,

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE
        )


    def test_camera_failure_when_returning_to_hub(self):

        self.assert_camera_failure(

            source_location=self.root_location,

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB
        )


    def test_reset_position_failure_restores_camera(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_camera_state = self.camera_state

        event = self.create_crossing_event(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB
        )

        def fail_after_reset_update(
            position,
            orientation
        ):

            self.set_camera_reset_position(

                position=position,

                orientation=orientation
            )

            raise RuntimeError(
                "Camera reset position update failed."
            )

        self.camera.set_reset_position.side_effect = (
            fail_after_reset_update
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.hub_location
        )


    def test_retry_after_directory_enumeration_failure(self):

        previous = self.load_initial_environment(
            self.hub_location
        )

        previous_camera_state = self.camera_state

        snapshot = self.fixture.directory_snapshots.pop(
            self.root_location
        )

        event = self.create_crossing_event(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.root_location
        )

        self.fixture.directory_snapshots[
            self.root_location
        ] = snapshot

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE,

            expected_reciprocal_type=GatewayType.DRIVE_HUB
        )


    def test_camera_recovery_failure_blocks_navigation(self):

        previous = self.load_initial_environment(
            self.hub_location
        )

        event = self.create_crossing_event(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE
        )

        self.camera.reposition.side_effect = RuntimeError(
            "Camera reposition failed."
        )

        self.camera.restore_state.side_effect = RuntimeError(
            "Camera restoration failed."
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.failed
        )

        self.assertTrue(
            result.recovery_failed
        )

        self.assertFalse(
            result.destination_committed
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

        self.fixture.assert_stable_environment(
            previous
        )

        self.assertTrue(

            any(

                "Restore camera state" in error

                for error in result.recovery_errors
            )
        )

        enumeration_count = (
            self.fixture.directory_enumerator.enumerate.call_count
        )

        second_result = self.controller.transition(
            event
        )

        self.assertTrue(
            second_result.rejected
        )

        self.assertEqual(

            self.fixture.directory_enumerator.enumerate.call_count,

            enumeration_count
        )

        self.fixture.assert_stable_environment(
            previous
        )


    def test_failure_after_finalisation_retains_destination(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        event = self.create_crossing_event(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB
        )

        original_finalise = self.manager.finalise_replacement

        def fail_after_finalisation():

            original_finalise()

            raise RuntimeError(
                "Failure after environment finalisation."
            )

        with patch.object(

            self.manager,

            "finalise_replacement",

            side_effect=fail_after_finalisation
        ):

            result = self.controller.transition(
                event
            )

        self.assertTrue(
            result.failed
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertTrue(
            result.recovery_failed
        )

        self.assertTrue(
            self.controller.recovery_required
        )

        self.assertFalse(
            self.monitor.enabled
        )

        self.assertEqual(

            result.active_location,

            self.hub_location
        )

        self.fixture.assert_destroyed_environment(
            previous
        )

        self.fixture.assert_stable_environment(
            self.manager.active_environment
        )

        self.assert_reciprocal_arrival(

            result=result,

            expected_gateway_type=GatewayType.DRIVE
        )

        self.assert_position_equal(

            self.camera_state.pose.position,

            result.arrival.position
        )

        self.camera.restore_state.assert_not_called()


class BatchedEnvironmentTransitionIntegrationTests(
    MixedEnvironmentTransitionIntegrationTests
):

    file_rendering_mode = FileRenderingMode.BATCHED


    def assert_batched_environment(
        self,
        environment
    ):

        renderer = environment.renderer

        if environment.location.is_drive_hub:

            self.assertIsInstance(
                renderer,
                DriveHubRenderer
            )

            return

        self.assertIsInstance(
            renderer,
            EnvironmentRenderer
        )

        self.assertEqual(
            renderer.file_rendering_mode,
            FileRenderingMode.BATCHED
        )

        self.assertTrue(
            renderer.uses_batched_file_rendering
        )

        self.assertFalse(
            renderer.include_metadata_textures
        )

        self.assertIsNotNone(
            renderer.batched_file_renderer
        )

        self.assertTrue(
            renderer.batched_file_renderer.is_materialised
        )

        self.assertEqual(
            renderer.file_monolith_count,
            environment.snapshot.file_count
        )

        self.assertEqual(
            len(renderer.file_monoliths),
            0
        )

        self.assertIsNone(
            renderer.file_monoliths_node
        )

        expected_geometry_nodes = (

            environment.layout.city.block_count

            * 2
        )

        geometry_nodes = (
            renderer.file_geometry_root.findAllMatches(
                "**/+GeomNode"
            )
        )

        self.assertEqual(

            geometry_nodes.getNumPaths(),

            expected_geometry_nodes
        )


    def load_initial_environment(
        self,
        location,
        navigation_mode=NavigationMode.FREE_FLIGHT
    ):

        environment = super().load_initial_environment(

            location=location,

            navigation_mode=navigation_mode
        )

        self.assert_batched_environment(
            environment
        )

        return environment


    def assert_successful_transition(
        self,
        result,
        previous,
        destination_location,
        navigation_mode,
        monitoring_was_enabled
    ):

        super().assert_successful_transition(

            result=result,

            previous=previous,

            destination_location=destination_location,

            navigation_mode=navigation_mode,

            monitoring_was_enabled=monitoring_was_enabled
        )

        self.assert_batched_environment(
            self.manager.active_environment
        )

        if previous.location.is_directory:

            self.assertIsNone(
                previous.renderer.batched_file_renderer
            )

            self.assertIsNone(
                previous.renderer.file_geometry_root
            )


    def assert_recoverable_failure(
        self,
        result,
        previous,
        previous_camera_state,
        destination_location
    ):

        super().assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=destination_location
        )

        self.assert_batched_environment(
            previous
        )


    def test_previous_batch_released_after_transition(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_renderer = previous.renderer

        previous_batch = (
            previous_renderer.batched_file_renderer
        )

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )

        current = self.manager.active_environment

        current_batch = (
            current.renderer.batched_file_renderer
        )

        self.assertTrue(
            previous.destroyed
        )

        self.assertFalse(
            previous_batch.is_materialised
        )

        self.assertIsNone(
            previous_batch.node
        )

        self.assertEqual(
            previous_batch.block_renderer_count,
            0
        )

        self.assertIsNone(
            previous_renderer.batched_file_renderer
        )

        self.assertIsNot(
            current_batch,
            previous_batch
        )

        self.assertTrue(
            current_batch.is_materialised
        )


    def test_batched_environment_preserved_after_rollback(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_renderer = previous.renderer

        previous_batch = (
            previous_renderer.batched_file_renderer
        )

        previous_camera_state = self.camera_state

        event = self.create_crossing_event(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        original_create = EnvironmentRenderer.create

        created_batches = []

        def fail_after_materialisation(
            renderer,
            layout
        ):

            original_create(
                renderer,
                layout
            )

            created_batches.append(
                renderer.batched_file_renderer
            )

            raise RuntimeError(
                "Batched environment materialisation failed."
            )

        with patch.object(

            EnvironmentRenderer,

            "create",

            new=fail_after_materialisation
        ):

            result = self.controller.transition(
                event
            )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.child_location
        )

        self.assertIs(
            self.manager.active_environment,
            previous
        )

        self.assertIs(
            previous_renderer.batched_file_renderer,
            previous_batch
        )

        self.assertTrue(
            previous_batch.is_materialised
        )

        self.assertEqual(
            len(created_batches),
            1
        )

        failed_batch = created_batches[0]

        self.assertIsNot(
            failed_batch,
            previous_batch
        )

        self.assertFalse(
            failed_batch.is_materialised
        )

        self.assertIsNone(
            failed_batch.node
        )

        self.assertEqual(
            failed_batch.block_renderer_count,
            0
        )


    def test_repeated_batched_navigation_releases_batches(self):

        self.load_initial_environment(
            self.hub_location
        )

        released_batches = []

        for index in range(3):

            with self.subTest(index=index):

                self.navigate(

                    destination_location=self.root_location,

                    gateway_type=GatewayType.DRIVE,

                    expected_reciprocal_type=GatewayType.DRIVE_HUB
                )

                root_environment = (
                    self.manager.active_environment
                )

                released_batches.append(
                    root_environment.renderer.batched_file_renderer
                )

                self.navigate(

                    destination_location=self.child_location,

                    gateway_type=GatewayType.CHILD_DIRECTORY,

                    expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
                )

                child_environment = (
                    self.manager.active_environment
                )

                released_batches.append(
                    child_environment.renderer.batched_file_renderer
                )

                self.navigate(

                    destination_location=self.root_location,

                    gateway_type=GatewayType.PARENT_DIRECTORY,

                    expected_reciprocal_type=GatewayType.CHILD_DIRECTORY
                )

                root_environment = (
                    self.manager.active_environment
                )

                released_batches.append(
                    root_environment.renderer.batched_file_renderer
                )

                self.navigate(

                    destination_location=self.hub_location,

                    gateway_type=GatewayType.DRIVE_HUB,

                    expected_reciprocal_type=GatewayType.DRIVE
                )

        self.assertEqual(
            len(released_batches),
            9
        )

        for batch in released_batches:

            self.assertFalse(
                batch.is_materialised
            )

            self.assertIsNone(
                batch.node
            )

            self.assertEqual(
                batch.block_renderer_count,
                0
            )

            self.assertEqual(
                batch.materialised_file_count,
                0
            )

        self.assertEqual(

            self.manager.active_location,

            self.hub_location
        )

        self.fixture.assert_stable_environment(
            self.manager.active_environment
        )



class BatchedGatewayTransitionTestsMixin:

    def assert_released_gateway_structure_renderer(
        self,
        structure_renderer
    ):

        self.assertFalse(
            structure_renderer.is_materialised
        )

        self.assertIsNone(
            structure_renderer.node
        )

        self.assertEqual(

            structure_renderer.batch_renderer_count,

            0
        )

        self.assertEqual(

            structure_renderer.materialised_gateway_count,

            0
        )

        self.assertEqual(

            structure_renderer.visible_gateway_count,

            0
        )

        self.assertEqual(

            structure_renderer.geometry_node_count,

            0
        )

        self.assertEqual(

            structure_renderer.surface_vertex_count,

            0
        )

        self.assertEqual(

            structure_renderer.edge_vertex_count,

            0
        )

        self.assertEqual(

            structure_renderer.get_batches(),

            ()
        )


    def test_previous_gateway_structures_released_after_transition(
        self
    ):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_structure_renderer = (
            previous.renderer.gateway_structure_renderer
        )

        previous_batches = (
            previous_structure_renderer.get_batches()
        )

        self.assertGreater(

            len(previous_batches),

            0
        )

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )

        current = self.manager.active_environment

        current_structure_renderer = (
            current.renderer.gateway_structure_renderer
        )

        self.assert_released_gateway_structure_renderer(
            previous_structure_renderer
        )

        self.assertIsNone(
            previous.renderer.gateway_structure_renderer
        )

        self.assertIsNot(

            current_structure_renderer,

            previous_structure_renderer
        )

        self.assertTrue(
            current_structure_renderer.is_materialised
        )

        for batch in previous_batches:

            self.assertFalse(
                batch.is_materialised
            )

            self.assertIsNone(
                batch.node
            )

            self.assertEqual(

                batch.geometry_node_count,

                0
            )


    def test_gateway_structures_preserved_after_materialisation_failure(
        self
    ):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_structure_renderer = (
            previous.renderer.gateway_structure_renderer
        )

        previous_batches = (
            previous_structure_renderer.get_batches()
        )

        previous_camera_state = self.camera_state

        event = self.create_crossing_event(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        original_create = EnvironmentRenderer.create

        created_structure_renderers = []

        def fail_after_materialisation(
            renderer,
            layout
        ):

            original_create(
                renderer,
                layout
            )

            structure_renderer = (
                renderer.gateway_structure_renderer
            )

            created_structure_renderers.append(
                structure_renderer
            )

            self.assertTrue(
                structure_renderer.is_materialised
            )

            self.assertFalse(
                structure_renderer.is_visible
            )

            raise RuntimeError(
                "Gateway structure materialisation failed."
            )

        with patch.object(

            EnvironmentRenderer,

            "create",

            new=fail_after_materialisation
        ):

            result = self.controller.transition(
                event
            )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.child_location
        )

        self.assertEqual(

            len(created_structure_renderers),

            1
        )

        failed_structure_renderer = (
            created_structure_renderers[0]
        )

        self.assertIsNot(

            failed_structure_renderer,

            previous_structure_renderer
        )

        self.assert_released_gateway_structure_renderer(
            failed_structure_renderer
        )

        self.assertIs(

            previous.renderer.gateway_structure_renderer,

            previous_structure_renderer
        )

        self.assertEqual(

            previous_structure_renderer.get_batches(),

            previous_batches
        )

        self.assertTrue(
            previous_structure_renderer.is_visible
        )

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )


    def test_gateway_structures_preserved_after_committed_rollback(
        self
    ):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_structure_renderer = (
            previous.renderer.gateway_structure_renderer
        )

        previous_camera_state = self.camera_state

        event = self.create_crossing_event(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        replacement_structure_renderers = []

        def fail_after_reposition(
            position,
            orientation,
            navigation_mode
        ):

            replacement = self.manager.active_environment

            structure_renderer = (
                replacement.renderer.gateway_structure_renderer
            )

            replacement_structure_renderers.append(
                structure_renderer
            )

            self.assertTrue(
                structure_renderer.is_materialised
            )

            self.assertTrue(
                structure_renderer.is_visible
            )

            self.assertTrue(
                previous_structure_renderer.is_materialised
            )

            self.assertFalse(
                previous_structure_renderer.is_visible
            )

            self.reposition_camera(

                position=position,

                orientation=orientation,

                navigation_mode=navigation_mode
            )

            raise RuntimeError(
                "Camera failed after gateway transition."
            )

        with patch.object(

            self.camera,

            "reposition",

            side_effect=fail_after_reposition
        ):

            result = self.controller.transition(
                event
            )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.child_location
        )

        self.assertEqual(

            len(replacement_structure_renderers),

            1
        )

        self.assert_released_gateway_structure_renderer(
            replacement_structure_renderers[0]
        )

        self.assertIs(

            previous.renderer.gateway_structure_renderer,

            previous_structure_renderer
        )

        self.assertTrue(
            previous_structure_renderer.is_materialised
        )

        self.assertTrue(
            previous_structure_renderer.is_visible
        )

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )


    def test_repeated_navigation_releases_gateway_structures(
        self
    ):

        self.load_initial_environment(
            self.hub_location
        )

        released_structure_renderers = []

        journey = (

            (
                self.root_location,
                GatewayType.DRIVE,
                GatewayType.DRIVE_HUB
            ),

            (
                self.child_location,
                GatewayType.CHILD_DIRECTORY,
                GatewayType.PARENT_DIRECTORY
            ),

            (
                self.root_location,
                GatewayType.PARENT_DIRECTORY,
                GatewayType.CHILD_DIRECTORY
            ),

            (
                self.hub_location,
                GatewayType.DRIVE_HUB,
                GatewayType.DRIVE
            )
        )

        for index in range(3):

            for destination, gateway_type, reciprocal_type in journey:

                with self.subTest(

                    index=index,

                    destination=destination
                ):

                    previous = self.manager.active_environment

                    if previous.location.is_directory:

                        released_structure_renderers.append(
                            previous.renderer.gateway_structure_renderer
                        )

                    self.navigate(

                        destination_location=destination,

                        gateway_type=gateway_type,

                        expected_reciprocal_type=reciprocal_type
                    )

                    for structure_renderer in released_structure_renderers:

                        self.assert_released_gateway_structure_renderer(
                            structure_renderer
                        )

        self.assertEqual(

            len(released_structure_renderers),

            9
        )

        self.assertEqual(

            self.manager.active_location,

            self.hub_location
        )

        orphaned_nodes = (
            self.fixture.root.findAllMatches(
                "**/gateway_structure_renderer"
            )
        )

        self.assertEqual(

            orphaned_nodes.getNumPaths(),

            0
        )


    def test_gateway_structures_released_on_manager_destruction(
        self
    ):

        environment = self.load_initial_environment(
            self.root_location
        )

        structure_renderer = (
            environment.renderer.gateway_structure_renderer
        )

        batches = structure_renderer.get_batches()

        self.assertGreater(

            len(batches),

            0
        )

        self.manager.destroy()

        self.fixture.assert_destroyed_environment(
            environment
        )

        self.assert_released_gateway_structure_renderer(
            structure_renderer
        )

        for batch in batches:

            self.assertFalse(
                batch.is_materialised
            )

            self.assertIsNone(
                batch.node
            )

        self.assertEqual(

            self.fixture.root.getNumChildren(),

            0
        )


class DynamicGatewaySignageTransitionTestsMixin:

    def materialise_gateway_signage(
        self,
        environment
    ):

        return (
            integration.DynamicGatewaySignageTestsMixin
            .materialise_gateway_signage(
                self,
                environment
            )
        )


    def assert_released_signage_manager(
        self,
        manager
    ):

        integration.DynamicGatewaySignageTestsMixin.assert_released_signage_manager(

            self,

            manager
        )


    def test_resident_signage_released_after_transition(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        gateway = self.materialise_gateway_signage(
            previous
        )

        signage = gateway.signage

        manager = previous.renderer.gateway_signage_manager

        self.navigate(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY,

            expected_reciprocal_type=GatewayType.PARENT_DIRECTORY
        )

        replacement = self.manager.active_environment

        self.assert_released_signage_manager(
            manager
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertFalse(
            signage.is_materialised
        )

        self.assertIsNot(

            replacement.renderer.gateway_signage_manager,

            manager
        )

        self.assertEqual(

            replacement.renderer.materialised_gateway_signage_count,

            0
        )

        replacement_gateway = self.materialise_gateway_signage(
            replacement
        )

        self.assertTrue(
            replacement_gateway.is_signage_visible
        )


    def test_signage_preserved_after_materialisation_failure(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_camera_state = self.camera_state

        gateway = self.materialise_gateway_signage(
            previous
        )

        signage = gateway.signage

        manager = previous.renderer.gateway_signage_manager

        event = self.create_crossing_event(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        original_create = EnvironmentRenderer.create

        failed_managers = []

        def fail_after_materialisation(
            renderer,
            layout
        ):

            original_create(

                renderer,

                layout
            )

            failed_managers.append(
                renderer.gateway_signage_manager
            )

            raise RuntimeError(
                "Rendering failed after materialisation."
            )

        with patch.object(

            EnvironmentRenderer,

            "create",

            new=fail_after_materialisation
        ):

            result = self.controller.transition(
                event
            )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.child_location
        )

        self.assertEqual(

            len(failed_managers),

            1
        )

        self.assert_released_signage_manager(
            failed_managers[0]
        )

        self.assertIs(

            previous.renderer.gateway_signage_manager,

            manager
        )

        self.assertFalse(
            manager.is_destroyed
        )

        self.assertIs(

            gateway.signage,

            signage
        )

        self.assertTrue(
            gateway.is_signage_visible
        )


    def test_signage_preserved_after_committed_rollback(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        previous_camera_state = self.camera_state

        gateway = self.materialise_gateway_signage(
            previous
        )

        signage = gateway.signage

        manager = previous.renderer.gateway_signage_manager

        event = self.create_crossing_event(

            destination_location=self.child_location,

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        replacement_resources = []

        def fail_after_reposition(
            position,
            orientation,
            navigation_mode
        ):

            replacement = self.manager.active_environment

            self.assertFalse(
                previous.is_visible
            )

            self.assertTrue(
                gateway.is_signage_materialised
            )

            self.assertFalse(
                gateway.is_signage_visible
            )

            replacement_gateway = self.materialise_gateway_signage(
                replacement
            )

            replacement_resources.append(

                (
                    replacement,

                    replacement.renderer.gateway_signage_manager,

                    replacement_gateway,

                    replacement_gateway.signage
                )
            )

            self.reposition_camera(

                position=position,

                orientation=orientation,

                navigation_mode=navigation_mode
            )

            raise RuntimeError(
                "Camera failed after repositioning."
            )

        self.camera.reposition.side_effect = (
            fail_after_reposition
        )

        result = self.controller.transition(
            event
        )

        self.assert_recoverable_failure(

            result=result,

            previous=previous,

            previous_camera_state=previous_camera_state,

            destination_location=self.child_location
        )

        self.assertEqual(

            len(replacement_resources),

            1
        )

        (
            replacement,

            replacement_manager,

            replacement_gateway,

            replacement_signage

        ) = replacement_resources[0]

        self.assert_released_signage_manager(
            replacement_manager
        )

        self.assert_destroyed_replacement_signage(

            replacement,

            replacement_gateway,

            replacement_signage
        )

        self.assertIs(

            previous.renderer.gateway_signage_manager,

            manager
        )

        self.assertFalse(
            manager.is_destroyed
        )

        self.assertIs(

            gateway.signage,

            signage
        )

        self.assertTrue(
            gateway.is_signage_visible
        )


    def assert_destroyed_replacement_signage(
        self,
        replacement,
        gateway,
        signage
    ):

        self.fixture.assert_destroyed_environment(
            replacement
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertFalse(
            signage.is_materialised
        )


    def test_repeated_navigation_releases_resident_signage(self):

        self.load_initial_environment(
            self.root_location
        )

        released_resources = []

        journey = (

            (
                self.child_location,

                GatewayType.CHILD_DIRECTORY,

                GatewayType.PARENT_DIRECTORY
            ),

            (
                self.root_location,

                GatewayType.PARENT_DIRECTORY,

                GatewayType.CHILD_DIRECTORY
            ),

            (
                self.hub_location,

                GatewayType.DRIVE_HUB,

                GatewayType.DRIVE
            ),

            (
                self.root_location,

                GatewayType.DRIVE,

                GatewayType.DRIVE_HUB
            )
        )

        for index in range(3):

            for destination, gateway_type, reciprocal_type in journey:

                with self.subTest(

                    index=index,

                    destination=destination
                ):

                    environment = self.manager.active_environment

                    if environment.location.is_directory:

                        gateway = self.materialise_gateway_signage(
                            environment
                        )

                        released_resources.append(

                            (
                                environment.renderer.gateway_signage_manager,

                                gateway,

                                gateway.signage
                            )
                        )

                    self.navigate(

                        destination_location=destination,

                        gateway_type=gateway_type,

                        expected_reciprocal_type=reciprocal_type
                    )

        for manager, gateway, signage in released_resources:

            self.assert_released_signage_manager(
                manager
            )

            self.assertIsNone(
                gateway.signage
            )

            self.assertFalse(
                signage.is_materialised
            )

        self.fixture.assert_stable_environment(
            self.manager.active_environment
        )


    def test_drive_hub_retains_eager_signage(self):

        previous = self.load_initial_environment(
            self.root_location
        )

        self.materialise_gateway_signage(
            previous
        )

        manager = previous.renderer.gateway_signage_manager

        self.navigate(

            destination_location=self.hub_location,

            gateway_type=GatewayType.DRIVE_HUB,

            expected_reciprocal_type=GatewayType.DRIVE
        )

        self.assert_released_signage_manager(
            manager
        )

        hub = self.manager.active_environment

        for gateway in hub.get_directory_gateways():

            self.assertTrue(
                gateway.is_signage_materialised
            )

            self.assertTrue(
                gateway.is_signage_visible
            )

        self.navigate(

            destination_location=self.root_location,

            gateway_type=GatewayType.DRIVE,

            expected_reciprocal_type=GatewayType.DRIVE_HUB
        )

        environment = self.manager.active_environment

        replacement_manager = (
            environment.renderer.gateway_signage_manager
        )

        self.assertIsNot(

            replacement_manager,

            manager
        )

        self.assertFalse(
            replacement_manager.is_destroyed
        )

        self.assertEqual(

            replacement_manager.materialised_signage_count,

            0
        )

        gateway = self.materialise_gateway_signage(
            environment
        )

        self.assertTrue(
            gateway.is_signage_visible
        )


class BatchedGatewayEnvironmentTransitionIntegrationTests(
    BatchedGatewayTransitionTestsMixin,
    MixedEnvironmentTransitionIntegrationTests
):

    gateway_structure_rendering_mode = (
        GatewayStructureRenderingMode.BATCHED
    )


class CombinedBatchedEnvironmentTransitionIntegrationTests(
    BatchedGatewayTransitionTestsMixin,
    BatchedEnvironmentTransitionIntegrationTests
):

    gateway_structure_rendering_mode = (
        GatewayStructureRenderingMode.BATCHED
    )


class DynamicSignageEnvironmentTransitionIntegrationTests(
    DynamicGatewaySignageTransitionTestsMixin,
    MixedEnvironmentTransitionIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


class BatchedFileDynamicSignageEnvironmentTransitionIntegrationTests(
    DynamicGatewaySignageTransitionTestsMixin,
    BatchedEnvironmentTransitionIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


class BatchedGatewayDynamicSignageEnvironmentTransitionIntegrationTests(
    DynamicGatewaySignageTransitionTestsMixin,
    BatchedGatewayEnvironmentTransitionIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


class CombinedDynamicSignageEnvironmentTransitionIntegrationTests(
    DynamicGatewaySignageTransitionTestsMixin,
    CombinedBatchedEnvironmentTransitionIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )