import unittest

from pathlib import Path

from tempfile import TemporaryDirectory

from types import SimpleNamespace

from unittest.mock import Mock

from unittest.mock import patch

from panda3d.core import NodePath

from base_explorer_app import BaseExplorerApp

from environment.directory_environment_manager import (
    DirectoryEnvironmentManager
)

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from inspect_environment_replacement import InspectionTimings

from inspect_gateway_navigation import (
    GatewayNavigationInspectionApp
)

from models.camera_pose import CameraPose

from models.camera_state import CameraState

from models.gateway_type import GatewayType

from models.gateway_metadata import GatewayMetadata

from models.gateway_intersection import GatewayIntersection

from models.gateway_crossing_event import GatewayCrossingEvent

from models.gateway_crossing_direction import (
    GatewayCrossingDirection
)

from models.directory_transition_result import (
    DirectoryTransitionResult
)

from navigation.navigation_mode import NavigationMode

from navigation.directory_transition_controller import (
    DirectoryTransitionController
)


class GatewayNavigationInspectionTests(unittest.TestCase):

    def setUp(self):

        self.previous_path = (
            r"C:\Projects"
        )

        self.destination_path = (
            r"C:\Projects\Example"
        )

        self.previous_environment = SimpleNamespace(
            directory_path=self.previous_path,
            layout=object(),
            renderer=Mock(),
            snapshot=Mock()
        )

        self.destination_environment = SimpleNamespace(
            directory_path=self.destination_path,
            layout=object(),
            renderer=Mock(),
            snapshot=Mock()
        )

        self.manager = Mock()

        self.manager.active_environment = (
            self.previous_environment
        )

        self.manager.active_directory_path = (
            self.previous_path
        )

        self.controller = Mock()

        self.controller.transition_in_progress = False

        self.controller.recovery_required = False

        self.successful_result = DirectoryTransitionResult(
            successful=True,
            previous_directory_path=self.previous_path,
            destination_directory_path=self.destination_path,
            active_directory_path=self.destination_path,
            destination_committed=True
        )

        self.controller.transition.side_effect = (
            self.perform_transition
        )

        self.app = SimpleNamespace(
            environment_manager=self.manager,
            transition_controller=self.controller,
            navigation_controller=Mock(),
            gateway_crossing_monitor=Mock(),
            timings=InspectionTimings(),
            successful_transitions=0,
            failed_transitions=0,
            rejected_transitions=0,
            recovery_failures=0,
            layout=self.previous_environment.layout,
            environment_renderer=self.previous_environment.renderer,
            synchronise_environment=Mock(),
            update_window_title=Mock(),
            print_transition_information=Mock(),
            print_scene_information=Mock(),
            print_performance_information=Mock(),
            print_filesystem_warnings=Mock()
        )

        self.app.record_transition_result = (
            lambda result:
                GatewayNavigationInspectionApp.record_transition_result(
                    self.app,
                    result
                )
        )

        self.event = GatewayCrossingEvent(
            metadata=GatewayMetadata(
                name="Example",
                destination_path=self.destination_path,
                gateway_type=GatewayType.CHILD_DIRECTORY
            ),
            intersection=GatewayIntersection(
                position=(0.0, 0.0, 1.7),
                direction=GatewayCrossingDirection.FRONT_TO_BACK,
                segment_fraction=0.5
            ),
            world_position=(0.0, -50.0, 1.7)
        )


    def perform_transition(
        self,
        event
    ):

        self.manager.active_environment = (
            self.destination_environment
        )

        self.manager.active_directory_path = (
            self.destination_path
        )

        return self.successful_result


    def handle_crossing(self):

        result = (
            GatewayNavigationInspectionApp.handle_gateway_crossing(
                self.app,
                self.event
            )
        )

        return result


    def configure_failed_transition(
        self,
        recovery_failed=False,
        destination_committed=False
    ):

        active_path = self.previous_path

        if destination_committed:

            active_path = self.destination_path

        result = DirectoryTransitionResult(
            successful=False,
            previous_directory_path=self.previous_path,
            destination_directory_path=self.destination_path,
            active_directory_path=active_path,
            recovery_failed=recovery_failed,
            destination_committed=destination_committed,
            error_message="Transition failed."
        )

        def perform_failed_transition(event):

            # Simulate commitment during the transition,
            # rather than during test configuration.

            if destination_committed:

                self.manager.active_environment = (
                    self.destination_environment
                )

                self.manager.active_directory_path = (
                    self.destination_path
                )

            return result

        self.controller.transition.side_effect = (
            perform_failed_transition
        )

        return result


    def configure_rejected_transition(self):

        result = DirectoryTransitionResult(
            successful=False,
            rejected=True,
            previous_directory_path=self.previous_path,
            destination_directory_path=self.destination_path,
            active_directory_path=self.previous_path,
            error_message="Transition rejected."
        )

        self.controller.transition.side_effect = None

        self.controller.transition.return_value = result

        return result


    def test_crossing_delegated_to_controller(self):

        self.handle_crossing()

        self.controller.transition.assert_called_once_with(
            self.event
        )


    def test_crossing_returns_transition_result(self):

        result = self.handle_crossing()

        self.assertIs(
            result,
            self.successful_result
        )


    def test_successful_transition_count(self):

        self.handle_crossing()

        self.assertEqual(
            self.app.successful_transitions,
            1
        )

        self.assertEqual(
            self.app.failed_transitions,
            0
        )

        self.assertEqual(
            self.app.rejected_transitions,
            0
        )


    def test_successful_transition_synchronises_environment(self):

        self.handle_crossing()

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )


    def test_successful_transition_updates_title(self):

        self.handle_crossing()

        self.app.update_window_title.assert_called_once()


    def test_successful_transition_prints_warnings(self):

        self.handle_crossing()

        self.app.print_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )


    def test_transition_diagnostics(self):

        self.handle_crossing()

        self.app.print_transition_information.assert_called_once_with(
            event=self.event,
            result=self.successful_result,
            previous_environment=self.previous_environment
        )

        self.app.print_scene_information.assert_called_once()

        self.app.print_performance_information.assert_called_once()


    def test_transition_does_not_reposition_camera(self):

        self.handle_crossing()

        self.app.navigation_controller.reposition.assert_not_called()

        self.app.navigation_controller.reset_camera.assert_not_called()

        self.app.navigation_controller.set_reset_position.assert_not_called()


    def test_transition_does_not_control_monitor(self):

        self.handle_crossing()

        self.app.gateway_crossing_monitor.disable.assert_not_called()

        self.app.gateway_crossing_monitor.enable.assert_not_called()

        self.app.gateway_crossing_monitor.reset.assert_not_called()


    def test_failed_transition_count(self):

        self.configure_failed_transition()

        self.handle_crossing()

        self.assertEqual(
            self.app.failed_transitions,
            1
        )

        self.assertEqual(
            self.app.successful_transitions,
            0
        )


    def test_failed_transition_synchronises_previous_environment(self):

        self.configure_failed_transition()

        self.handle_crossing()

        self.app.synchronise_environment.assert_called_once_with(
            self.previous_environment
        )


    def test_failed_transition_preserves_title(self):

        self.configure_failed_transition()

        self.handle_crossing()

        self.app.update_window_title.assert_not_called()


    def test_failed_transition_does_not_print_destination_warnings(self):

        self.configure_failed_transition()

        self.handle_crossing()

        self.app.print_filesystem_warnings.assert_not_called()


    def test_rejected_transition_count(self):

        self.configure_rejected_transition()

        self.handle_crossing()

        self.assertEqual(
            self.app.rejected_transitions,
            1
        )

        self.assertEqual(
            self.app.failed_transitions,
            0
        )


    def test_recovery_failure_count(self):

        self.configure_failed_transition(
            recovery_failed=True
        )

        self.handle_crossing()

        self.assertEqual(
            self.app.failed_transitions,
            1
        )

        self.assertEqual(
            self.app.recovery_failures,
            1
        )


    def test_recovery_failure_does_not_enable_monitor(self):

        self.configure_failed_transition(
            recovery_failed=True
        )

        self.handle_crossing()

        self.app.gateway_crossing_monitor.enable.assert_not_called()


    def test_committed_failure_synchronises_destination(self):

        self.configure_failed_transition(
            recovery_failed=True,
            destination_committed=True
        )

        self.handle_crossing()

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )

        self.app.update_window_title.assert_called_once()


    def test_crossing_without_controller(self):

        self.app.transition_controller = None

        result = self.handle_crossing()

        self.assertIsNone(
            result
        )

        self.controller.transition.assert_not_called()


    def test_nested_crossing_preserves_timings(self):

        self.controller.transition_in_progress = True

        rejected_result = (
            self.configure_rejected_transition()
        )

        self.app.timings.enumeration_duration = 10.0

        self.app.timings.total_duration = 20.0

        result = self.handle_crossing()

        self.assertIs(
            result,
            rejected_result
        )

        self.assertEqual(
            self.app.timings.enumeration_duration,
            10.0
        )

        self.assertEqual(
            self.app.timings.total_duration,
            20.0
        )

        self.assertEqual(
            self.app.rejected_transitions,
            1
        )

        self.app.synchronise_environment.assert_not_called()


    def test_timings_reset_before_transition(self):

        self.app.timings.enumeration_duration = 10.0

        self.app.timings.layout_duration = 20.0

        self.app.timings.materialisation_duration = 30.0

        def transition(event):

            self.assertEqual(
                self.app.timings.construction_duration,
                0.0
            )

            return self.perform_transition(
                event
            )

        self.controller.transition.side_effect = (
            transition
        )

        self.handle_crossing()


    def test_total_transition_timing(self):

        with patch(
            "inspect_gateway_navigation.perf_counter",
            side_effect=[100.0, 105.0]
        ):

            self.handle_crossing()

        self.assertEqual(
            self.app.timings.total_duration,
            5.0
        )


    def test_failed_transition_timing(self):

        self.configure_failed_transition()

        with patch(
            "inspect_gateway_navigation.perf_counter",
            side_effect=[100.0, 102.0]
        ):

            self.handle_crossing()

        self.assertEqual(
            self.app.timings.total_duration,
            2.0
        )


    def test_unexpected_exception_records_timing(self):

        self.controller.transition.side_effect = (
            RuntimeError("Unexpected failure.")
        )

        with patch(
            "inspect_gateway_navigation.perf_counter",
            side_effect=[100.0, 103.0]
        ):

            with self.assertRaises(RuntimeError):

                self.handle_crossing()

        self.assertEqual(
            self.app.timings.total_duration,
            3.0
        )


    def test_gateway_provider_uses_manager(self):

        gateways = (
            object(),
            object()
        )

        self.manager.get_directory_gateways.return_value = (
            gateways
        )

        result = (
            GatewayNavigationInspectionApp.get_directory_gateways(
                self.app
            )
        )

        self.assertEqual(
            result,
            gateways
        )

        self.manager.get_directory_gateways.assert_called_once()


    def test_gateway_provider_without_manager(self):

        self.app.environment_manager = None

        result = (
            GatewayNavigationInspectionApp.get_directory_gateways(
                self.app
            )
        )

        self.assertEqual(
            result,
            ()
        )


    def test_synchronise_environment(self):

        GatewayNavigationInspectionApp.synchronise_environment(
            self.app,
            self.destination_environment
        )

        self.assertIs(
            self.app.layout,
            self.destination_environment.layout
        )

        self.assertIs(
            self.app.environment_renderer,
            self.destination_environment.renderer
        )


    def test_synchronise_without_environment(self):

        GatewayNavigationInspectionApp.synchronise_environment(
            self.app,
            None
        )

        self.assertIsNone(
            self.app.layout
        )

        self.assertIsNone(
            self.app.environment_renderer
        )


    def test_missing_directory_uses_transition_handler(self):

        self.app.camera = Mock()

        self.app.camera.getPos.return_value = (
            (10.0, 20.0, 30.0)
        )

        self.app.render = object()

        self.app.handle_gateway_crossing = Mock()

        with patch("builtins.print"):

            GatewayNavigationInspectionApp.attempt_missing_directory(
                self.app
            )

        self.app.handle_gateway_crossing.assert_called_once()

        event = (
            self.app.handle_gateway_crossing.call_args.args[0]
        )

        self.assertIsInstance(
            event,
            GatewayCrossingEvent
        )

        self.assertEqual(
            event.metadata.gateway_type,
            GatewayType.CHILD_DIRECTORY
        )

        destination = Path(
            event.metadata.destination_path
        )

        self.assertEqual(
            destination.parent,
            Path(self.previous_path)
        )

        self.assertTrue(
            destination.name.startswith(
                "__missing_directory_"
            )
        )

        self.assertEqual(
            event.world_position,
            (10.0, 20.0, 30.0)
        )


    def test_missing_directory_without_manager(self):

        self.app.environment_manager = None

        result = (
            GatewayNavigationInspectionApp.attempt_missing_directory(
                self.app
            )
        )

        self.assertIsNone(
            result
        )


    def test_missing_directory_without_active_path(self):

        self.manager.active_directory_path = None

        result = (
            GatewayNavigationInspectionApp.attempt_missing_directory(
                self.app
            )
        )

        self.assertIsNone(
            result
        )


class GatewayNavigationLifecycleTests(unittest.TestCase):

    def create_application(self):

        # Allocate the application without starting ShowBase.

        app = GatewayNavigationInspectionApp.__new__(
            GatewayNavigationInspectionApp
        )

        app.environment_manager = Mock()

        app.transition_controller = Mock()

        app.navigation_controller = Mock()

        app.gateway_crossing_monitor = Mock()

        app.rendering_effects = Mock()

        app.environment_renderer = Mock()

        app.layout = object()

        app.layout_engine = object()

        app.ignore = Mock()

        return app


    def test_transition_controller_created_after_monitor(self):

        app = self.create_application()

        monitor = Mock()

        def create_monitor():

            app.gateway_crossing_monitor = monitor

        with patch.object(
            BaseExplorerApp,
            "create_gateway_crossing_monitor",
            side_effect=create_monitor
        ):

            with patch(
                "inspect_gateway_navigation.DirectoryTransitionController"
            ) as factory:

                app.create_gateway_crossing_monitor()

        factory.assert_called_once_with(
            environment_manager=app.environment_manager,
            camera_controller=app.navigation_controller,
            crossing_monitor=monitor
        )

        self.assertIs(
            app.transition_controller,
            factory.return_value
        )


    def test_manager_owns_renderer_destruction(self):

        app = self.create_application()

        renderer = app.environment_renderer

        manager = app.environment_manager

        app.destroy_application_resources()

        renderer.destroy.assert_not_called()

        manager.destroy.assert_called_once()

        self.assertIsNone(
            app.environment_manager
        )

        self.assertIsNone(
            app.transition_controller
        )


    def test_monitor_destroyed_before_manager(self):

        app = self.create_application()

        monitor = app.gateway_crossing_monitor

        manager = app.environment_manager

        def destroy_manager():

            monitor.destroy.assert_called_once()

        manager.destroy.side_effect = (
            destroy_manager
        )

        app.destroy_application_resources()


    def test_partial_initialisation_cleanup(self):

        app = self.create_application()

        app.transition_controller = None

        app.gateway_crossing_monitor = None

        app.navigation_controller = None

        app.rendering_effects = None

        manager = app.environment_manager

        app.destroy_application_resources()

        manager.destroy.assert_called_once()

        self.assertIsNone(
            app.environment_manager
        )


    def test_repeated_cleanup(self):

        app = self.create_application()

        manager = app.environment_manager

        app.destroy_application_resources()

        app.destroy_application_resources()

        manager.destroy.assert_called_once()


    def test_manager_cleanup_after_inherited_failure(self):

        app = self.create_application()

        manager = app.environment_manager

        with patch.object(
            BaseExplorerApp,
            "destroy_application_resources",
            side_effect=RuntimeError(
                "Inherited cleanup failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                app.destroy_application_resources()

        manager.destroy.assert_called_once()

        self.assertIsNone(
            app.environment_manager
        )


class HeadlessEnvironmentRenderer:

    def __init__(
        self,
        parent
    ):

        self.parent = parent

        self.node = None

        self.layout = None


    @property
    def is_materialised(self):

        return (
            self.node is not None
            and not self.node.isEmpty()
        )


    def create(
        self,
        layout
    ):

        self.layout = layout

        self.node = self.parent.attachNewNode(
            "headless_environment"
        )


    def get_directory_gateways(self):

        return ()


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

            self.node = None

        self.layout = None


class GatewayNavigationIntegrationTests(unittest.TestCase):

    def setUp(self):

        self.temporary_directory = TemporaryDirectory()

        self.addCleanup(
            self.temporary_directory.cleanup
        )

        self.root = Path(
            self.temporary_directory.name
        ) / "NavigationTest"

        self.documents = (
            self.root / "Documents"
        )

        self.reports = (
            self.documents / "Reports"
        )

        self.images = (
            self.root / "Images"
        )

        self.empty = (
            self.root / "Empty"
        )

        self.reports.mkdir(
            parents=True
        )

        self.images.mkdir()

        self.empty.mkdir()

        (
            self.root / "readme.txt"
        ).write_text(
            "Navigation test",
            encoding="utf-8"
        )

        (
            self.documents / "notes.txt"
        ).write_text(
            "Document notes",
            encoding="utf-8"
        )

        (
            self.reports / "report.txt"
        ).write_text(
            "Report contents",
            encoding="utf-8"
        )

        self.render = NodePath(
            "render"
        )

        self.addCleanup(
            self.render.removeNode
        )

        layout_engine = BaseExplorerApp.create_layout_engine(
            None
        )

        builder = DirectoryEnvironmentBuilder(
            layout_engine=layout_engine
        )

        self.manager = DirectoryEnvironmentManager(
            parent=self.render,
            directory_enumerator=DirectoryEnumerator(),
            environment_builder=builder,
            renderer_factory=HeadlessEnvironmentRenderer
        )

        self.addCleanup(
            self.manager.destroy
        )

        self.initial_environment = (
            self.manager.load_directory(
                str(self.root)
            )
        )

        self.camera = Mock()

        self.camera.eye_height = 1.7

        self.camera.capture_state.return_value = CameraState(
            pose=CameraPose(
                position=(0.0, 0.0, 1.7),
                orientation=(0.0, 0.0, 0.0)
            ),
            reset_pose=CameraPose(
                position=(0.0, -100.0, 100.0),
                orientation=(0.0, -45.0, 0.0)
            ),
            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        self.monitor = Mock()

        self.monitor.enabled = True

        self.monitor.disable.side_effect = (
            self.disable_monitor
        )

        self.monitor.enable.side_effect = (
            self.enable_monitor
        )

        self.controller = DirectoryTransitionController(
            environment_manager=self.manager,
            camera_controller=self.camera,
            crossing_monitor=self.monitor
        )

        self.controller.logger = Mock()


    def disable_monitor(self):

        self.monitor.enabled = False


    def enable_monitor(self):

        self.monitor.enabled = True


    def create_crossing_event(
        self,
        placement
    ):

        event = GatewayCrossingEvent(
            metadata=placement.metadata,
            intersection=GatewayIntersection(
                position=(0.0, 0.0, 1.7),
                direction=GatewayCrossingDirection.FRONT_TO_BACK,
                segment_fraction=0.5
            ),
            world_position=(
                placement.position[0],
                placement.position[1],
                placement.position[2] + 1.7
            )
        )

        return event


    def find_gateway(
        self,
        destination,
        gateway_type
    ):

        layout = (
            self.manager.active_environment.layout
        )

        destination_path = (
            self.controller.normalise_path(
                str(destination)
            )
        )

        for placement in layout.get_gateway_placements():

            if placement.gateway_type != gateway_type:

                continue

            gateway_path = (
                self.controller.normalise_path(
                    placement.metadata.destination_path
                )
            )

            if gateway_path == destination_path:

                return placement

        self.fail(
            f"No gateway found for {destination}."
        )


    def navigate(
        self,
        destination,
        gateway_type=GatewayType.CHILD_DIRECTORY
    ):

        placement = self.find_gateway(
            destination=destination,
            gateway_type=gateway_type
        )

        event = self.create_crossing_event(
            placement
        )

        result = self.controller.transition(
            event
        )

        self.assertTrue(
            result.successful,
            result.error_message
        )

        self.assertEqual(
            self.manager.active_directory_path,
            str(destination)
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )

        self.assertFalse(
            self.manager.has_pending_replacement
        )

        self.assertTrue(
            self.monitor.enabled
        )

        return result


    def test_real_directory_child_navigation(self):

        self.navigate(
            self.documents
        )

        snapshot = (
            self.manager.active_environment.snapshot
        )

        self.assertEqual(
            snapshot.file_count,
            1
        )

        self.assertEqual(
            snapshot.directory_count,
            1
        )


    def test_child_arrival_uses_parent_gateway(self):

        result = self.navigate(
            self.documents
        )

        self.assertFalse(
            result.used_fallback_arrival
        )

        gateway = result.arrival.reciprocal_gateway

        self.assertEqual(
            gateway.gateway_type,
            GatewayType.PARENT_DIRECTORY
        )

        self.assertEqual(
            gateway.metadata.destination_path,
            str(self.root)
        )


    def test_parent_arrival_uses_child_gateway(self):

        self.navigate(
            self.documents
        )

        result = self.navigate(
            destination=self.root,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.assertFalse(
            result.used_fallback_arrival
        )

        gateway = result.arrival.reciprocal_gateway

        self.assertEqual(
            gateway.gateway_type,
            GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(
            gateway.metadata.destination_path,
            str(self.documents)
        )


    def test_multiple_directory_levels(self):

        self.navigate(
            self.documents
        )

        self.navigate(
            self.reports
        )

        self.navigate(
            destination=self.documents,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.navigate(
            destination=self.root,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )


    def test_sibling_directory_navigation(self):

        self.navigate(
            self.documents
        )

        self.navigate(
            destination=self.root,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        self.navigate(
            self.images
        )


    def test_empty_directory_navigation(self):

        self.navigate(
            self.empty
        )

        snapshot = (
            self.manager.active_environment.snapshot
        )

        self.assertTrue(
            snapshot.is_empty
        )

        self.navigate(
            destination=self.root,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )


    def test_previous_environment_released(self):

        self.navigate(
            self.documents
        )

        self.assertTrue(
            self.initial_environment.destroyed
        )

        self.assertTrue(
            self.initial_environment.container.isEmpty()
        )


    def test_arrival_within_destination_bounds(self):

        result = self.navigate(
            self.documents
        )

        x, y, z = result.arrival.position

        bounds = (
            self.manager.active_environment.layout.bounds
        )

        self.assertTrue(
            bounds.contains(x, y)
        )

        self.assertAlmostEqual(
            z,
            1.7
        )


    def test_navigation_mode_preserved(self):

        result = self.navigate(
            self.documents
        )

        self.camera.reposition.assert_called_once_with(
            position=result.arrival.position,
            orientation=result.arrival.orientation,
            navigation_mode=NavigationMode.GROUND_LEVEL
        )


    def test_reset_target_matches_destination_overview(self):

        self.navigate(
            self.documents
        )

        layout = (
            self.manager.active_environment.layout
        )

        pose = self.controller.overview_resolver.resolve(
            layout
        )

        self.camera.set_reset_position.assert_called_once_with(
            position=pose.position,
            orientation=pose.orientation
        )


    def test_missing_destination_preserves_environment(self):

        missing = (
            self.root / "Missing"
        )

        event = GatewayCrossingEvent(
            metadata=GatewayMetadata(
                name="Missing",
                destination_path=str(missing),
                gateway_type=GatewayType.CHILD_DIRECTORY
            ),
            intersection=GatewayIntersection(
                position=(0.0, 0.0, 1.7),
                direction=GatewayCrossingDirection.FRONT_TO_BACK,
                segment_fraction=0.5
            ),
            world_position=(0.0, 0.0, 1.7)
        )

        result = self.controller.transition(
            event
        )

        self.assertFalse(
            result.successful
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertIs(
            self.manager.active_environment,
            self.initial_environment
        )

        self.assertTrue(
            self.initial_environment.is_visible
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )

        self.assertTrue(
            self.monitor.enabled
        )

        self.camera.reposition.assert_not_called()


    def test_deleted_destination_preserves_environment(self):

        placement = self.find_gateway(
            destination=self.empty,
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.empty.rmdir()

        event = self.create_crossing_event(
            placement
        )

        result = self.controller.transition(
            event
        )

        self.assertFalse(
            result.successful
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertIs(
            self.manager.active_environment,
            self.initial_environment
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_camera_failure_rolls_back_real_environment(self):

        placement = self.find_gateway(
            destination=self.documents,
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        self.camera.reposition.side_effect = (
            RuntimeError("Camera reposition failed.")
        )

        event = self.create_crossing_event(
            placement
        )

        result = self.controller.transition(
            event
        )

        self.assertFalse(
            result.successful
        )

        self.assertFalse(
            result.recovery_failed
        )

        self.assertIs(
            self.manager.active_environment,
            self.initial_environment
        )

        self.assertTrue(
            self.initial_environment.is_visible
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )

        self.camera.restore_state.assert_called_once_with(
            self.camera.capture_state.return_value
        )


    def test_repeated_navigation_does_not_accumulate_containers(self):

        for iteration in range(10):

            with self.subTest(
                iteration=iteration
            ):

                self.navigate(
                    self.documents
                )

                self.navigate(
                    destination=self.root,
                    gateway_type=GatewayType.PARENT_DIRECTORY
                )

                self.assertEqual(
                    self.manager.node.getNumChildren(),
                    1
                )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )