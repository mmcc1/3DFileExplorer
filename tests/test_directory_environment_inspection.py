import errno
import unittest

from datetime import datetime

from types import SimpleNamespace

from unittest.mock import Mock
from unittest.mock import patch

from inspect_directory_environment import (
    DirectoryEnvironmentInspectionApp
)

from inspect_directory_environment import main

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from models.directory_snapshot import DirectorySnapshot

from models.filesystem_warning import FilesystemWarning


class DirectoryEnvironmentInspectionTests(unittest.TestCase):

    def setUp(self):

        self.timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )

        self.snapshot = DirectorySnapshot(
            directory_path=r"C:\Projects\Example",
            parent_path=r"C:\Projects",
            enumerated_at=self.timestamp
        )


    def create_application_state(self):

        application = SimpleNamespace(
            snapshot=self.snapshot,
            enumeration_duration=0.1,
            layout_duration=0.0,
            materialisation_duration=0.0,
            layout_engine=Mock(),
            layout=None,
            render=Mock(),
            environment_renderer=None,
            win=Mock()
        )

        return application


    def test_invalid_snapshot(self):

        with self.assertRaises(TypeError):

            DirectoryEnvironmentInspectionApp(
                snapshot=None,
                enumeration_duration=0.1
            )


    def test_snapshot_available_before_base_initialisation(self):

        def initialise_base(application):

            self.assertIs(
                application.snapshot,
                self.snapshot
            )

            self.assertEqual(
                application.enumeration_duration,
                0.1
            )

            self.assertEqual(
                application.layout_duration,
                0.0
            )

            self.assertEqual(
                application.materialisation_duration,
                0.0
            )

        with patch(
            "app.BaseExplorerApp.__init__",
            autospec=True,
            side_effect=initialise_base
        ) as initialise:

            DirectoryEnvironmentInspectionApp(
                snapshot=self.snapshot,
                enumeration_duration=0.1
            )

        initialise.assert_called_once()


    def test_window_title_contains_directory(self):

        with patch(
            "app.BaseExplorerApp.__init__",
            return_value=None
        ):

            application = DirectoryEnvironmentInspectionApp(
                snapshot=self.snapshot,
                enumeration_duration=0.1
            )

        application.win = Mock()

        with patch(
            "app.BaseExplorerApp.configure_window"
        ) as configure:

            application.configure_window()

        configure.assert_called_once()

        arguments = (
            application.win.requestProperties.call_args.args
        )

        properties = arguments[0]

        self.assertEqual(
            properties.getTitle(),
            r"3D File Explorer - C:\Projects\Example"
        )


    def test_environment_builder_receives_layout_engine(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ) as builder:

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ):

                DirectoryEnvironmentInspectionApp.create_initial_environment(
                    application
                )

        builder.assert_called_once_with(
            layout_engine=application.layout_engine
        )


    def test_environment_builder_receives_snapshot(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ) as builder:

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ):

                DirectoryEnvironmentInspectionApp.create_initial_environment(
                    application
                )

        builder.return_value.build.assert_called_once_with(
            self.snapshot
        )


    def test_generated_layout_retained(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ) as builder:

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ):

                DirectoryEnvironmentInspectionApp.create_initial_environment(
                    application
                )

        expected_layout = (
            builder.return_value.build.return_value
        )

        self.assertIs(
            application.layout,
            expected_layout
        )


    def test_renderer_receives_scene_parent(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ):

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ) as renderer:

                DirectoryEnvironmentInspectionApp.create_initial_environment(
                    application
                )

        renderer.assert_called_once_with(
            parent=application.render
        )


    def test_renderer_receives_generated_layout(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ):

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ) as renderer:

                DirectoryEnvironmentInspectionApp.create_initial_environment(
                    application
                )

        renderer.return_value.create.assert_called_once_with(
            application.layout
        )

        self.assertIs(
            application.environment_renderer,
            renderer.return_value
        )


    def test_environment_construction_timings(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ):

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ):

                with patch(
                    "inspect_directory_environment.perf_counter",
                    side_effect=(
                        10.0,
                        10.25,
                        20.0,
                        22.5
                    )
                ):

                    DirectoryEnvironmentInspectionApp.create_initial_environment(
                        application
                    )

        self.assertAlmostEqual(
            application.layout_duration,
            0.25
        )

        self.assertAlmostEqual(
            application.materialisation_duration,
            2.5
        )


    def test_layout_failure_prevents_materialisation(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ) as builder:

            builder.return_value.build.side_effect = (
                RuntimeError("Layout construction failed.")
            )

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ) as renderer:

                with self.assertRaises(RuntimeError):

                    DirectoryEnvironmentInspectionApp.create_initial_environment(
                        application
                    )

        renderer.assert_not_called()


    def test_renderer_retained_after_materialisation_failure(self):

        application = self.create_application_state()

        with patch(
            "inspect_directory_environment.DirectoryEnvironmentBuilder"
        ):

            with patch(
                "inspect_directory_environment.EnvironmentRenderer"
            ) as renderer:

                renderer.return_value.create.side_effect = (
                    RuntimeError("Materialisation failed.")
                )

                with self.assertRaises(RuntimeError):

                    DirectoryEnvironmentInspectionApp.create_initial_environment(
                        application
                    )

        self.assertIs(
            application.environment_renderer,
            renderer.return_value
        )


    def test_no_filesystem_warnings(self):

        application = self.create_application_state()

        with patch("builtins.print") as output:

            DirectoryEnvironmentInspectionApp.print_filesystem_warnings(
                application
            )

        output.assert_not_called()


    def test_filesystem_warnings_reported(self):

        warning = FilesystemWarning(
            path=r"C:\Projects\Example\missing.txt",
            operation="stat",
            message="File not found.",
            error_number=errno.ENOENT
        )

        snapshot = DirectorySnapshot(
            directory_path=self.snapshot.directory_path,
            parent_path=self.snapshot.parent_path,
            enumerated_at=self.timestamp,
            warnings=(warning,)
        )

        application = self.create_application_state()

        application.snapshot = snapshot

        with patch("builtins.print") as output:

            DirectoryEnvironmentInspectionApp.print_filesystem_warnings(
                application
            )

        output.assert_any_call(
            "FILESYSTEM WARNINGS"
        )

        output.assert_any_call(
            f"Path: {warning.path}"
        )

        output.assert_any_call(
            f"Message: {warning.message}"
        )


    def test_main_enumerates_requested_directory(self):

        with patch(
            "sys.argv",
            [
                "inspect_directory_environment.py",
                r"C:\Projects\Example"
            ]
        ):

            with patch(
                "inspect_directory_environment.DirectoryEnumerator"
            ) as enumerator:

                enumerator.return_value.enumerate.return_value = (
                    self.snapshot
                )

                with patch(
                    "inspect_directory_environment.DirectoryEnvironmentInspectionApp"
                ):

                    with patch("builtins.print"):

                        result = main()

        enumerator.return_value.enumerate.assert_called_once_with(
            r"C:\Projects\Example"
        )

        self.assertEqual(
            result,
            0
        )


    def test_main_passes_snapshot_and_duration(self):

        with patch(
            "sys.argv",
            ["inspect_directory_environment.py"]
        ):

            with patch(
                "inspect_directory_environment.DirectoryEnumerator"
            ) as enumerator:

                enumerator.return_value.enumerate.return_value = (
                    self.snapshot
                )

                with patch(
                    "inspect_directory_environment.DirectoryEnvironmentInspectionApp"
                ) as application:

                    with patch(
                        "inspect_directory_environment.perf_counter",
                        side_effect=(10.0, 10.5)
                    ):

                        with patch("builtins.print"):

                            main()

        application.assert_called_once_with(
            snapshot=self.snapshot,
            enumeration_duration=0.5
        )


    def test_main_runs_and_destroys_application(self):

        with patch(
            "sys.argv",
            ["inspect_directory_environment.py"]
        ):

            with patch(
                "inspect_directory_environment.DirectoryEnumerator"
            ) as enumerator:

                enumerator.return_value.enumerate.return_value = (
                    self.snapshot
                )

                with patch(
                    "inspect_directory_environment.DirectoryEnvironmentInspectionApp"
                ) as application:

                    with patch("builtins.print"):

                        main()

        application.return_value.run.assert_called_once()

        application.return_value.destroy.assert_called_once()


    def test_main_destroys_application_after_run_failure(self):

        with patch(
            "sys.argv",
            ["inspect_directory_environment.py"]
        ):

            with patch(
                "inspect_directory_environment.DirectoryEnumerator"
            ) as enumerator:

                enumerator.return_value.enumerate.return_value = (
                    self.snapshot
                )

                with patch(
                    "inspect_directory_environment.DirectoryEnvironmentInspectionApp"
                ) as application:

                    application.return_value.run.side_effect = (
                        RuntimeError("Application failed.")
                    )

                    with patch("builtins.print"):

                        with self.assertRaises(RuntimeError):

                            main()

        application.return_value.destroy.assert_called_once()


    def test_enumeration_failure_prevents_application_creation(self):

        exception = DirectoryEnumerationError(
            directory_path=r"C:\Missing",
            original_exception=FileNotFoundError(
                errno.ENOENT,
                "Directory not found."
            )
        )

        with patch(
            "sys.argv",
            [
                "inspect_directory_environment.py",
                r"C:\Missing"
            ]
        ):

            with patch(
                "inspect_directory_environment.DirectoryEnumerator"
            ) as enumerator:

                enumerator.return_value.enumerate.side_effect = (
                    exception
                )

                with patch(
                    "inspect_directory_environment.DirectoryEnvironmentInspectionApp"
                ) as application:

                    with patch("builtins.print"):

                        result = main()

        application.assert_not_called()

        self.assertEqual(
            result,
            1
        )


    def test_invalid_path_prevents_application_creation(self):

        with patch(
            "sys.argv",
            [
                "inspect_directory_environment.py",
                ""
            ]
        ):

            with patch(
                "inspect_directory_environment.DirectoryEnumerator"
            ) as enumerator:

                enumerator.return_value.enumerate.side_effect = (
                    ValueError("Directory path cannot be empty.")
                )

                with patch(
                    "inspect_directory_environment.DirectoryEnvironmentInspectionApp"
                ) as application:

                    with patch("builtins.print"):

                        result = main()

        application.assert_not_called()

        self.assertEqual(
            result,
            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )