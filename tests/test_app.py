import unittest

from unittest.mock import patch
from unittest.mock import Mock
from panda3d.core import NodePath

from app import FileExplorerApp
from app import main

from base_explorer_app import BaseExplorerApp

from environment.directory_environment_factory import (
    DirectoryEnvironmentFactory
)

from rendering.environment_renderer import EnvironmentRenderer

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)




class FileExplorerAppConfigurationTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "application_test_root"
        )

        self.initialisation_patch = patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        )

        self.base_initialisation = (
            self.initialisation_patch.start()
        )

        self.addCleanup(
            self.initialisation_patch.stop
        )

        self.addCleanup(
            self.root.removeNode
        )


    def create_app(
        self,
        **configuration
    ):

        app = FileExplorerApp(
            **configuration
        )

        return app


    def configure_layout_engine(
        self,
        app
    ):

        app.layout_engine = (
            BaseExplorerApp.create_layout_engine(
                None
            )
        )


    def test_default_file_rendering_mode(self):

        app = self.create_app()

        self.assertEqual(

            app.file_rendering_mode,

            FileRenderingMode.INDIVIDUAL
        )


    def test_default_gateway_rendering_mode(self):

        app = self.create_app()

        self.assertEqual(

            app.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )


    def test_explicit_individual_gateway_rendering_mode(self):

        app = self.create_app(

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            )
        )

        self.assertEqual(

            app.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )


    def test_batched_gateway_rendering_mode(self):

        app = self.create_app(

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )

        self.assertEqual(

            app.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.BATCHED
        )


    def test_invalid_gateway_rendering_mode(self):

        values = (

            None,

            True,

            False,

            0,

            1,

            "individual",

            "batched",

            FileRenderingMode.BATCHED
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Invalid gateway structure rendering mode."
                ):

                    self.create_app(
                        gateway_structure_rendering_mode=value
                    )

        self.base_initialisation.assert_not_called()


    def test_invalid_file_rendering_mode(self):

        with self.assertRaisesRegex(

            ValueError,

            "Invalid file rendering mode."
        ):

            self.create_app(
                file_rendering_mode="batched"
            )

        self.base_initialisation.assert_not_called()


    def test_existing_positional_arguments_preserved(self):

        app = FileExplorerApp(

            r"C:\Projects",

            False,

            FileRenderingMode.BATCHED
        )

        self.assertEqual(
            app.initial_directory,
            r"C:\Projects"
        )

        self.assertFalse(
            app.include_drive_details
        )

        self.assertEqual(

            app.file_rendering_mode,

            FileRenderingMode.BATCHED
        )

        self.assertEqual(

            app.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )


    def test_dynamic_metadata_disabled_by_default(self):

        app = self.create_app()

        self.assertFalse(
            app.enable_dynamic_metadata
        )

        self.assertFalse(
            app.uses_dynamic_file_metadata
        )


    def test_dynamic_metadata_with_batched_rendering(self):

        app = self.create_app(

            file_rendering_mode=FileRenderingMode.BATCHED,

            enable_dynamic_metadata=True
        )

        self.assertTrue(
            app.uses_dynamic_file_metadata
        )


    def test_dynamic_metadata_requires_batched_rendering(self):

        with self.assertRaisesRegex(

            ValueError,

            "Dynamic file metadata requires batched file rendering."
        ):

            self.create_app(

                file_rendering_mode=FileRenderingMode.INDIVIDUAL,

                enable_dynamic_metadata=True
            )

        self.base_initialisation.assert_not_called()


    def test_invalid_dynamic_metadata_configuration(self):

        values = (

            None,

            0,

            1,

            "true",

            "false",

            "dynamic",

            FileRenderingMode.BATCHED
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Enable dynamic metadata must be a boolean."
                ):

                    self.create_app(

                        file_rendering_mode=FileRenderingMode.BATCHED,

                        enable_dynamic_metadata=value
                    )

        self.base_initialisation.assert_not_called()


    def test_initial_file_metadata_task_state(self):

        app = self.create_app()

        self.assertFalse(
            app.file_metadata_task_registered
        )

        self.assertEqual(

            app.file_metadata_task_name,

            "file_metadata_update"
        )


    def test_metadata_configuration_before_initialisation(self):

        def initialise(app):

            self.assertTrue(
                app.uses_dynamic_file_metadata
            )

            self.assertFalse(
                app.file_metadata_task_registered
            )

            self.assertEqual(

                app.file_metadata_task_name,

                "file_metadata_update"
            )

        with patch.object(

            BaseExplorerApp,

            "__init__",

            new=initialise
        ):

            self.create_app(

                file_rendering_mode=FileRenderingMode.BATCHED,

                enable_dynamic_metadata=True
            )


    def test_existing_five_positional_arguments_preserved(self):

        app = FileExplorerApp(

            r"C:\Projects",

            False,

            FileRenderingMode.BATCHED,

            GatewayStructureRenderingMode.BATCHED,

            GatewaySignageRenderingMode.DYNAMIC
        )

        self.assertFalse(
            app.enable_dynamic_metadata
        )

        self.assertTrue(
            app.uses_dynamic_gateway_signage
        )


    def test_directory_factory_dynamic_metadata(self):

        app = self.create_app(

            file_rendering_mode=FileRenderingMode.BATCHED,

            enable_dynamic_metadata=True
        )

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        renderer = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertTrue(
                renderer.uses_dynamic_file_metadata
            )

            self.assertFalse(
                renderer.include_metadata_textures
            )

            self.assertIsNone(
                renderer.file_metadata_manager
            )

        finally:

            renderer.destroy()


    def test_directory_factory_preserves_dynamic_metadata(self):

        app = self.create_app(

            file_rendering_mode=FileRenderingMode.BATCHED,

            enable_dynamic_metadata=True
        )

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        first = factory.renderer_factory(
            parent=self.root
        )

        second = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertIsNot(
                first,
                second
            )

            self.assertTrue(
                first.uses_dynamic_file_metadata
            )

            self.assertTrue(
                second.uses_dynamic_file_metadata
            )

        finally:

            try:

                first.destroy()

            finally:

                second.destroy()


    def test_directory_factory_all_metadata_combinations(self):

        for file_mode in FileRenderingMode:

            for gateway_mode in GatewayStructureRenderingMode:

                for signage_mode in GatewaySignageRenderingMode:

                    for dynamic_metadata in (False, True):

                        if (

                            dynamic_metadata

                            and file_mode != FileRenderingMode.BATCHED
                        ):

                            continue

                        with self.subTest(

                            file_mode=file_mode,

                            gateway_mode=gateway_mode,

                            signage_mode=signage_mode,

                            dynamic_metadata=dynamic_metadata
                        ):

                            app = self.create_app(

                                file_rendering_mode=file_mode,

                                gateway_structure_rendering_mode=(
                                    gateway_mode
                                ),

                                gateway_signage_rendering_mode=(
                                    signage_mode
                                ),

                                enable_dynamic_metadata=(
                                    dynamic_metadata
                                )
                            )

                            self.configure_layout_engine(
                                app
                            )

                            factory = app.create_directory_factory()

                            renderer = factory.renderer_factory(
                                parent=self.root
                            )

                            try:

                                self.assertEqual(

                                    renderer.file_rendering_mode,

                                    file_mode
                                )

                                self.assertEqual(

                                    renderer.gateway_structure_rendering_mode,

                                    gateway_mode
                                )

                                self.assertEqual(

                                    renderer.gateway_signage_rendering_mode,

                                    signage_mode
                                )

                                self.assertEqual(

                                    renderer.uses_dynamic_file_metadata,

                                    dynamic_metadata
                                )

                                self.assertEqual(

                                    renderer.include_metadata_textures,

                                    file_mode == FileRenderingMode.INDIVIDUAL
                                )

                            finally:

                                renderer.destroy()


    def test_rendering_configuration_available_before_initialisation(self):

        def initialise(app):

            self.assertEqual(

                app.file_rendering_mode,

                FileRenderingMode.BATCHED
            )

            self.assertEqual(

                app.gateway_structure_rendering_mode,

                GatewayStructureRenderingMode.BATCHED
            )

        with patch.object(

            BaseExplorerApp,

            "__init__",

            new=initialise
        ):

            app = self.create_app(

                file_rendering_mode=FileRenderingMode.BATCHED,

                gateway_structure_rendering_mode=(
                    GatewayStructureRenderingMode.BATCHED
                )
            )

        self.assertEqual(

            app.file_rendering_mode,

            FileRenderingMode.BATCHED
        )

        self.assertEqual(

            app.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.BATCHED
        )


    def test_independent_rendering_configurations(self):

        first = self.create_app()

        second = self.create_app(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )

        self.assertEqual(

            first.file_rendering_mode,

            FileRenderingMode.INDIVIDUAL
        )

        self.assertEqual(

            first.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )

        self.assertEqual(

            second.file_rendering_mode,

            FileRenderingMode.BATCHED
        )

        self.assertEqual(

            second.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.BATCHED
        )


    def test_directory_factory_type(self):

        app = self.create_app()

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        self.assertIsInstance(

            factory,

            DirectoryEnvironmentFactory
        )


    def test_directory_factory_default_rendering_modes(self):

        app = self.create_app()

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        renderer = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertIsInstance(
                renderer,
                EnvironmentRenderer
            )

            self.assertEqual(

                renderer.file_rendering_mode,

                FileRenderingMode.INDIVIDUAL
            )

            self.assertEqual(

                renderer.gateway_structure_rendering_mode,

                GatewayStructureRenderingMode.INDIVIDUAL
            )

            self.assertTrue(
                renderer.include_metadata_textures
            )

        finally:

            renderer.destroy()


    def test_directory_factory_all_rendering_combinations(self):

        for file_mode in FileRenderingMode:

            for gateway_mode in GatewayStructureRenderingMode:

                for signage_mode in GatewaySignageRenderingMode:

                    with self.subTest(

                        file_mode=file_mode,

                        gateway_mode=gateway_mode,

                        signage_mode=signage_mode
                    ):

                        app = self.create_app(

                            file_rendering_mode=file_mode,

                            gateway_structure_rendering_mode=(
                                gateway_mode
                            ),

                            gateway_signage_rendering_mode=(
                                signage_mode
                            )
                        )

                        self.configure_layout_engine(
                            app
                        )

                        factory = app.create_directory_factory()

                        renderer = factory.renderer_factory(
                            parent=self.root
                        )

                        try:

                            self.assertEqual(

                                renderer.file_rendering_mode,

                                file_mode
                            )

                            self.assertEqual(

                                renderer.gateway_structure_rendering_mode,

                                gateway_mode
                            )

                            self.assertEqual(

                                renderer.gateway_signage_rendering_mode,

                                signage_mode
                            )

                            self.assertEqual(

                                renderer.include_metadata_textures,

                                file_mode == (
                                    FileRenderingMode.INDIVIDUAL
                                )
                            )

                        finally:

                            renderer.destroy()


    def test_directory_factory_preserves_configuration(self):

        app = self.create_app(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        first = factory.renderer_factory(
            parent=self.root
        )

        second = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertIsNot(
                first,
                second
            )

            for renderer in (first, second):

                self.assertEqual(

                    renderer.file_rendering_mode,

                    FileRenderingMode.BATCHED
                )

                self.assertEqual(

                    renderer.gateway_structure_rendering_mode,

                    GatewayStructureRenderingMode.BATCHED
                )

        finally:

            try:

                first.destroy()

            finally:

                second.destroy()


    def test_default_gateway_signage_rendering_mode(self):

        app = self.create_app()

        self.assertEqual(

            app.gateway_signage_rendering_mode,

            GatewaySignageRenderingMode.EAGER
        )

        self.assertFalse(
            app.uses_dynamic_gateway_signage
        )


    def test_explicit_eager_gateway_signage(self):

        app = self.create_app(

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            )
        )

        self.assertFalse(
            app.uses_dynamic_gateway_signage
        )


    def test_dynamic_gateway_signage(self):

        app = self.create_app(

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )

        self.assertTrue(
            app.uses_dynamic_gateway_signage
        )


    def test_invalid_gateway_signage_rendering_mode(self):

        values = (

            None,

            True,

            False,

            0,

            1,

            "eager",

            "dynamic",

            FileRenderingMode.BATCHED,

            GatewayStructureRenderingMode.BATCHED
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Invalid gateway signage rendering mode."
                ):

                    self.create_app(
                        gateway_signage_rendering_mode=value
                    )

        self.base_initialisation.assert_not_called()


    def test_initial_signage_task_state(self):

        app = self.create_app()

        self.assertFalse(
            app.gateway_signage_task_registered
        )

        self.assertEqual(

            app.gateway_signage_task_name,

            "gateway_signage_update"
        )


    def test_signage_configuration_before_initialisation(self):

        def initialise(app):

            self.assertTrue(
                app.uses_dynamic_gateway_signage
            )

            self.assertFalse(
                app.gateway_signage_task_registered
            )

            self.assertEqual(

                app.gateway_signage_task_name,

                "gateway_signage_update"
            )

        with patch.object(

            BaseExplorerApp,

            "__init__",

            new=initialise
        ):

            self.create_app(

                gateway_signage_rendering_mode=(
                    GatewaySignageRenderingMode.DYNAMIC
                )
            )


    def test_existing_four_positional_arguments_preserved(self):

        app = FileExplorerApp(

            r"C:\Projects",

            False,

            FileRenderingMode.BATCHED,

            GatewayStructureRenderingMode.BATCHED
        )

        self.assertEqual(

            app.gateway_signage_rendering_mode,

            GatewaySignageRenderingMode.EAGER
        )

        self.assertEqual(

            app.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.BATCHED
        )


    def test_directory_factory_default_signage_mode(self):

        app = self.create_app()

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        renderer = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertEqual(

                renderer.gateway_signage_rendering_mode,

                GatewaySignageRenderingMode.EAGER
            )

        finally:

            renderer.destroy()


    def test_directory_factory_dynamic_signage_mode(self):

        app = self.create_app(

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        renderer = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertTrue(
                renderer.uses_dynamic_gateway_signage
            )

        finally:

            renderer.destroy()


    def test_directory_factory_preserves_dynamic_signage(self):

        app = self.create_app(

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )

        self.configure_layout_engine(
            app
        )

        factory = app.create_directory_factory()

        first = factory.renderer_factory(
            parent=self.root
        )

        second = factory.renderer_factory(
            parent=self.root
        )

        try:

            self.assertIsNot(
                first,
                second
            )

            self.assertTrue(
                first.uses_dynamic_gateway_signage
            )

            self.assertTrue(
                second.uses_dynamic_gateway_signage
            )

        finally:

            try:

                first.destroy()

            finally:

                second.destroy()


class FileExplorerAppCommandLineTests(unittest.TestCase):

    def execute_main(
        self,
        arguments
    ):

        command_line = [
            "app.py"
        ]

        command_line.extend(
            arguments
        )

        with patch(
            "sys.argv",
            command_line
        ):

            with patch(
                "app.FileExplorerApp"
            ) as application_class:

                with patch(
                    "app.logging.basicConfig"
                ):

                    result = main()

        return result, application_class


    def assert_application_configuration(
        self,
        arguments,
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
    ):

        result, application_class = (
            self.execute_main(
                arguments
            )
        )

        self.assertEqual(
            result,
            0
        )

        application_class.assert_called_once_with(

            initial_directory=initial_directory,

            include_drive_details=include_drive_details,

            file_rendering_mode=file_rendering_mode,

            gateway_structure_rendering_mode=(
                gateway_structure_rendering_mode
            ),

            gateway_signage_rendering_mode=(
                gateway_signage_rendering_mode
            ),

            enable_dynamic_metadata=(
                enable_dynamic_metadata
            )
        )

        application = application_class.return_value

        application.run.assert_called_once_with()

        application.destroy.assert_called_once_with()

        application = application_class.return_value

        application.run.assert_called_once_with()

        application.destroy.assert_called_once_with()


    def test_default_command_line_configuration(self):

        self.assert_application_configuration(
            arguments=[]
        )


    def test_batched_file_argument(self):

        self.assert_application_configuration(

            arguments=[
                "--batched"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED
        )


    def test_batched_gateway_argument(self):

        self.assert_application_configuration(

            arguments=[
                "--batched-gateways"
            ],

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )


    def test_dynamic_metadata_argument(self):

        self.assert_application_configuration(

            arguments=[

                "--batched",

                "--dynamic-metadata"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            enable_dynamic_metadata=True
        )


    def test_dynamic_metadata_requires_batched_argument(self):

        with patch(

            "sys.argv",

            [
                "app.py",
                "--dynamic-metadata"
            ]
        ):

            with patch(
                "app.FileExplorerApp"
            ) as application_class:

                with patch("sys.stderr"):

                    with self.assertRaises(SystemExit) as context:

                        main()

        self.assertEqual(

            context.exception.code,

            2
        )

        application_class.assert_not_called()


    def test_all_four_optimisation_arguments(self):

        self.assert_application_configuration(

            arguments=[

                r"C:\Windows\System32",

                "--batched",

                "--batched-gateways",

                "--dynamic-signage",

                "--dynamic-metadata"
            ],

            initial_directory=r"C:\Windows\System32",

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            ),

            enable_dynamic_metadata=True
        )


    def test_all_four_optimisation_arguments_reversed(self):

        self.assert_application_configuration(

            arguments=[

                "--dynamic-metadata",

                "--dynamic-signage",

                "--batched-gateways",

                "--batched"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            ),

            enable_dynamic_metadata=True
        )


    def test_combined_batching_arguments(self):

        self.assert_application_configuration(

            arguments=[
                "--batched",
                "--batched-gateways"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )


    def test_combined_batching_arguments_reversed(self):

        self.assert_application_configuration(

            arguments=[
                "--batched-gateways",
                "--batched"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )


    def test_initial_directory_argument(self):

        directory = r"C:\Projects"

        self.assert_application_configuration(

            arguments=[
                directory
            ],

            initial_directory=directory
        )


    def test_initial_directory_with_combined_batching(self):

        directory = r"C:\Windows\System32"

        self.assert_application_configuration(

            arguments=[
                directory,
                "--batched",
                "--batched-gateways"
            ],

            initial_directory=directory,

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )


    def test_no_details_with_batched_gateways(self):

        self.assert_application_configuration(

            arguments=[
                "--no-details",
                "--batched-gateways"
            ],

            include_drive_details=False,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            )
        )


    def test_all_command_line_options(self):

        directory = r"C:\Projects"

        self.assert_application_configuration(

            arguments=[
                directory,
                "--no-details",
                "--batched",
                "--batched-gateways",
                "--dynamic-signage"
            ],

            initial_directory=directory,

            include_drive_details=False,

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )


    def test_application_initialisation_failure(self):

        with patch(
            "sys.argv",
            [
                "app.py",
                "--batched-gateways"
            ]
        ):

            with patch(
                "app.FileExplorerApp",
                side_effect=ValueError(
                    "Application initialisation failed."
                )
            ) as application_class:

                with patch(
                    "app.logging.basicConfig"
                ):

                    with self.assertLogs(
                        "app",
                        level="ERROR"
                    ):

                        result = main()

        self.assertEqual(
            result,
            1
        )

        application_class.assert_called_once_with(

            initial_directory=None,

            include_drive_details=True,

            file_rendering_mode=FileRenderingMode.INDIVIDUAL,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.EAGER
            ),

            enable_dynamic_metadata=False
        )


    def test_application_destroyed_after_runtime_failure(self):

        with patch(
            "sys.argv",
            [
                "app.py",
                "--batched",
                "--batched-gateways"
            ]
        ):

            with patch(
                "app.FileExplorerApp"
            ) as application_class:

                application = application_class.return_value

                application.run.side_effect = RuntimeError(
                    "Application runtime failed."
                )

                with patch(
                    "app.logging.basicConfig"
                ):

                    with self.assertRaisesRegex(

                        RuntimeError,

                        "Application runtime failed."
                    ):

                        main()

                application.run.assert_called_once_with()

                application.destroy.assert_called_once_with()


    def test_dynamic_signage_argument(self):

        self.assert_application_configuration(

            arguments=[
                "--dynamic-signage"
            ],

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )


    def test_batched_files_with_dynamic_signage(self):

        self.assert_application_configuration(

            arguments=[
                "--batched",
                "--dynamic-signage"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )


    def test_batched_gateways_with_dynamic_signage(self):

        self.assert_application_configuration(

            arguments=[
                "--batched-gateways",
                "--dynamic-signage"
            ],

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )


    def test_all_optimisation_arguments(self):

        self.assert_application_configuration(

            arguments=[
                "--batched",
                "--batched-gateways",
                "--dynamic-signage"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )


    def test_all_optimisation_arguments_reversed(self):

        self.assert_application_configuration(

            arguments=[
                "--dynamic-signage",
                "--batched-gateways",
                "--batched"
            ],

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            gateway_signage_rendering_mode=(
                GatewaySignageRenderingMode.DYNAMIC
            )
        )


class FileExplorerAppGatewaySignageTests(unittest.TestCase):

    def setUp(self):

        self.initialisation_patch = patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        )

        self.initialisation_patch.start()

        self.addCleanup(
            self.initialisation_patch.stop
        )

        self.root = NodePath(
            "application_signage_test_root"
        )

        self.addCleanup(
            self.root.removeNode
        )

        self.camera = self.root.attachNewNode(
            "test_camera"
        )


    def create_app(
        self,
        signage_mode=GatewaySignageRenderingMode.DYNAMIC
    ):

        app = FileExplorerApp(

            gateway_signage_rendering_mode=(
                signage_mode
            )
        )

        app.application_destroyed = False

        app.taskMgr = Mock()

        app.camera = self.camera

        return app


    def create_environment(
        self,
        is_directory=True,
        is_visible=True
    ):

        environment = Mock()

        environment.location.is_directory = (
            is_directory
        )

        environment.is_visible = (
            is_visible
        )

        environment.is_materialised = True

        return environment


    def configure_active_environment(
        self,
        app,
        environment=None
    ):

        if environment is None:

            environment = self.create_environment()

        manager = Mock()

        manager.destroyed = False

        manager.replacement_in_progress = False

        manager.has_active_environment = True

        manager.active_environment = environment

        manager.pending_environment = None

        manager.previous_environment = None

        app.environment_manager = manager

        return environment


    def create_task(self):

        task = Mock()

        task.cont = "continue"

        task.done = "done"

        return task


    def test_eager_mode_does_not_register_task(self):

        app = self.create_app(

            signage_mode=(
                GatewaySignageRenderingMode.EAGER
            )
        )

        app.register_gateway_signage_task()

        app.taskMgr.add.assert_not_called()

        self.assertFalse(
            app.gateway_signage_task_registered
        )


    def test_dynamic_mode_registers_task(self):

        app = self.create_app()

        app.register_gateway_signage_task()

        app.taskMgr.add.assert_called_once_with(

            app.update_gateway_signage_task,

            app.gateway_signage_task_name,

            sort=50
        )

        self.assertTrue(
            app.gateway_signage_task_registered
        )


    def test_task_registration_is_idempotent(self):

        app = self.create_app()

        app.register_gateway_signage_task()

        app.register_gateway_signage_task()

        app.taskMgr.add.assert_called_once()


    def test_application_events_register_signage_task(self):

        app = self.create_app()

        with patch.object(

            BaseExplorerApp,

            "register_application_events"

        ) as register_events:

            app.register_application_events()

            register_events.assert_called_once_with()

        self.assertTrue(
            app.gateway_signage_task_registered
        )


    def test_unregistered_task_removal_is_noop(self):

        app = self.create_app()

        app.remove_gateway_signage_task()

        app.taskMgr.remove.assert_not_called()


    def test_registered_task_removed(self):

        app = self.create_app()

        app.register_gateway_signage_task()

        app.remove_gateway_signage_task()

        app.taskMgr.remove.assert_called_once_with(
            app.gateway_signage_task_name
        )

        self.assertFalse(
            app.gateway_signage_task_registered
        )


    def test_task_removal_is_idempotent(self):

        app = self.create_app()

        app.register_gateway_signage_task()

        app.remove_gateway_signage_task()

        app.remove_gateway_signage_task()

        app.taskMgr.remove.assert_called_once()


    def test_task_can_be_registered_again(self):

        app = self.create_app()

        app.register_gateway_signage_task()

        app.remove_gateway_signage_task()

        app.register_gateway_signage_task()

        self.assertEqual(
            app.taskMgr.add.call_count,
            2
        )

        self.assertTrue(
            app.gateway_signage_task_registered
        )


    def test_task_registration_failure_allows_cleanup(self):

        app = self.create_app()

        app.taskMgr.add.side_effect = RuntimeError(
            "Simulated task registration failure."
        )

        with self.assertRaises(RuntimeError):

            app.register_gateway_signage_task()

        app.remove_gateway_signage_task()

        app.taskMgr.remove.assert_called_once_with(
            app.gateway_signage_task_name
        )

        self.assertFalse(
            app.gateway_signage_task_registered
        )


    def test_task_removal_failure_preserves_registration_state(self):

        app = self.create_app()

        app.register_gateway_signage_task()

        app.taskMgr.remove.side_effect = RuntimeError(
            "Simulated task removal failure."
        )

        with self.assertRaises(RuntimeError):

            app.remove_gateway_signage_task()

        self.assertTrue(
            app.gateway_signage_task_registered
        )

        app.taskMgr.remove.side_effect = None

        app.remove_gateway_signage_task()

        self.assertFalse(
            app.gateway_signage_task_registered
        )


    def test_active_directory_receives_update(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        update = (
            environment.renderer.update_gateway_signage
        )

        update.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )

        self.assertIs(
            result,
            update.return_value
        )


    def test_eager_application_does_not_update_signage(self):

        app = self.create_app(

            signage_mode=(
                GatewaySignageRenderingMode.EAGER
            )
        )

        environment = self.configure_active_environment(
            app
        )

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_missing_environment_manager(self):

        app = self.create_app()

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )


    def test_destroyed_environment_manager(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        app.environment_manager.destroyed = True

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_no_active_environment(self):

        app = self.create_app()

        self.configure_active_environment(
            app
        )

        app.environment_manager.active_environment = None

        app.environment_manager.has_active_environment = False

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )


    def test_unmaterialised_environment_not_updated(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        environment.is_materialised = False

        app.environment_manager.has_active_environment = False

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_hidden_active_environment_not_updated(self):

        app = self.create_app()

        environment = self.create_environment(
            is_visible=False
        )

        self.configure_active_environment(

            app=app,

            environment=environment
        )

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_drive_hub_not_updated(self):

        app = self.create_app()

        environment = self.create_environment(
            is_directory=False
        )

        self.configure_active_environment(

            app=app,

            environment=environment
        )

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_replacement_suspends_signage_updates(self):

        app = self.create_app()

        active = self.configure_active_environment(
            app
        )

        pending = self.create_environment(
            is_visible=False
        )

        manager = app.environment_manager

        manager.pending_environment = pending

        manager.previous_environment = active

        manager.replacement_in_progress = True

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        active.renderer.update_gateway_signage.assert_not_called()

        pending.renderer.update_gateway_signage.assert_not_called()


    def test_committed_replacement_suspends_updates(self):

        app = self.create_app()

        previous = self.configure_active_environment(
            app
        )

        replacement = self.create_environment()

        manager = app.environment_manager

        previous.is_visible = False

        manager.previous_environment = previous

        manager.pending_environment = replacement

        manager.active_environment = replacement

        manager.replacement_in_progress = True

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        previous.renderer.update_gateway_signage.assert_not_called()

        replacement.renderer.update_gateway_signage.assert_not_called()


    def test_updates_follow_active_environment(self):

        app = self.create_app()

        first = self.configure_active_environment(
            app
        )

        second = self.create_environment()

        app.update_active_gateway_signage(
            current_time=10.0
        )

        app.environment_manager.active_environment = second

        app.update_active_gateway_signage(
            current_time=11.0
        )

        first.renderer.update_gateway_signage.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )

        second.renderer.update_gateway_signage.assert_called_once_with(

            camera=self.camera,

            current_time=11.0
        )


    def test_synchronised_renderer_reference_not_used(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        stale_renderer = Mock()

        app.environment_renderer = stale_renderer

        app.update_active_gateway_signage(
            current_time=10.0
        )

        environment.renderer.update_gateway_signage.assert_called_once()

        stale_renderer.update_gateway_signage.assert_not_called()


    def test_updates_resume_after_replacement(self):

        app = self.create_app()

        previous = self.configure_active_environment(
            app
        )

        replacement = self.create_environment()

        manager = app.environment_manager

        manager.replacement_in_progress = True

        manager.pending_environment = replacement

        manager.previous_environment = previous

        app.update_active_gateway_signage(
            current_time=10.0
        )

        manager.active_environment = replacement

        manager.pending_environment = None

        manager.previous_environment = None

        manager.replacement_in_progress = False

        app.update_active_gateway_signage(
            current_time=11.0
        )

        previous.renderer.update_gateway_signage.assert_not_called()

        replacement.renderer.update_gateway_signage.assert_called_once_with(

            camera=self.camera,

            current_time=11.0
        )


    def test_updates_resume_after_rollback(self):

        app = self.create_app()

        previous = self.configure_active_environment(
            app
        )

        replacement = self.create_environment(
            is_visible=False
        )

        manager = app.environment_manager

        manager.pending_environment = replacement

        manager.previous_environment = previous

        manager.replacement_in_progress = True

        app.update_active_gateway_signage(
            current_time=10.0
        )

        manager.pending_environment = None

        manager.previous_environment = None

        manager.replacement_in_progress = False

        app.update_active_gateway_signage(
            current_time=11.0
        )

        previous.renderer.update_gateway_signage.assert_called_once_with(

            camera=self.camera,

            current_time=11.0
        )

        replacement.renderer.update_gateway_signage.assert_not_called()


    def test_destroyed_application_does_not_update(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        app.application_destroyed = True

        result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_task_uses_monotonic_time(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        task = self.create_task()

        with patch(

            "app.monotonic",

            return_value=123.456

        ) as clock:

            result = app.update_gateway_signage_task(
                task
            )

            clock.assert_called_once_with()

        environment.renderer.update_gateway_signage.assert_called_once_with(

            camera=self.camera,

            current_time=123.456
        )

        self.assertEqual(
            result,
            task.cont
        )


    def test_task_continues_without_active_environment(self):

        app = self.create_app()

        task = self.create_task()

        result = app.update_gateway_signage_task(
            task
        )

        self.assertEqual(
            result,
            task.cont
        )


    def test_task_terminates_after_application_destruction(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        app.application_destroyed = True

        task = self.create_task()

        with patch(
            "app.monotonic"
        ) as clock:

            result = app.update_gateway_signage_task(
                task
            )

            clock.assert_not_called()

        self.assertEqual(
            result,
            task.done
        )

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_task_removed_before_environment_destruction(self):

        app = self.create_app()

        self.configure_active_environment(
            app
        )

        app.register_gateway_signage_task()

        manager = app.environment_manager

        operations = []

        def remove_task(name):

            operations.append(
                "remove_task"
            )

        def destroy_base_resources():

            operations.append(
                "destroy_base_resources"
            )

        def destroy_environment_manager():

            self.assertFalse(
                app.gateway_signage_task_registered
            )

            operations.append(
                "destroy_environment_manager"
            )

        app.taskMgr.remove.side_effect = remove_task

        manager.destroy.side_effect = (
            destroy_environment_manager
        )

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources",

            side_effect=destroy_base_resources
        ):

            app.destroy_application_resources()

        self.assertEqual(

            operations,

            [

                "remove_task",

                "destroy_base_resources",

                "destroy_environment_manager"
            ]
        )

        self.assertIsNone(
            app.environment_manager
        )


    def test_cleanup_after_task_registration_failure(self):

        app = self.create_app()

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.taskMgr.add.side_effect = RuntimeError(
            "Simulated task registration failure."
        )

        with self.assertRaises(RuntimeError):

            app.register_gateway_signage_task()

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources"

        ) as destroy_resources:

            app.destroy_application_resources()

            destroy_resources.assert_called_once_with()

        app.taskMgr.remove.assert_called_once_with(
            app.gateway_signage_task_name
        )

        manager.destroy.assert_called_once_with()

        self.assertFalse(
            app.gateway_signage_task_registered
        )

        self.assertIsNone(
            app.environment_manager
        )


    def test_environment_cleanup_after_task_removal_failure(self):

        app = self.create_app()

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.register_gateway_signage_task()

        app.taskMgr.remove.side_effect = RuntimeError(
            "Simulated task removal failure."
        )

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources"

        ) as destroy_resources:

            with self.assertRaises(RuntimeError):

                app.destroy_application_resources()

            destroy_resources.assert_called_once_with()

        manager.destroy.assert_called_once_with()

        self.assertIsNone(
            app.environment_manager
        )


    def test_environment_cleanup_after_base_cleanup_failure(self):

        app = self.create_app()

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.register_gateway_signage_task()

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources",

            side_effect=RuntimeError(
                "Simulated base cleanup failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                app.destroy_application_resources()

        app.taskMgr.remove.assert_called_once_with(
            app.gateway_signage_task_name
        )

        manager.destroy.assert_called_once_with()

        self.assertFalse(
            app.gateway_signage_task_registered
        )

        self.assertIsNone(
            app.environment_manager
        )


class FileExplorerAppMetadataTaskTests(unittest.TestCase):

    def setUp(self):

        self.initialisation_patch = patch.object(

            BaseExplorerApp,

            "__init__",

            return_value=None
        )

        self.initialisation_patch.start()

        self.addCleanup(
            self.initialisation_patch.stop
        )

        self.root = NodePath(
            "application_metadata_test_root"
        )

        self.addCleanup(
            self.root.removeNode
        )

        self.camera = self.root.attachNewNode(
            "test_camera"
        )


    def create_app(
        self,
        enable_dynamic_metadata=True,
        signage_mode=GatewaySignageRenderingMode.EAGER
    ):

        app = FileExplorerApp(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_signage_rendering_mode=(
                signage_mode
            ),

            enable_dynamic_metadata=(
                enable_dynamic_metadata
            )
        )

        app.application_destroyed = False

        app.taskMgr = Mock()

        app.camera = self.camera

        return app


    def create_environment(
        self,
        is_directory=True,
        is_visible=True
    ):

        environment = Mock()

        environment.location.is_directory = (
            is_directory
        )

        environment.is_visible = (
            is_visible
        )

        environment.is_materialised = True

        return environment


    def configure_active_environment(
        self,
        app,
        environment=None
    ):

        if environment is None:

            environment = self.create_environment()

        manager = Mock()

        manager.destroyed = False

        manager.replacement_in_progress = False

        manager.has_active_environment = True

        manager.active_environment = environment

        manager.pending_environment = None

        manager.previous_environment = None

        app.environment_manager = manager

        return environment


    def create_task(self):

        task = Mock()

        task.cont = "continue"

        task.done = "done"

        return task


    def test_disabled_metadata_does_not_register_task(self):

        app = self.create_app(
            enable_dynamic_metadata=False
        )

        app.register_file_metadata_task()

        app.taskMgr.add.assert_not_called()

        self.assertFalse(
            app.file_metadata_task_registered
        )


    def test_dynamic_metadata_registers_task(self):

        app = self.create_app()

        app.register_file_metadata_task()

        app.taskMgr.add.assert_called_once_with(

            app.update_file_metadata_task,

            "file_metadata_update",

            sort=50
        )

        self.assertTrue(
            app.file_metadata_task_registered
        )


    def test_task_registration_is_idempotent(self):

        app = self.create_app()

        app.register_file_metadata_task()

        app.register_file_metadata_task()

        app.taskMgr.add.assert_called_once()


    def test_application_events_register_metadata_task(self):

        app = self.create_app()

        with patch.object(

            BaseExplorerApp,

            "register_application_events"

        ) as register_events:

            app.register_application_events()

            register_events.assert_called_once_with()

        self.assertTrue(
            app.file_metadata_task_registered
        )

        self.assertFalse(
            app.gateway_signage_task_registered
        )


    def test_both_dynamic_tasks_registered(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        with patch.object(

            BaseExplorerApp,

            "register_application_events"
        ):

            app.register_application_events()

        self.assertTrue(
            app.file_metadata_task_registered
        )

        self.assertTrue(
            app.gateway_signage_task_registered
        )

        self.assertEqual(

            app.taskMgr.add.call_count,

            2
        )

        app.taskMgr.add.assert_any_call(

            app.update_file_metadata_task,

            "file_metadata_update",

            sort=50
        )

        app.taskMgr.add.assert_any_call(

            app.update_gateway_signage_task,

            "gateway_signage_update",

            sort=50
        )


    def test_unregistered_task_removal_is_noop(self):

        app = self.create_app()

        app.remove_file_metadata_task()

        app.taskMgr.remove.assert_not_called()


    def test_registered_task_removed(self):

        app = self.create_app()

        app.register_file_metadata_task()

        app.remove_file_metadata_task()

        app.taskMgr.remove.assert_called_once_with(
            "file_metadata_update"
        )

        self.assertFalse(
            app.file_metadata_task_registered
        )


    def test_task_removal_is_idempotent(self):

        app = self.create_app()

        app.register_file_metadata_task()

        app.remove_file_metadata_task()

        app.remove_file_metadata_task()

        app.taskMgr.remove.assert_called_once()


    def test_task_can_be_registered_again(self):

        app = self.create_app()

        app.register_file_metadata_task()

        app.remove_file_metadata_task()

        app.register_file_metadata_task()

        self.assertEqual(

            app.taskMgr.add.call_count,

            2
        )

        self.assertTrue(
            app.file_metadata_task_registered
        )


    def test_task_registration_failure_allows_cleanup(self):

        app = self.create_app()

        app.taskMgr.add.side_effect = (
            RuntimeError("Task registration failed.")
        )

        with self.assertRaises(RuntimeError):

            app.register_file_metadata_task()

        self.assertTrue(
            app.file_metadata_task_registered
        )

        app.remove_file_metadata_task()

        app.taskMgr.remove.assert_called_once_with(
            "file_metadata_update"
        )

        self.assertFalse(
            app.file_metadata_task_registered
        )


    def test_task_removal_failure_preserves_registration_state(self):

        app = self.create_app()

        app.register_file_metadata_task()

        app.taskMgr.remove.side_effect = (
            RuntimeError("Task removal failed.")
        )

        with self.assertRaises(RuntimeError):

            app.remove_file_metadata_task()

        self.assertTrue(
            app.file_metadata_task_registered
        )

        app.taskMgr.remove.side_effect = None

        app.remove_file_metadata_task()

        self.assertFalse(
            app.file_metadata_task_registered
        )


    def test_active_directory_receives_update(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        update = environment.renderer.update_file_metadata

        selection = app.update_active_file_metadata(
            current_time=10.0
        )

        update.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )

        self.assertIs(

            selection,

            update.return_value
        )


    def test_disabled_application_does_not_update_metadata(self):

        app = self.create_app(
            enable_dynamic_metadata=False
        )

        environment = self.configure_active_environment(
            app
        )

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_missing_environment_manager(self):

        app = self.create_app()

        app.environment_manager = None

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )


    def test_destroyed_environment_manager(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        app.environment_manager.destroyed = True

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_no_active_environment(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        app.environment_manager.has_active_environment = False

        app.environment_manager.active_environment = None

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_unmaterialised_environment_not_updated(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        environment.is_materialised = False

        app.environment_manager.has_active_environment = False

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_hidden_environment_not_updated(self):

        app = self.create_app()

        environment = self.create_environment(
            is_visible=False
        )

        self.configure_active_environment(

            app=app,

            environment=environment
        )

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_drive_hub_not_updated(self):

        app = self.create_app()

        environment = self.create_environment(
            is_directory=False
        )

        self.configure_active_environment(

            app=app,

            environment=environment
        )

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_replacement_suspends_metadata_updates(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        manager.replacement_in_progress = True

        manager.pending_environment = (
            self.create_environment()
        )

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()

        manager.pending_environment.renderer.update_file_metadata.assert_not_called()


    def test_committed_replacement_suspends_updates(self):

        app = self.create_app()

        previous = self.configure_active_environment(
            app
        )

        replacement = self.create_environment()

        manager = app.environment_manager

        manager.previous_environment = previous

        manager.pending_environment = replacement

        manager.active_environment = replacement

        manager.replacement_in_progress = True

        manager.replacement_committed = True

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        previous.renderer.update_file_metadata.assert_not_called()

        replacement.renderer.update_file_metadata.assert_not_called()


    def test_updates_follow_active_environment(self):

        app = self.create_app()

        first = self.configure_active_environment(
            app
        )

        app.update_active_file_metadata(
            current_time=10.0
        )

        second = self.create_environment()

        app.environment_manager.active_environment = second

        app.update_active_file_metadata(
            current_time=11.0
        )

        first.renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )

        second.renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=11.0
        )


    def test_synchronised_renderer_reference_not_used(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        stale_renderer = Mock()

        app.environment_renderer = stale_renderer

        app.update_active_file_metadata(
            current_time=10.0
        )

        stale_renderer.update_file_metadata.assert_not_called()

        environment.renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )


    def test_updates_resume_after_replacement(self):

        app = self.create_app()

        previous = self.configure_active_environment(
            app
        )

        replacement = self.create_environment()

        manager = app.environment_manager

        manager.previous_environment = previous

        manager.pending_environment = replacement

        manager.replacement_in_progress = True

        app.update_active_file_metadata(
            current_time=10.0
        )

        manager.active_environment = replacement

        manager.previous_environment = None

        manager.pending_environment = None

        manager.replacement_in_progress = False

        app.update_active_file_metadata(
            current_time=11.0
        )

        previous.renderer.update_file_metadata.assert_not_called()

        replacement.renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=11.0
        )


    def test_updates_resume_after_rollback(self):

        app = self.create_app()

        previous = self.configure_active_environment(
            app
        )

        replacement = self.create_environment()

        manager = app.environment_manager

        manager.previous_environment = previous

        manager.pending_environment = replacement

        manager.replacement_in_progress = True

        app.update_active_file_metadata(
            current_time=10.0
        )

        manager.active_environment = previous

        manager.previous_environment = None

        manager.pending_environment = None

        manager.replacement_in_progress = False

        app.update_active_file_metadata(
            current_time=11.0
        )

        replacement.renderer.update_file_metadata.assert_not_called()

        previous.renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=11.0
        )


    def test_destroyed_application_does_not_update(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        app.application_destroyed = True

        result = app.update_active_file_metadata(
            current_time=10.0
        )

        self.assertIsNone(
            result
        )

        environment.renderer.update_file_metadata.assert_not_called()


    def test_task_uses_monotonic_time(self):

        app = self.create_app()

        environment = self.configure_active_environment(
            app
        )

        task = self.create_task()

        with patch(

            "app.monotonic",

            return_value=123.5

        ) as clock:

            result = app.update_file_metadata_task(
                task
            )

            clock.assert_called_once_with()

        environment.renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=123.5
        )

        self.assertEqual(

            result,

            task.cont
        )


    def test_task_continues_without_active_environment(self):

        app = self.create_app()

        app.environment_manager = None

        task = self.create_task()

        result = app.update_file_metadata_task(
            task
        )

        self.assertEqual(

            result,

            task.cont
        )


    def test_task_terminates_after_application_destruction(self):

        app = self.create_app()

        app.application_destroyed = True

        task = self.create_task()

        with patch("app.monotonic") as clock:

            result = app.update_file_metadata_task(
                task
            )

            clock.assert_not_called()

        self.assertEqual(

            result,

            task.done
        )


    def test_metadata_and_signage_updates_are_independent(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        environment = self.configure_active_environment(
            app
        )

        renderer = environment.renderer

        metadata_selection = app.update_active_file_metadata(
            current_time=10.0
        )

        renderer.update_gateway_signage.assert_not_called()

        signage_selection = app.update_active_gateway_signage(
            current_time=10.0
        )

        renderer.update_file_metadata.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )

        renderer.update_gateway_signage.assert_called_once_with(

            camera=self.camera,

            current_time=10.0
        )

        self.assertIs(

            metadata_selection,

            renderer.update_file_metadata.return_value
        )

        self.assertIs(

            signage_selection,

            renderer.update_gateway_signage.return_value
        )


    def test_both_updates_suspended_during_replacement(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        environment = self.configure_active_environment(
            app
        )

        app.environment_manager.replacement_in_progress = True

        metadata_result = app.update_active_file_metadata(
            current_time=10.0
        )

        signage_result = app.update_active_gateway_signage(
            current_time=10.0
        )

        self.assertIsNone(
            metadata_result
        )

        self.assertIsNone(
            signage_result
        )

        environment.renderer.update_file_metadata.assert_not_called()

        environment.renderer.update_gateway_signage.assert_not_called()


    def test_both_tasks_removed_before_environment_destruction(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        self.configure_active_environment(
            app
        )

        app.register_file_metadata_task()

        app.register_gateway_signage_task()

        manager = app.environment_manager

        operations = []

        def remove_task(name):

            operations.append(
                name
            )

        def destroy_base_resources():

            operations.append(
                "destroy_base_resources"
            )

        def destroy_environment_manager():

            self.assertFalse(
                app.file_metadata_task_registered
            )

            self.assertFalse(
                app.gateway_signage_task_registered
            )

            operations.append(
                "destroy_environment_manager"
            )

        app.taskMgr.remove.side_effect = (
            remove_task
        )

        manager.destroy.side_effect = (
            destroy_environment_manager
        )

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources",

            side_effect=destroy_base_resources
        ):

            app.destroy_application_resources()

        self.assertEqual(

            operations,

            [

                "file_metadata_update",

                "gateway_signage_update",

                "destroy_base_resources",

                "destroy_environment_manager"
            ]
        )

        self.assertIsNone(
            app.environment_manager
        )


    def test_cleanup_after_metadata_registration_failure(self):

        app = self.create_app()

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.taskMgr.add.side_effect = (
            RuntimeError("Metadata registration failed.")
        )

        with self.assertRaises(RuntimeError):

            app.register_file_metadata_task()

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources"

        ) as destroy_resources:

            app.destroy_application_resources()

            destroy_resources.assert_called_once_with()

        app.taskMgr.remove.assert_called_once_with(
            "file_metadata_update"
        )

        manager.destroy.assert_called_once_with()

        self.assertFalse(
            app.file_metadata_task_registered
        )

        self.assertIsNone(
            app.environment_manager
        )


    def test_signage_cleanup_after_metadata_removal_failure(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.register_file_metadata_task()

        app.register_gateway_signage_task()

        def remove_task(name):

            if name == "file_metadata_update":

                raise RuntimeError(
                    "Metadata task removal failed."
                )

        app.taskMgr.remove.side_effect = (
            remove_task
        )

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources"

        ) as destroy_resources:

            with self.assertRaises(RuntimeError):

                app.destroy_application_resources()

            destroy_resources.assert_called_once_with()

        app.taskMgr.remove.assert_any_call(
            "file_metadata_update"
        )

        app.taskMgr.remove.assert_any_call(
            "gateway_signage_update"
        )

        manager.destroy.assert_called_once_with()

        self.assertTrue(
            app.file_metadata_task_registered
        )

        self.assertFalse(
            app.gateway_signage_task_registered
        )

        self.assertIsNone(
            app.environment_manager
        )


    def test_environment_cleanup_after_signage_removal_failure(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.register_file_metadata_task()

        app.register_gateway_signage_task()

        def remove_task(name):

            if name == "gateway_signage_update":

                raise RuntimeError(
                    "Signage task removal failed."
                )

        app.taskMgr.remove.side_effect = (
            remove_task
        )

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources"

        ) as destroy_resources:

            with self.assertRaises(RuntimeError):

                app.destroy_application_resources()

            destroy_resources.assert_called_once_with()

        manager.destroy.assert_called_once_with()

        self.assertFalse(
            app.file_metadata_task_registered
        )

        self.assertTrue(
            app.gateway_signage_task_registered
        )

        self.assertIsNone(
            app.environment_manager
        )


    def test_environment_cleanup_after_base_cleanup_failure(self):

        app = self.create_app(

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )

        self.configure_active_environment(
            app
        )

        manager = app.environment_manager

        app.register_file_metadata_task()

        app.register_gateway_signage_task()

        with patch.object(

            BaseExplorerApp,

            "destroy_application_resources",

            side_effect=RuntimeError(
                "Inherited cleanup failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                app.destroy_application_resources()

        manager.destroy.assert_called_once_with()

        self.assertFalse(
            app.file_metadata_task_registered
        )

        self.assertFalse(
            app.gateway_signage_task_registered
        )

        self.assertIsNone(
            app.environment_manager
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )