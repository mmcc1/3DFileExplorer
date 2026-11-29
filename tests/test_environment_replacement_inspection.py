import unittest

from types import SimpleNamespace

from unittest.mock import Mock

from unittest.mock import patch

from inspect_environment_replacement import (
    InspectionTimings,
    TimedDirectoryEnumerator,
    TimedDirectoryEnvironmentBuilder,
    TimedEnvironmentRenderer,
    EnvironmentReplacementInspectionApp
)


class InspectionTimingsTests(unittest.TestCase):

    def test_initial_values(self):

        timings = InspectionTimings()

        self.assertEqual(
            timings.enumeration_duration,
            0.0
        )

        self.assertEqual(
            timings.layout_duration,
            0.0
        )

        self.assertEqual(
            timings.materialisation_duration,
            0.0
        )

        self.assertEqual(
            timings.total_duration,
            0.0
        )


    def test_construction_duration(self):

        timings = InspectionTimings()

        timings.enumeration_duration = 1.0

        timings.layout_duration = 2.0

        timings.materialisation_duration = 3.0

        timings.total_duration = 7.0

        self.assertEqual(
            timings.construction_duration,
            6.0
        )


    def test_reset(self):

        timings = InspectionTimings()

        timings.enumeration_duration = 1.0

        timings.layout_duration = 2.0

        timings.materialisation_duration = 3.0

        timings.total_duration = 7.0

        timings.reset()

        self.assertEqual(
            timings.construction_duration,
            0.0
        )

        self.assertEqual(
            timings.total_duration,
            0.0
        )


class TimedComponentTests(unittest.TestCase):

    def setUp(self):

        self.timings = InspectionTimings()


    def test_enumeration_timing(self):

        snapshot = object()

        enumerator = TimedDirectoryEnumerator(
            timings=self.timings
        )

        with patch(
            "filesystem.directory_enumerator."
            "DirectoryEnumerator.enumerate",
            return_value=snapshot
        ):

            with patch(
                "inspect_environment_replacement.perf_counter",
                side_effect=[10.0, 12.0]
            ):

                result = enumerator.enumerate(
                    r"C:\Projects"
                )

        self.assertIs(
            result,
            snapshot
        )

        self.assertEqual(
            self.timings.enumeration_duration,
            2.0
        )


    def test_failed_enumeration_timing(self):

        enumerator = TimedDirectoryEnumerator(
            timings=self.timings
        )

        with patch(
            "filesystem.directory_enumerator."
            "DirectoryEnumerator.enumerate",
            side_effect=PermissionError(
                "Access denied."
            )
        ):

            with patch(
                "inspect_environment_replacement.perf_counter",
                side_effect=[10.0, 11.0]
            ):

                with self.assertRaises(PermissionError):

                    enumerator.enumerate(
                        r"C:\Projects"
                    )

        self.assertEqual(
            self.timings.enumeration_duration,
            1.0
        )


    def test_layout_timing(self):

        layout = object()

        builder = TimedDirectoryEnvironmentBuilder(
            layout_engine=Mock(),
            timings=self.timings
        )

        with patch(
            "filesystem.directory_environment_builder."
            "DirectoryEnvironmentBuilder.build",
            return_value=layout
        ):

            with patch(
                "inspect_environment_replacement.perf_counter",
                side_effect=[20.0, 23.0]
            ):

                result = builder.build(
                    object()
                )

        self.assertIs(
            result,
            layout
        )

        self.assertEqual(
            self.timings.layout_duration,
            3.0
        )


    def test_failed_layout_timing(self):

        builder = TimedDirectoryEnvironmentBuilder(
            layout_engine=Mock(),
            timings=self.timings
        )

        with patch(
            "filesystem.directory_environment_builder."
            "DirectoryEnvironmentBuilder.build",
            side_effect=ValueError(
                "Invalid layout."
            )
        ):

            with patch(
                "inspect_environment_replacement.perf_counter",
                side_effect=[20.0, 22.0]
            ):

                with self.assertRaises(ValueError):

                    builder.build(
                        object()
                    )

        self.assertEqual(
            self.timings.layout_duration,
            2.0
        )


    def test_materialisation_timing(self):

        renderer = TimedEnvironmentRenderer(
            parent=Mock(),
            timings=self.timings
        )

        layout = object()

        with patch(
            "rendering.environment_renderer."
            "EnvironmentRenderer.create"
        ) as create:

            with patch(
                "inspect_environment_replacement.perf_counter",
                side_effect=[30.0, 34.0]
            ):

                renderer.create(
                    layout
                )

        create.assert_called_once_with(
            layout
        )

        self.assertEqual(
            self.timings.materialisation_duration,
            4.0
        )


    def test_failed_materialisation_timing(self):

        renderer = TimedEnvironmentRenderer(
            parent=Mock(),
            timings=self.timings
        )

        with patch(
            "rendering.environment_renderer."
            "EnvironmentRenderer.create",
            side_effect=RuntimeError(
                "Materialisation failed."
            )
        ):

            with patch(
                "inspect_environment_replacement.perf_counter",
                side_effect=[30.0, 35.0]
            ):

                with self.assertRaises(RuntimeError):

                    renderer.create(
                        object()
                    )

        self.assertEqual(
            self.timings.materialisation_duration,
            5.0
        )


class EnvironmentReplacementInspectionTests(
    unittest.TestCase
):

    def setUp(self):

        self.previous = SimpleNamespace(
            directory_path=r"C:\Projects",
            layout=object(),
            renderer=Mock()
        )

        self.replacement = SimpleNamespace(
            directory_path=r"C:\Projects\Example",
            layout=object(),
            renderer=Mock()
        )

        self.manager = Mock()

        self.manager.active_environment = (
            self.previous
        )

        self.manager.active_directory_path = (
            self.previous.directory_path
        )

        self.monitor = Mock()

        self.app = SimpleNamespace(
            first_directory=r"C:\Projects",
            second_directory=r"C:\Projects\Example",
            environment_manager=self.manager,
            gateway_crossing_monitor=self.monitor,
            transition_in_progress=False,
            successful_loads=1,
            failed_loads=0,
            timings=InspectionTimings(),
            layout=self.previous.layout,
            environment_renderer=self.previous.renderer,
            synchronise_environment=Mock(),
            reposition_camera=Mock(),
            update_window_title=Mock(),
            print_replacement_success=Mock(),
            print_replacement_failure=Mock(),
            print_layout_information=Mock()
        )

        self.operation = Mock(
            side_effect=self.perform_replacement
        )


    def perform_replacement(self):

        self.manager.active_environment = (
            self.replacement
        )

        self.manager.active_directory_path = (
            self.replacement.directory_path
        )

        return self.replacement


    def replace_environment(self):

        with patch("builtins.print"):

            result = (
                EnvironmentReplacementInspectionApp
                .replace_environment(
                    self.app,
                    operation=self.operation,
                    description="Test replacement"
                )
            )

        return result


    def test_successful_replacement(self):

        result = self.replace_environment()

        self.assertTrue(
            result
        )

        self.assertEqual(
            self.app.successful_loads,
            2
        )

        self.assertEqual(
            self.app.failed_loads,
            0
        )


    def test_monitor_disabled_and_enabled(self):

        self.replace_environment()

        self.monitor.disable.assert_called_once()

        self.monitor.enable.assert_called_once()


    def test_monitor_disabled_before_loading(self):

        def operation():

            self.monitor.disable.assert_called_once()

            self.monitor.enable.assert_not_called()

            return self.perform_replacement()

        self.operation.side_effect = operation

        self.replace_environment()


    def test_environment_synchronised(self):

        self.replace_environment()

        self.app.synchronise_environment.assert_called_once_with(
            self.replacement
        )


    def test_camera_repositioned(self):

        self.replace_environment()

        self.app.reposition_camera.assert_called_once()


    def test_window_title_updated(self):

        self.replace_environment()

        self.app.update_window_title.assert_called_once()


    def test_success_diagnostics(self):

        self.replace_environment()

        self.app.print_replacement_success.assert_called_once_with(
            self.previous
        )

        self.app.print_layout_information.assert_called_once()


    def test_transition_flag_cleared(self):

        self.replace_environment()

        self.assertFalse(
            self.app.transition_in_progress
        )


    def test_transition_flag_set_during_loading(self):

        def operation():

            self.assertTrue(
                self.app.transition_in_progress
            )

            return self.perform_replacement()

        self.operation.side_effect = operation

        self.replace_environment()


    def test_concurrent_request_rejected(self):

        self.app.transition_in_progress = True

        result = self.replace_environment()

        self.assertFalse(
            result
        )

        self.operation.assert_not_called()

        self.monitor.disable.assert_not_called()

        self.monitor.enable.assert_not_called()


    def test_failed_replacement(self):

        self.operation.side_effect = PermissionError(
            "Access denied."
        )

        result = self.replace_environment()

        self.assertFalse(
            result
        )

        self.assertEqual(
            self.app.successful_loads,
            1
        )

        self.assertEqual(
            self.app.failed_loads,
            1
        )


    def test_failed_replacement_does_not_reposition_camera(self):

        self.operation.side_effect = RuntimeError(
            "Loading failed."
        )

        self.replace_environment()

        self.app.reposition_camera.assert_not_called()

        self.app.update_window_title.assert_not_called()

        self.app.synchronise_environment.assert_not_called()


    def test_monitor_reenabled_after_failure(self):

        self.operation.side_effect = RuntimeError(
            "Loading failed."
        )

        self.replace_environment()

        self.monitor.enable.assert_called_once()

        self.assertFalse(
            self.app.transition_in_progress
        )


    def test_failure_diagnostics(self):

        exception = RuntimeError(
            "Loading failed."
        )

        self.operation.side_effect = exception

        self.replace_environment()

        self.app.print_replacement_failure.assert_called_once_with(
            exception=exception,
            previous=self.previous
        )

        self.app.print_replacement_success.assert_not_called()


    def test_timings_reset_before_loading(self):

        self.app.timings.enumeration_duration = 10.0

        self.app.timings.layout_duration = 20.0

        self.app.timings.materialisation_duration = 30.0

        def operation():

            self.assertEqual(
                self.app.timings.construction_duration,
                0.0
            )

            return self.perform_replacement()

        self.operation.side_effect = operation

        self.replace_environment()


    def test_total_operation_timing(self):

        with patch(
            "inspect_environment_replacement.perf_counter",
            side_effect=[100.0, 105.0]
        ):

            self.replace_environment()

        self.assertEqual(
            self.app.timings.total_duration,
            5.0
        )


    def test_monitor_reenabled_after_camera_failure(self):

        self.app.reposition_camera.side_effect = (
            RuntimeError(
                "Camera repositioning failed."
            )
        )

        with self.assertRaises(RuntimeError):

            self.replace_environment()

        self.monitor.enable.assert_called_once()

        self.assertFalse(
            self.app.transition_in_progress
        )

        self.assertIs(
            self.manager.active_environment,
            self.replacement
        )


    def test_synchronise_environment(self):

        EnvironmentReplacementInspectionApp.synchronise_environment(
            self.app,
            self.replacement
        )

        self.assertIs(
            self.app.layout,
            self.replacement.layout
        )

        self.assertIs(
            self.app.environment_renderer,
            self.replacement.renderer
        )


    def test_gateway_provider(self):

        gateways = (
            object(),
            object()
        )

        self.manager.get_directory_gateways.return_value = (
            gateways
        )

        result = (
            EnvironmentReplacementInspectionApp
            .get_directory_gateways(
                self.app
            )
        )

        self.assertEqual(
            result,
            gateways
        )


    def test_gateway_provider_without_manager(self):

        self.app.environment_manager = None

        result = (
            EnvironmentReplacementInspectionApp
            .get_directory_gateways(
                self.app
            )
        )

        self.assertEqual(
            result,
            ()
        )


    def test_camera_reset_position_updated(self):

        position = object()

        orientation = object()

        self.app.render = object()

        self.app.camera = Mock()

        self.app.camera.getPos.return_value = (
            position
        )

        self.app.camera.getHpr.return_value = (
            orientation
        )

        self.app.configure_camera = Mock()

        self.app.navigation_controller = Mock()

        EnvironmentReplacementInspectionApp.reposition_camera(
            self.app
        )

        self.app.configure_camera.assert_called_once()

        self.app.camera.getPos.assert_called_once_with(
            self.app.render
        )

        self.app.camera.getHpr.assert_called_once_with(
            self.app.render
        )

        controller = self.app.navigation_controller

        controller.set_reset_position.assert_called_once_with(
            position=position,
            orientation=orientation
        )

        controller.reset_camera.assert_called_once()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )