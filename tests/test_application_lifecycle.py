import unittest

from pathlib import Path

from types import SimpleNamespace

from unittest.mock import Mock

from unittest.mock import patch

from app import FileExplorerApp

from base_explorer_app import BaseExplorerApp

from models.environment_transition_result import (
    EnvironmentTransitionResult
)

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType

from functools import partial

from rendering.environment_renderer import EnvironmentRenderer

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)


class ApplicationLifecycleTests(unittest.TestCase):

    def create_application(self):

        # Allocate without starting Panda3D.

        app = FileExplorerApp.__new__(
            FileExplorerApp
        )

        app.initial_directory = r"C:\Projects"

        app.include_drive_details = True

        app.file_rendering_mode = (
            FileRenderingMode.INDIVIDUAL
        )

        app.gateway_structure_rendering_mode = (
            GatewayStructureRenderingMode.INDIVIDUAL
        )

        app.gateway_signage_rendering_mode = (
            GatewaySignageRenderingMode.EAGER
        )

        app.gateway_signage_task_name = (
            "gateway_signage_update"
        )

        app.gateway_signage_task_registered = False

        app.enable_dynamic_metadata = False

        app.file_metadata_task_name = (
            "file_metadata_update"
        )

        app.file_metadata_task_registered = False

        app.drive_hub_layout_engine = Mock()

        app.environment_manager = Mock()

        app.transition_controller = Mock()

        app.navigation_controller = Mock()

        app.gateway_crossing_monitor = Mock()

        app.rendering_effects = Mock()

        app.environment_renderer = Mock()

        app.layout_engine = Mock()

        app.layout = object()

        app.render = object()

        app.win = Mock()

        app.logger = Mock()

        app.ignore = Mock()

        return app


    def test_explicit_initial_directory(self):

        with patch.object(
            BaseExplorerApp,
            "__init__",
            return_value=None
        ):

            app = FileExplorerApp(
                initial_directory=r"C:\Projects"
            )

        self.assertEqual(
            app.initial_directory,
            r"C:\Projects"
        )


    def test_default_initial_directory(self):

        with patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        ):

            app = FileExplorerApp()

        self.assertIsNone(
            app.initial_directory
        )


    def test_initial_resource_references(self):

        with patch.object(
            BaseExplorerApp,
            "__init__",
            return_value=None
        ):

            app = FileExplorerApp()

        self.assertIsNone(
            app.environment_manager
        )

        self.assertIsNone(
            app.transition_controller
        )

        self.assertIsNone(
            app.drive_hub_layout_engine
        )


    def test_initial_environment_creation(self):

        app = self.create_application()

        location = EnvironmentLocation.directory(
            app.initial_directory
        )

        environment = SimpleNamespace(

            location=location,

            layout=object(),

            renderer=Mock(),

            snapshot=Mock()
        )

        directory_factory = Mock()

        drive_hub_factory = Mock()

        app.create_directory_factory = Mock(
            return_value=directory_factory
        )

        app.create_drive_hub_factory = Mock(
            return_value=drive_hub_factory
        )

        app.create_initial_location = Mock(
            return_value=location
        )

        app.update_window_title = Mock()

        app.log_filesystem_warnings = Mock()

        with patch(

            "app.DriveHubLayoutEngine"

        ) as layout_factory:

            with patch(

                "app.EnvironmentManager"

            ) as manager_factory:

                manager = manager_factory.return_value

                manager.load_environment.return_value = (
                    environment
                )

                app.create_initial_environment()

        layout_factory.assert_called_once_with()

        self.assertIs(

            app.drive_hub_layout_engine,

            layout_factory.return_value
        )

        app.create_directory_factory.assert_called_once_with()

        app.create_drive_hub_factory.assert_called_once_with()

        manager_factory.assert_called_once_with(

            parent=app.render,

            factories={

                EnvironmentType.DIRECTORY:
                    directory_factory,

                EnvironmentType.DRIVE_HUB:
                    drive_hub_factory
            }
        )

        app.create_initial_location.assert_called_once_with()

        manager.load_environment.assert_called_once_with(
            location
        )

        self.assertIs(

            app.environment_manager,

            manager
        )

        self.assertIs(

            app.layout,

            environment.layout
        )

        self.assertIs(

            app.environment_renderer,

            environment.renderer
        )

        app.update_window_title.assert_called_once()

        app.log_filesystem_warnings.assert_called_once_with(
            environment.snapshot
        )


    def test_transition_controller_creation(self):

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
                "app.EnvironmentTransitionController"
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


    def test_gateway_provider(self):

        app = self.create_application()

        gateways = (
            object(),
            object()
        )

        app.environment_manager.get_directory_gateways.return_value = (
            gateways
        )

        result = app.get_directory_gateways()

        self.assertEqual(
            result,
            gateways
        )


    def test_gateway_provider_without_manager(self):

        app = self.create_application()

        app.environment_manager = None

        self.assertEqual(
            app.get_directory_gateways(),
            ()
        )


    def test_synchronise_environment(self):

        app = self.create_application()

        environment = SimpleNamespace(
            layout=object(),
            renderer=Mock()
        )

        app.synchronise_environment(
            environment
        )

        self.assertIs(
            app.layout,
            environment.layout
        )

        self.assertIs(
            app.environment_renderer,
            environment.renderer
        )


    def test_synchronise_without_environment(self):

        app = self.create_application()

        app.synchronise_environment(
            None
        )

        self.assertIsNone(
            app.layout
        )

        self.assertIsNone(
            app.environment_renderer
        )


    def test_window_title(self):

        app = self.create_application()

        app.environment_manager.active_location = (
            EnvironmentLocation.directory(
                r"C:\Projects"
            )
        )

        app.update_window_title()

        properties = (
            app.win.requestProperties.call_args.args[0]
        )

        self.assertEqual(

            properties.getTitle(),

            r"3D File Explorer - C:\Projects"
        )


    def test_window_title_without_active_environment(self):

        app = self.create_application()

        app.environment_manager.active_location = None

        app.update_window_title()

        properties = (
            app.win.requestProperties.call_args.args[0]
        )

        self.assertEqual(

            properties.getTitle(),

            "3D File Explorer - No active environment"
        )


    def test_manager_owns_renderer_destruction(self):

        app = self.create_application()

        renderer = app.environment_renderer

        manager = app.environment_manager

        app.destroy_application_resources()

        renderer.destroy.assert_not_called()

        manager.destroy.assert_called_once()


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


    def test_resource_references_released(self):

        app = self.create_application()

        app.destroy_application_resources()

        self.assertIsNone(
            app.environment_manager
        )

        self.assertIsNone(
            app.transition_controller
        )

        self.assertIsNone(
            app.environment_renderer
        )

        self.assertIsNone(
            app.navigation_controller
        )

        self.assertIsNone(
            app.gateway_crossing_monitor
        )

        self.assertIsNone(
            app.rendering_effects
        )

        self.assertIsNone(
            app.layout
        )

        self.assertIsNone(
            app.layout_engine
        )

        self.assertIsNone(
            app.drive_hub_layout_engine
        )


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


    def test_cleanup_without_manager(self):

        app = self.create_application()

        app.environment_manager = None

        app.environment_renderer = None

        app.destroy_application_resources()

        self.assertIsNone(
            app.transition_controller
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


    def test_manager_reference_released_after_failure(self):

        app = self.create_application()

        app.environment_manager.destroy.side_effect = (
            RuntimeError("Manager cleanup failed.")
        )

        with self.assertRaises(RuntimeError):

            app.destroy_application_resources()

        self.assertIsNone(
            app.environment_manager
        )


    def test_drive_details_enabled_by_default(self):

        with patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        ):

            app = FileExplorerApp()

        self.assertTrue(
            app.include_drive_details
        )


    def test_drive_details_explicitly_disabled(self):

        with patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        ):

            app = FileExplorerApp(
                include_drive_details=False
            )

        self.assertFalse(
            app.include_drive_details
        )


    def test_initial_drive_hub_location(self):

        app = self.create_application()

        app.initial_directory = None

        with patch(

            "app.DirectoryEnumerator"

        ) as enumerator_factory:

            location = app.create_initial_location()

        self.assertEqual(

            location,

            EnvironmentLocation.drive_hub()
        )

        enumerator_factory.assert_not_called()


    def test_initial_directory_location(self):

        app = self.create_application()

        normalised_path = Path(
            r"C:\Projects"
        )

        with patch(

            "app.DirectoryEnumerator"

        ) as enumerator_factory:

            enumerator = enumerator_factory.return_value

            enumerator.normalise_path.return_value = (
                normalised_path
            )

            location = app.create_initial_location()

        enumerator.normalise_path.assert_called_once_with(
            app.initial_directory
        )

        self.assertEqual(

            location,

            EnvironmentLocation.directory(
                str(normalised_path)
            )
        )


    def test_relative_initial_directory_location(self):

        app = self.create_application()

        app.initial_directory = "Projects"

        expected_path = (
            Path.cwd() / "Projects"
        )

        location = app.create_initial_location()

        self.assertEqual(

            location,

            EnvironmentLocation.directory(
                str(expected_path)
            )
        )


    def test_invalid_initial_directory_location(self):

        app = self.create_application()

        with patch(

            "app.DirectoryEnumerator"

        ) as enumerator_factory:

            enumerator = enumerator_factory.return_value

            enumerator.normalise_path.side_effect = (
                ValueError(
                    "Invalid directory path."
                )
            )

            with self.assertRaises(ValueError):

                app.create_initial_location()


    def test_default_file_rendering_mode(self):

        with patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        ):

            app = FileExplorerApp()

        self.assertEqual(
            app.file_rendering_mode,
            FileRenderingMode.INDIVIDUAL
        )


    def test_explicit_batched_file_rendering_mode(self):

        with patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        ):

            app = FileExplorerApp(
                file_rendering_mode=FileRenderingMode.BATCHED
            )

        self.assertEqual(
            app.file_rendering_mode,
            FileRenderingMode.BATCHED
        )


    def test_invalid_file_rendering_mode(self):

        with patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None

        ) as base_initialiser:

            with self.assertRaises(ValueError):

                FileExplorerApp(
                    file_rendering_mode="batched"
                )

        base_initialiser.assert_not_called()


    def test_batched_directory_factory_creation(self):

        app = self.create_application()

        app.file_rendering_mode = (
            FileRenderingMode.BATCHED
        )

        with patch(

            "app.DirectoryEnumerator"

        ) as enumerator_factory:

            with patch(

                "app.DirectoryEnvironmentBuilder"

            ) as builder_factory:

                factory = app.create_directory_factory()

        self.assertIs(

            factory.directory_enumerator,

            enumerator_factory.return_value
        )

        self.assertIs(

            factory.environment_builder,

            builder_factory.return_value
        )

        renderer_factory = factory.renderer_factory

        self.assertIsInstance(
            renderer_factory,
            partial
        )

        self.assertIs(
            renderer_factory.func,
            EnvironmentRenderer
        )

        self.assertEqual(

            renderer_factory.keywords,

            {
                "file_rendering_mode":
                    FileRenderingMode.BATCHED,

                "gateway_structure_rendering_mode":
                    GatewayStructureRenderingMode.INDIVIDUAL,

                "gateway_signage_rendering_mode":
                    GatewaySignageRenderingMode.EAGER,

                "enable_dynamic_metadata":
                    False
            }
        )


    def test_batched_configuration_does_not_affect_drive_hub(self):

        app = self.create_application()

        app.file_rendering_mode = (
            FileRenderingMode.BATCHED
        )

        app.gateway_structure_rendering_mode = (
            GatewayStructureRenderingMode.BATCHED
        )

        with patch(

            "app.DriveEnumerator"

        ) as enumerator_factory:

            with patch(

                "app.DriveInformationProvider"

            ) as provider_factory:

                with patch(

                    "app.DriveHubEnvironmentBuilder"

                ) as builder_factory:

                    with patch(

                        "app.DriveHubEnvironmentFactory"

                    ) as environment_factory:

                        result = app.create_drive_hub_factory()

        enumerator_factory.assert_called_once_with()

        provider_factory.assert_called_once_with(

            drive_api=enumerator_factory.return_value.drive_api
        )

        builder_factory.assert_called_once_with(

            layout_engine=app.drive_hub_layout_engine
        )

        environment_factory.assert_called_once_with(

            drive_enumerator=enumerator_factory.return_value,

            environment_builder=builder_factory.return_value,

            drive_information_provider=provider_factory.return_value
        )

        self.assertIs(

            result,

            environment_factory.return_value
        )


    def test_directory_factory_creation(self):

        app = self.create_application()

        with patch(

            "app.DirectoryEnumerator"

        ) as enumerator_factory:

            with patch(

                "app.DirectoryEnvironmentBuilder"

            ) as builder_factory:

                with patch(

                    "app.DirectoryEnvironmentFactory"

                ) as environment_factory:

                    result = app.create_directory_factory()

        enumerator_factory.assert_called_once_with()

        builder_factory.assert_called_once_with(

            layout_engine=app.layout_engine
        )

        environment_factory.assert_called_once()

        arguments = (
            environment_factory.call_args.kwargs
        )

        self.assertIs(

            arguments["directory_enumerator"],

            enumerator_factory.return_value
        )

        self.assertIs(

            arguments["environment_builder"],

            builder_factory.return_value
        )

        renderer_factory = (
            arguments["renderer_factory"]
        )

        self.assertIsInstance(
            renderer_factory,
            partial
        )

        self.assertIs(
            renderer_factory.func,
            EnvironmentRenderer
        )

        self.assertEqual(
            renderer_factory.args,
            ()
        )

        self.assertEqual(

            renderer_factory.keywords,

            {
                "file_rendering_mode":
                    FileRenderingMode.INDIVIDUAL,

                "gateway_structure_rendering_mode":
                    GatewayStructureRenderingMode.INDIVIDUAL,

                "gateway_signage_rendering_mode":
                    GatewaySignageRenderingMode.EAGER,

                "enable_dynamic_metadata":
                    False
            }
        )

        self.assertIs(

            result,

            environment_factory.return_value
        )


    def test_drive_hub_factory_with_details(self):

        app = self.create_application()

        with patch(

            "app.DriveEnumerator"

        ) as enumerator_factory:

            with patch(

                "app.DriveInformationProvider"

            ) as provider_factory:

                with patch(

                    "app.DriveHubEnvironmentBuilder"

                ) as builder_factory:

                    with patch(

                        "app.DriveHubEnvironmentFactory"

                    ) as environment_factory:

                        result = app.create_drive_hub_factory()

        enumerator = enumerator_factory.return_value

        enumerator_factory.assert_called_once_with()

        provider_factory.assert_called_once_with(

            drive_api=enumerator.drive_api
        )

        builder_factory.assert_called_once_with(

            layout_engine=app.drive_hub_layout_engine
        )

        environment_factory.assert_called_once_with(

            drive_enumerator=enumerator,

            environment_builder=builder_factory.return_value,

            drive_information_provider=provider_factory.return_value
        )

        self.assertIs(

            result,

            environment_factory.return_value
        )


    def test_drive_hub_factory_without_details(self):

        app = self.create_application()

        app.include_drive_details = False

        with patch(

            "app.DriveEnumerator"

        ) as enumerator_factory:

            with patch(

                "app.DriveInformationProvider"

            ) as provider_factory:

                with patch(

                    "app.DriveHubEnvironmentBuilder"

                ) as builder_factory:

                    with patch(

                        "app.DriveHubEnvironmentFactory"

                    ) as environment_factory:

                        result = app.create_drive_hub_factory()

        enumerator_factory.assert_called_once_with()

        provider_factory.assert_not_called()

        builder_factory.assert_called_once_with(

            layout_engine=app.drive_hub_layout_engine
        )

        environment_factory.assert_called_once_with(

            drive_enumerator=enumerator_factory.return_value,

            environment_builder=builder_factory.return_value,

            drive_information_provider=None
        )

        self.assertIs(

            result,

            environment_factory.return_value
        )


    def test_initial_drive_hub_environment_creation(self):

        app = self.create_application()

        app.initial_directory = None

        location = EnvironmentLocation.drive_hub()

        environment = SimpleNamespace(

            location=location,

            layout=object(),

            renderer=Mock(),

            snapshot=Mock()
        )

        app.create_directory_factory = Mock()

        app.create_drive_hub_factory = Mock()

        app.update_window_title = Mock()

        app.log_filesystem_warnings = Mock()

        with patch(

            "app.DriveHubLayoutEngine"

        ):

            with patch(

                "app.EnvironmentManager"

            ) as manager_factory:

                manager = manager_factory.return_value

                manager.load_environment.return_value = (
                    environment
                )

                app.create_initial_environment()

        manager.load_environment.assert_called_once_with(
            location
        )

        self.assertIs(

            app.environment_manager,

            manager
        )

        self.assertIs(

            app.layout,

            environment.layout
        )

        self.assertIs(

            app.environment_renderer,

            environment.renderer
        )

        app.update_window_title.assert_called_once()

        app.log_filesystem_warnings.assert_called_once_with(
            environment.snapshot
        )


    def test_drive_hub_window_title(self):

        app = self.create_application()

        app.environment_manager.active_location = (
            EnvironmentLocation.drive_hub()
        )

        app.update_window_title()

        properties = (
            app.win.requestProperties.call_args.args[0]
        )

        self.assertEqual(

            properties.getTitle(),

            "3D File Explorer - Drive Hub"
        )


    def test_directory_layout_information_dispatch(self):

        app = self.create_application()

        environment = SimpleNamespace(

            location=EnvironmentLocation.directory(
                r"C:\Projects"
            )
        )

        app.environment_manager.active_environment = (
            environment
        )

        app.print_directory_information = Mock()

        app.print_drive_hub_information = Mock()

        app.print_layout_information()

        app.print_directory_information.assert_called_once_with(
            environment
        )

        app.print_drive_hub_information.assert_not_called()


    def test_drive_hub_layout_information_dispatch(self):

        app = self.create_application()

        environment = SimpleNamespace(

            location=EnvironmentLocation.drive_hub()
        )

        app.environment_manager.active_environment = (
            environment
        )

        app.print_directory_information = Mock()

        app.print_drive_hub_information = Mock()

        app.print_layout_information()

        app.print_drive_hub_information.assert_called_once_with(
            environment
        )

        app.print_directory_information.assert_not_called()


    def test_layout_information_without_environment(self):

        app = self.create_application()

        app.environment_manager.active_environment = None

        app.print_directory_information = Mock()

        app.print_drive_hub_information = Mock()

        app.print_layout_information()

        app.print_directory_information.assert_not_called()

        app.print_drive_hub_information.assert_not_called()


    def test_layout_information_without_manager(self):

        app = self.create_application()

        app.environment_manager = None

        app.print_directory_information = Mock()

        app.print_drive_hub_information = Mock()

        app.print_layout_information()

        app.print_directory_information.assert_not_called()

        app.print_drive_hub_information.assert_not_called()


class ApplicationNavigationTests(unittest.TestCase):

    def setUp(self):

        self.previous_path = r"C:\Projects"

        self.destination_path = r"C:\Projects\Example"

        self.previous_location = EnvironmentLocation.directory(
            self.previous_path
        )

        self.destination_location = EnvironmentLocation.directory(
            self.destination_path
        )

        self.previous_environment = SimpleNamespace(

            location=self.previous_location,

            layout=object(),

            renderer=Mock(),

            snapshot=Mock()
        )

        self.destination_environment = SimpleNamespace(

            location=self.destination_location,

            layout=object(),

            renderer=Mock(),

            snapshot=Mock()
        )

        self.manager = Mock()

        self.manager.active_environment = (
            self.previous_environment
        )

        self.manager.active_location = (
            self.previous_location
        )

        self.controller = Mock()

        self.event = object()

        self.app = SimpleNamespace(

            environment_manager=self.manager,

            transition_controller=self.controller,

            navigation_controller=Mock(),

            gateway_crossing_monitor=Mock(),

            layout=self.previous_environment.layout,

            environment_renderer=self.previous_environment.renderer,

            synchronise_environment=Mock(),

            update_window_title=Mock(),

            log_transition_result=Mock(),

            log_filesystem_warnings=Mock(),

            logger=Mock()
        )

        self.configure_transition(

            successful=True,

            destination_committed=True
        )


    def configure_transition(
        self,
        successful=False,
        rejected=False,
        recovery_failed=False,
        destination_committed=False
    ):

        active_location = self.previous_location

        if destination_committed:

            active_location = self.destination_location

        error_message = None

        if not successful:

            error_message = "Transition failed."

        result = EnvironmentTransitionResult(

            successful=successful,

            rejected=rejected,

            recovery_failed=recovery_failed,

            destination_committed=destination_committed,

            previous_location=self.previous_location,

            destination_location=self.destination_location,

            active_location=active_location,

            error_message=error_message
        )

        def perform_transition(event):

            # The environment changes during the
            # transition, not during test configuration.

            if destination_committed:

                self.manager.active_environment = (
                    self.destination_environment
                )

                self.manager.active_location = (
                    self.destination_location
                )

            return result

        self.controller.transition.side_effect = (
            perform_transition
        )

        return result


    def configure_hub_to_directory(self):

        self.previous_location = (
            EnvironmentLocation.drive_hub()
        )

        self.destination_location = (
            EnvironmentLocation.directory("C:\\")
        )

        self.previous_environment.location = (
            self.previous_location
        )

        self.destination_environment.location = (
            self.destination_location
        )

        self.manager.active_environment = (
            self.previous_environment
        )

        self.manager.active_location = (
            self.previous_location
        )


    def configure_directory_to_hub(self):

        self.previous_location = (
            EnvironmentLocation.directory("C:\\")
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

        self.manager.active_environment = (
            self.previous_environment
        )

        self.manager.active_location = (
            self.previous_location
        )



    def test_drive_hub_to_directory_transition(self):

        self.configure_hub_to_directory()

        expected = self.configure_transition(

            successful=True,

            destination_committed=True
        )

        result = self.handle_crossing()

        self.assertIs(

            result,

            expected
        )

        self.assertEqual(

            result.previous_location,

            EnvironmentLocation.drive_hub()
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.directory("C:\\")
        )

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )

        self.app.update_window_title.assert_called_once()

        self.app.log_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )

        self.app.log_transition_result.assert_called_once_with(
            result
        )


    def test_directory_to_drive_hub_transition(self):

        self.configure_directory_to_hub()

        expected = self.configure_transition(

            successful=True,

            destination_committed=True
        )

        result = self.handle_crossing()

        self.assertIs(

            result,

            expected
        )

        self.assertEqual(

            result.previous_location,

            EnvironmentLocation.directory("C:\\")
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )

        self.app.update_window_title.assert_called_once()

        self.app.log_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )

        self.app.log_transition_result.assert_called_once_with(
            result
        )


    def test_failed_directory_transition_preserves_hub(self):

        self.configure_hub_to_directory()

        self.configure_transition()

        result = self.handle_crossing()

        self.assertTrue(
            result.failed
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )

        self.app.synchronise_environment.assert_called_once_with(
            self.previous_environment
        )

        self.app.update_window_title.assert_not_called()

        self.app.log_filesystem_warnings.assert_not_called()

        self.app.log_transition_result.assert_called_once_with(
            result
        )


    def test_failed_hub_transition_preserves_directory(self):

        self.configure_directory_to_hub()

        self.configure_transition()

        result = self.handle_crossing()

        self.assertTrue(
            result.failed
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.directory("C:\\")
        )

        self.app.synchronise_environment.assert_called_once_with(
            self.previous_environment
        )

        self.app.update_window_title.assert_not_called()

        self.app.log_filesystem_warnings.assert_not_called()

        self.app.log_transition_result.assert_called_once_with(
            result
        )


    def test_committed_failure_retains_drive_hub(self):

        self.configure_directory_to_hub()

        self.configure_transition(

            recovery_failed=True,

            destination_committed=True
        )

        result = self.handle_crossing()

        self.assertTrue(
            result.failed
        )

        self.assertTrue(
            result.recovery_failed
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.drive_hub()
        )

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )

        self.app.update_window_title.assert_called_once()

        self.app.log_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )

        self.app.gateway_crossing_monitor.enable.assert_not_called()


    def test_committed_failure_retains_directory(self):

        self.configure_hub_to_directory()

        self.configure_transition(

            recovery_failed=True,

            destination_committed=True
        )

        result = self.handle_crossing()

        self.assertTrue(
            result.failed
        )

        self.assertTrue(
            result.recovery_failed
        )

        self.assertTrue(
            result.destination_committed
        )

        self.assertEqual(

            result.active_location,

            EnvironmentLocation.directory("C:\\")
        )

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )

        self.app.update_window_title.assert_called_once()

        self.app.log_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )

        self.app.gateway_crossing_monitor.enable.assert_not_called()


    def test_recovery_without_active_environment(self):

        self.configure_directory_to_hub()

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.previous_location,

            destination_location=self.destination_location,

            active_location=None,

            recovery_failed=True,

            error_message="Environment restoration failed."
        )

        def perform_transition(event):

            self.manager.active_environment = None

            self.manager.active_location = None

            return result

        self.controller.transition.side_effect = (
            perform_transition
        )

        actual = self.handle_crossing()

        self.assertIs(

            actual,

            result
        )

        self.app.synchronise_environment.assert_called_once_with(
            None
        )

        self.app.update_window_title.assert_called_once()

        self.app.log_filesystem_warnings.assert_not_called()

        self.app.log_transition_result.assert_called_once_with(
            result
        )

        self.app.gateway_crossing_monitor.enable.assert_not_called()


    def handle_crossing(self):

        return FileExplorerApp.handle_gateway_crossing(
            self.app,
            self.event
        )


    def test_crossing_delegated_to_controller(self):

        self.handle_crossing()

        self.controller.transition.assert_called_once_with(
            self.event
        )


    def test_crossing_returns_result(self):

        expected = self.configure_transition(
            successful=True,
            destination_committed=True
        )

        result = self.handle_crossing()

        self.assertIs(
            result,
            expected
        )


    def test_successful_transition_synchronises_environment(self):

        self.handle_crossing()

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )


    def test_successful_transition_updates_title(self):

        self.handle_crossing()

        self.app.update_window_title.assert_called_once()


    def test_successful_transition_logs_warnings(self):

        self.handle_crossing()

        self.app.log_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )


    def test_successful_transition_logs_result(self):

        result = self.handle_crossing()

        self.app.log_transition_result.assert_called_once_with(
            result
        )


    def test_failed_transition_synchronises_previous_environment(self):

        self.configure_transition()

        self.handle_crossing()

        self.app.synchronise_environment.assert_called_once_with(
            self.previous_environment
        )


    def test_failed_transition_preserves_title(self):

        self.configure_transition()

        self.handle_crossing()

        self.app.update_window_title.assert_not_called()


    def test_failed_transition_does_not_log_destination_warnings(self):

        self.configure_transition()

        self.handle_crossing()

        self.app.log_filesystem_warnings.assert_not_called()


    def test_failed_transition_logs_result(self):

        self.configure_transition()

        result = self.handle_crossing()

        self.app.log_transition_result.assert_called_once_with(
            result
        )


    def test_rejected_transition_does_not_synchronise_environment(self):

        self.configure_transition(
            rejected=True
        )

        self.handle_crossing()

        self.app.synchronise_environment.assert_not_called()


    def test_rejected_transition_preserves_title(self):

        self.configure_transition(
            rejected=True
        )

        self.handle_crossing()

        self.app.update_window_title.assert_not_called()


    def test_rejected_transition_logs_warning(self):

        self.configure_transition(
            rejected=True
        )

        self.handle_crossing()

        self.app.logger.warning.assert_called_once()


    def test_committed_failure_synchronises_destination(self):

        self.configure_transition(
            recovery_failed=True,
            destination_committed=True
        )

        self.handle_crossing()

        self.app.synchronise_environment.assert_called_once_with(
            self.destination_environment
        )

        self.app.update_window_title.assert_called_once()


    def test_committed_failure_logs_active_environment_warnings(self):

        self.configure_transition(
            recovery_failed=True,
            destination_committed=True
        )

        self.handle_crossing()

        self.app.log_filesystem_warnings.assert_called_once_with(
            self.destination_environment.snapshot
        )


    def test_transition_does_not_reposition_camera(self):

        self.handle_crossing()

        self.app.navigation_controller.reposition.assert_not_called()

        self.app.navigation_controller.reset_camera.assert_not_called()

        self.app.navigation_controller.set_reset_position.assert_not_called()


    def test_transition_does_not_control_monitor(self):

        self.handle_crossing()

        self.app.gateway_crossing_monitor.enable.assert_not_called()

        self.app.gateway_crossing_monitor.disable.assert_not_called()

        self.app.gateway_crossing_monitor.reset.assert_not_called()


    def test_recovery_failure_does_not_enable_monitor(self):

        self.configure_transition(
            recovery_failed=True
        )

        self.handle_crossing()

        self.app.gateway_crossing_monitor.enable.assert_not_called()


    def test_crossing_without_controller(self):

        self.app.transition_controller = None

        result = self.handle_crossing()

        self.assertIsNone(
            result
        )

        self.controller.transition.assert_not_called()


class ApplicationLoggingTests(unittest.TestCase):

    def setUp(self):

        self.app = SimpleNamespace(

            logger=Mock(),

            format_location=FileExplorerApp.format_location
        )

        self.previous_location = EnvironmentLocation.directory(
            r"C:\Projects"
        )

        self.destination_location = EnvironmentLocation.directory(
            r"C:\Projects\Example"
        )

        self.missing_location = EnvironmentLocation.directory(
            r"C:\Missing"
        )

        self.hub_location = EnvironmentLocation.drive_hub()


    def test_successful_transition_logging(self):

        result = EnvironmentTransitionResult(

            successful=True,

            previous_location=self.previous_location,

            destination_location=self.destination_location,

            active_location=self.destination_location,

            destination_committed=True
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.info.assert_called_once_with(

            "Environment transition: '%s' -> '%s'",

            r"C:\Projects",

            r"C:\Projects\Example"
        )

        self.app.logger.error.assert_not_called()


    def test_fallback_arrival_logging(self):

        result = SimpleNamespace(

            successful=True,

            previous_location=self.previous_location,

            destination_location=self.destination_location,

            active_location=self.destination_location,

            used_fallback_arrival=True
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.warning.assert_called_once_with(

            "Fallback arrival used for '%s'.",

            r"C:\Projects\Example"
        )


    def test_failed_transition_logging(self):

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.previous_location,

            destination_location=self.missing_location,

            active_location=self.previous_location,

            error_message="Directory not found."
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.error.assert_called_once_with(

            "Environment transition to '%s' failed: %s",

            r"C:\Missing",

            "Directory not found."
        )

        self.app.logger.info.assert_called_once_with(

            "Active environment: %s",

            r"C:\Projects"
        )

        self.app.logger.critical.assert_not_called()


    def test_recovery_failure_logging(self):

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.previous_location,

            destination_location=self.missing_location,

            active_location=self.previous_location,

            recovery_failed=True,

            error_message="Transition failed.",

            recovery_errors=(

                "Camera restoration failed.",
            )
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.assertEqual(

            self.app.logger.error.call_count,

            2
        )

        self.app.logger.error.assert_any_call(

            "Recovery error: %s",

            "Camera restoration failed."
        )

        self.app.logger.critical.assert_called_once_with(

            "Environment navigation requires recovery. "
            "Further environment transitions are disabled."
        )


    def test_filesystem_warning_logging(self):

        warning = SimpleNamespace(
            path=r"C:\Projects\Example",
            operation="stat",
            message="Access denied."
        )

        snapshot = SimpleNamespace(
            warnings=(warning,)
        )

        FileExplorerApp.log_filesystem_warnings(
            self.app,
            snapshot
        )

        self.app.logger.warning.assert_called_once_with(
            "Filesystem warning: '%s' - %s - %s",
            warning.path,
            warning.operation,
            warning.message
        )


    def test_no_filesystem_warnings(self):

        snapshot = SimpleNamespace(
            warnings=()
        )

        FileExplorerApp.log_filesystem_warnings(
            self.app,
            snapshot
        )

        self.app.logger.warning.assert_not_called()


    def test_format_directory_location(self):

        result = FileExplorerApp.format_location(
            self.previous_location
        )

        self.assertEqual(

            result,

            r"C:\Projects"
        )


    def test_format_drive_hub_location(self):

        result = FileExplorerApp.format_location(
            self.hub_location
        )

        self.assertEqual(

            result,

            "Drive Hub"
        )


    def test_format_missing_location(self):

        result = FileExplorerApp.format_location(
            None
        )

        self.assertEqual(

            result,

            "None"
        )


    def test_drive_hub_to_directory_logging(self):

        root_location = EnvironmentLocation.directory(
            "C:\\"
        )

        result = EnvironmentTransitionResult(

            successful=True,

            previous_location=self.hub_location,

            destination_location=root_location,

            active_location=root_location,

            destination_committed=True
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.info.assert_called_once_with(

            "Environment transition: '%s' -> '%s'",

            "Drive Hub",

            "C:\\"
        )

        self.app.logger.error.assert_not_called()


    def test_directory_to_drive_hub_logging(self):

        root_location = EnvironmentLocation.directory(
            "C:\\"
        )

        result = EnvironmentTransitionResult(

            successful=True,

            previous_location=root_location,

            destination_location=self.hub_location,

            active_location=self.hub_location,

            destination_committed=True
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.info.assert_called_once_with(

            "Environment transition: '%s' -> '%s'",

            "C:\\",

            "Drive Hub"
        )

        self.app.logger.error.assert_not_called()


    def test_failed_drive_hub_transition_logging(self):

        root_location = EnvironmentLocation.directory(
            "C:\\"
        )

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=root_location,

            destination_location=self.hub_location,

            active_location=root_location,

            error_message="Drive enumeration failed."
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.error.assert_called_once_with(

            "Environment transition to '%s' failed: %s",

            "Drive Hub",

            "Drive enumeration failed."
        )

        self.app.logger.info.assert_called_once_with(

            "Active environment: %s",

            "C:\\"
        )


    def test_committed_failure_logging(self):

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.previous_location,

            destination_location=self.destination_location,

            active_location=self.destination_location,

            destination_committed=True,

            recovery_failed=True,

            error_message="Finalisation failed."
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.warning.assert_called_once_with(

            "The destination environment remains active "
            "following the transition failure."
        )

        self.app.logger.critical.assert_called_once()


    def test_failure_without_active_environment_logging(self):

        result = EnvironmentTransitionResult(

            successful=False,

            previous_location=self.previous_location,

            destination_location=self.destination_location,

            active_location=None,

            recovery_failed=True,

            error_message="Environment restoration failed."
        )

        FileExplorerApp.log_transition_result(

            self.app,

            result
        )

        self.app.logger.info.assert_called_once_with(

            "Active environment: %s",

            "None"
        )

        self.app.logger.critical.assert_called_once()


class ApplicationCommandLineTests(unittest.TestCase):

    def test_explicit_directory(self):

        with patch(
            "sys.argv",
            ["app.py", r"C:\Projects"]
        ):

            with patch(
                "app.FileExplorerApp"
            ) as factory:

                with patch(
                    "app.logging.basicConfig"
                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=r"C:\Projects",

            include_drive_details=True,

            file_rendering_mode=FileRenderingMode.INDIVIDUAL,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        factory.return_value.run.assert_called_once()

        factory.return_value.destroy.assert_called_once()

        self.assertEqual(
            result,
            0
        )


    def test_default_drive_hub(self):

        with patch(

            "sys.argv",

            ["app.py"]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=None,

            include_drive_details=True,

            file_rendering_mode=FileRenderingMode.INDIVIDUAL,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        factory.return_value.run.assert_called_once()

        factory.return_value.destroy.assert_called_once()

        self.assertEqual(

            result,

            0
        )


    def test_initialisation_failure(self):

        with patch(
            "sys.argv",
            ["app.py", r"C:\Missing"]
        ):

            with patch(
                "app.FileExplorerApp",
                side_effect=ValueError(
                    "Invalid directory."
                )
            ):

                with patch(
                    "app.logging.basicConfig"
                ):

                    with patch(
                        "app.logging.getLogger"
                    ):

                        from app import main

                        result = main()

        self.assertEqual(
            result,
            1
        )


    def test_cleanup_after_run_failure(self):

        with patch(
            "sys.argv",
            ["app.py"]
        ):

            with patch(
                "app.FileExplorerApp"
            ) as factory:

                factory.return_value.run.side_effect = (
                    RuntimeError("Application failed.")
                )

                with patch(
                    "app.logging.basicConfig"
                ):

                    from app import main

                    with self.assertRaises(RuntimeError):

                        main()

        factory.return_value.destroy.assert_called_once()


    def test_drive_hub_without_details(self):

        with patch(

            "sys.argv",

            ["app.py", "--no-details"]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=None,

            include_drive_details=False,

            file_rendering_mode=FileRenderingMode.INDIVIDUAL,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        factory.return_value.run.assert_called_once()

        factory.return_value.destroy.assert_called_once()

        self.assertEqual(

            result,

            0
        )


    def test_explicit_directory_without_drive_details(self):

        with patch(

            "sys.argv",

            [
                "app.py",
                r"C:\Projects",
                "--no-details"
            ]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=r"C:\Projects",

            include_drive_details=False,

            file_rendering_mode=FileRenderingMode.INDIVIDUAL,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        self.assertEqual(

            result,

            0
        )


    def test_batched_drive_hub(self):

        with patch(

            "sys.argv",

            ["app.py", "--batched"]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=None,

            include_drive_details=True,

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        factory.return_value.run.assert_called_once()

        factory.return_value.destroy.assert_called_once()

        self.assertEqual(
            result,
            0
        )


    def test_batched_explicit_directory(self):

        with patch(

            "sys.argv",

            [
                "app.py",
                r"C:\Projects",
                "--batched"
            ]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=r"C:\Projects",

            include_drive_details=True,

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        factory.return_value.run.assert_called_once()

        factory.return_value.destroy.assert_called_once()

        self.assertEqual(
            result,
            0
        )


    def test_batched_drive_hub_without_details(self):

        with patch(

            "sys.argv",

            [
                "app.py",
                "--batched",
                "--no-details"
            ]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=None,

            include_drive_details=False,

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        factory.return_value.run.assert_called_once()

        factory.return_value.destroy.assert_called_once()

        self.assertEqual(
            result,
            0
        )


    def test_current_directory_argument(self):

        with patch(

            "sys.argv",

            ["app.py", "."]

        ):

            with patch(

                "app.FileExplorerApp"

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    from app import main

                    result = main()

        factory.assert_called_once_with(

            initial_directory=".",

            include_drive_details=True,

            file_rendering_mode=FileRenderingMode.INDIVIDUAL,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )

        self.assertEqual(

            result,

            0
        )


    def test_drive_enumeration_initialisation_failure(self):

        from filesystem.drive_enumeration_error import (
            DriveEnumerationError
        )

        exception = DriveEnumerationError(

            original_exception=OSError(
                "Drive enumeration failed."
            )
        )

        with patch(

            "sys.argv",

            ["app.py"]

        ):

            with patch(

                "app.FileExplorerApp",

                side_effect=exception

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    with patch(

                        "app.logging.getLogger"

                    ) as logger_factory:

                        from app import main

                        result = main()

        self.assertEqual(

            result,

            1
        )

        factory.return_value.run.assert_not_called()

        logger_factory.return_value.error.assert_called_once()


    def test_os_initialisation_failure(self):

        with patch(

            "sys.argv",

            ["app.py"]

        ):

            with patch(

                "app.FileExplorerApp",

                side_effect=OSError(
                    "Unable to initialise filesystem."
                )

            ) as factory:

                with patch(

                    "app.logging.basicConfig"

                ):

                    with patch(

                        "app.logging.getLogger"

                    ) as logger_factory:

                        from app import main

                        result = main()

        self.assertEqual(

            result,

            1
        )

        factory.return_value.run.assert_not_called()

        logger_factory.return_value.error.assert_called_once()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )