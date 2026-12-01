import unittest

from datetime import datetime

from types import SimpleNamespace

from unittest.mock import Mock

from panda3d.core import NodePath

from environment.environment import Environment

from environment.directory_environment import DirectoryEnvironment

from environment.directory_environment_factory import (
    DirectoryEnvironmentFactory
)

from models.environment_location import EnvironmentLocation

from models.directory_snapshot import DirectorySnapshot

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from rendering.environment_renderer import EnvironmentRenderer

from functools import partial

from base_explorer_app import BaseExplorerApp

from filesystem.synthetic_filesystem import SyntheticFilesystem

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)


class DirectoryEnvironmentFactoryTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.location = EnvironmentLocation.directory(
            r"C:\Projects"
        )

        self.snapshot = DirectorySnapshot(

            directory_path=r"C:\Projects",

            parent_path="C:\\",

            enumerated_at=datetime(
                2026,
                11,
                29,
                10,
                0
            )
        )

        self.layout = SimpleNamespace(
            name="directory_layout"
        )

        self.enumerator = Mock()

        self.enumerator.enumerate.return_value = (
            self.snapshot
        )

        self.builder = Mock()

        self.builder.build.return_value = (
            self.layout
        )

        self.renderers = []

        self.environments = []

        self.renderer_factory = Mock(
            side_effect=self.create_renderer
        )

        self.factory = DirectoryEnvironmentFactory(

            directory_enumerator=self.enumerator,

            environment_builder=self.builder,

            renderer_factory=self.renderer_factory
        )


    def configure_real_renderer(
        self,
        file_rendering_mode,
        gateway_structure_rendering_mode=(
            GatewayStructureRenderingMode.INDIVIDUAL
        ),
        include_gateways=False
    ):

        filesystem = SyntheticFilesystem(
            seed=42
        )

        files = filesystem.create_files(
            20
        )

        gateway_items = ()

        if include_gateways:

            gateway_items = filesystem.create_gateways(
                count=6,
                include_parent=True,
                include_drive=False
            )

        layout_engine = (
            BaseExplorerApp.create_layout_engine(
                None
            )
        )

        self.layout = layout_engine.create_layout(

            files=files,

            gateway_items=gateway_items
        )

        self.builder.build.return_value = (
            self.layout
        )

        self.factory.renderer_factory = partial(

            EnvironmentRenderer,

            file_rendering_mode=file_rendering_mode,

            gateway_structure_rendering_mode=(
                gateway_structure_rendering_mode
            )
        )

        return files


    def tearDown(self):

        try:

            for environment in self.environments:

                environment.destroy()

        finally:

            self.root.removeNode()


    def create_renderer(
        self,
        parent
    ):

        renderer = Mock()

        renderer.parent = parent

        renderer.node = None

        renderer.layout = None

        renderer.is_materialised = False

        renderer.get_directory_gateways.return_value = ()

        def create(layout):

            renderer.layout = layout

            renderer.node = parent.attachNewNode(
                "directory_environment"
            )

            renderer.is_materialised = True

        def destroy():

            if renderer.node is not None:

                renderer.node.removeNode()

            renderer.node = None

            renderer.layout = None

            renderer.is_materialised = False

        renderer.create.side_effect = create

        renderer.destroy.side_effect = destroy

        self.renderers.append(
            renderer
        )

        return renderer


    def create_environment(
        self,
        location=None,
        parent=None
    ):

        if location is None:

            location = self.location

        if parent is None:

            parent = self.root

        environment = self.factory.create(

            parent=parent,

            location=location
        )

        self.environments.append(
            environment
        )

        return environment

    def test_configured_individual_renderer(self):

        files = self.configure_real_renderer(
            FileRenderingMode.INDIVIDUAL
        )

        environment = self.create_environment()

        renderer = environment.renderer

        self.assertIsInstance(
            renderer,
            EnvironmentRenderer
        )

        self.assertEqual(
            renderer.file_rendering_mode,
            FileRenderingMode.INDIVIDUAL
        )

        self.assertTrue(
            renderer.include_metadata_textures
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(files)
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )


    def test_configured_batched_renderer(self):

        files = self.configure_real_renderer(
            FileRenderingMode.BATCHED
        )

        environment = self.create_environment()

        renderer = environment.renderer

        self.assertIsInstance(
            renderer,
            EnvironmentRenderer
        )

        self.assertEqual(
            renderer.file_rendering_mode,
            FileRenderingMode.BATCHED
        )

        self.assertFalse(
            renderer.include_metadata_textures
        )

        self.assertTrue(
            renderer.uses_batched_file_rendering
        )

        self.assertEqual(
            renderer.file_monolith_count,
            len(files)
        )

        self.assertTrue(
            renderer.batched_file_renderer.is_materialised
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )


    def test_configured_renderer_mode_preserved(self):

        self.configure_real_renderer(
            FileRenderingMode.BATCHED
        )

        first = self.create_environment()

        second = self.create_environment()

        self.assertIsNot(
            first.renderer,
            second.renderer
        )

        self.assertIsNot(
            first.renderer.batched_file_renderer,
            second.renderer.batched_file_renderer
        )

        for environment in (first, second):

            self.assertEqual(
                environment.renderer.file_rendering_mode,
                FileRenderingMode.BATCHED
            )

            self.assertTrue(
                environment.is_materialised
            )


    def test_configured_batched_renderer_destruction(self):

        self.configure_real_renderer(
            FileRenderingMode.BATCHED
        )

        environment = self.create_environment()

        renderer = environment.renderer

        batch = renderer.batched_file_renderer

        environment.destroy()

        self.assertTrue(
            environment.destroyed
        )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertFalse(
            batch.is_materialised
        )

        self.assertIsNone(
            renderer.batched_file_renderer
        )

        self.assertIsNone(
            renderer.file_geometry_root
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_configured_batched_environments_are_independent(self):

        files = self.configure_real_renderer(
            FileRenderingMode.BATCHED
        )

        first = self.create_environment()

        second = self.create_environment()

        first.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertFalse(
            second.destroyed
        )

        self.assertTrue(
            second.is_materialised
        )

        self.assertTrue(
            second.renderer.batched_file_renderer.is_materialised
        )

        self.assertEqual(
            second.renderer.file_monolith_count,
            len(files)
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_default_gateway_structure_rendering_mode(self):

        self.configure_real_renderer(
            FileRenderingMode.INDIVIDUAL
        )

        environment = self.create_environment()

        renderer = environment.renderer

        self.assertEqual(

            renderer.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )


    def test_configured_individual_gateway_renderer(self):

        self.configure_real_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.INDIVIDUAL
            ),

            include_gateways=True
        )

        environment = self.create_environment()

        renderer = environment.renderer

        self.assertFalse(
            renderer.uses_batched_gateway_structure_rendering
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            7
        )

        for gateway in environment.get_directory_gateways():

            self.assertTrue(
                gateway.include_structure
            )


    def test_configured_batched_gateway_renderer(self):

        self.configure_real_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            include_gateways=True
        )

        environment = self.create_environment()

        renderer = environment.renderer

        self.assertEqual(

            renderer.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.BATCHED
        )

        self.assertTrue(
            renderer.uses_batched_gateway_structure_rendering
        )

        self.assertTrue(
            renderer.gateway_structure_renderer.is_materialised
        )

        self.assertEqual(
            renderer.directory_gateway_count,
            7
        )

        self.assertEqual(

            renderer.gateway_structure_renderer
                .materialised_gateway_count,

            7
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )

        for gateway in environment.get_directory_gateways():

            self.assertFalse(
                gateway.include_structure
            )


    def test_gateway_rendering_mode_preserved(self):

        self.configure_real_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            include_gateways=True
        )

        first = self.create_environment()

        second = self.create_environment()

        self.assertIsNot(
            first.renderer,
            second.renderer
        )

        self.assertIsNot(

            first.renderer.gateway_structure_renderer,

            second.renderer.gateway_structure_renderer
        )

        for environment in (first, second):

            renderer = environment.renderer

            self.assertEqual(

                renderer.gateway_structure_rendering_mode,

                GatewayStructureRenderingMode.BATCHED
            )

            self.assertTrue(
                renderer.gateway_structure_renderer.is_materialised
            )


    def test_batched_gateway_renderer_destruction(self):

        self.configure_real_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            include_gateways=True
        )

        environment = self.create_environment()

        renderer = environment.renderer

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        environment.destroy()

        self.assertTrue(
            environment.destroyed
        )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertFalse(
            structure_renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertIsNone(
            renderer.gateway_geometry_root
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_batched_gateway_environments_are_independent(self):

        self.configure_real_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            include_gateways=True
        )

        first = self.create_environment()

        second = self.create_environment()

        first.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertFalse(
            second.destroyed
        )

        self.assertTrue(
            second.is_materialised
        )

        self.assertTrue(
            second.renderer.gateway_structure_renderer.is_materialised
        )

        self.assertEqual(
            second.renderer.directory_gateway_count,
            7
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_batched_gateway_environment_visibility(self):

        self.configure_real_renderer(

            file_rendering_mode=FileRenderingMode.BATCHED,

            gateway_structure_rendering_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            include_gateways=True
        )

        environment = self.create_environment()

        structure_renderer = (
            environment.renderer.gateway_structure_renderer
        )

        self.assertFalse(
            structure_renderer.is_visible
        )

        environment.show()

        self.assertTrue(
            structure_renderer.is_visible
        )

        environment.hide()

        self.assertFalse(
            structure_renderer.is_visible
        )


    def test_all_renderer_mode_combinations(self):

        for file_mode in FileRenderingMode:

            for gateway_mode in GatewayStructureRenderingMode:

                with self.subTest(
                    file_mode=file_mode,
                    gateway_mode=gateway_mode
                ):

                    files = self.configure_real_renderer(

                        file_rendering_mode=file_mode,

                        gateway_structure_rendering_mode=(
                            gateway_mode
                        ),

                        include_gateways=True
                    )

                    environment = self.create_environment()

                    renderer = environment.renderer

                    self.assertEqual(
                        renderer.file_rendering_mode,
                        file_mode
                    )

                    self.assertEqual(
                        renderer.gateway_structure_rendering_mode,
                        gateway_mode
                    )

                    self.assertEqual(
                        renderer.file_monolith_count,
                        len(files)
                    )

                    self.assertEqual(
                        renderer.directory_gateway_count,
                        7
                    )

                    self.assertEqual(

                        renderer.uses_batched_file_rendering,

                        file_mode == FileRenderingMode.BATCHED
                    )

                    self.assertEqual(

                        renderer.uses_batched_gateway_structure_rendering,

                        gateway_mode == (
                            GatewayStructureRenderingMode.BATCHED
                        )
                    )

                    if gateway_mode == (
                        GatewayStructureRenderingMode.BATCHED
                    ):

                        self.assertTrue(
                            renderer.gateway_structure_renderer
                                .is_materialised
                        )

                    else:

                        self.assertIsNone(
                            renderer.gateway_structure_renderer
                        )

                    environment.destroy()

                    self.assertEqual(
                        self.root.getNumChildren(),
                        0
                    )


    def test_enumerator_retained(self):

        self.assertIs(

            self.factory.directory_enumerator,

            self.enumerator
        )


    def test_builder_retained(self):

        self.assertIs(

            self.factory.environment_builder,

            self.builder
        )


    def test_renderer_factory_retained(self):

        self.assertIs(

            self.factory.renderer_factory,

            self.renderer_factory
        )


    def test_default_renderer_factory(self):

        factory = DirectoryEnvironmentFactory(

            directory_enumerator=self.enumerator,

            environment_builder=self.builder
        )

        self.assertIs(

            factory.renderer_factory,

            EnvironmentRenderer
        )


    def test_constructor_does_not_allocate_resources(self):

        self.enumerator.enumerate.assert_not_called()

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_create_directory_environment(self):

        environment = self.create_environment()

        self.assertIsInstance(

            environment,

            DirectoryEnvironment
        )

        self.assertIsInstance(

            environment,

            Environment
        )


    def test_environment_location(self):

        environment = self.create_environment()

        self.assertEqual(

            environment.location,

            self.location
        )


    def test_environment_directory_path(self):

        environment = self.create_environment()

        self.assertEqual(

            environment.directory_path,

            self.snapshot.directory_path
        )


    def test_enumerator_receives_directory_path(self):

        self.create_environment()

        self.enumerator.enumerate.assert_called_once_with(
            self.location.directory_path
        )


    def test_builder_receives_snapshot(self):

        self.create_environment()

        self.builder.build.assert_called_once_with(
            self.snapshot
        )


    def test_snapshot_retained(self):

        environment = self.create_environment()

        self.assertIs(

            environment.snapshot,

            self.snapshot
        )


    def test_layout_retained(self):

        environment = self.create_environment()

        self.assertIs(

            environment.layout,

            self.layout
        )


    def test_renderer_retained(self):

        environment = self.create_environment()

        self.assertIs(

            environment.renderer,

            self.renderers[0]
        )


    def test_renderer_receives_container(self):

        environment = self.create_environment()

        self.renderer_factory.assert_called_once_with(
            parent=environment.container
        )


    def test_renderer_receives_layout(self):

        environment = self.create_environment()

        environment.renderer.create.assert_called_once_with(
            self.layout
        )


    def test_container_parent(self):

        environment = self.create_environment()

        self.assertEqual(

            environment.container.getParent(),

            self.root
        )


    def test_container_hidden_before_renderer_construction(self):

        original_factory = self.create_renderer

        def create_renderer(parent):

            self.assertTrue(
                parent.isHidden()
            )

            renderer = original_factory(
                parent
            )

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        self.create_environment()


    def test_container_hidden_during_materialisation(self):

        original_factory = self.create_renderer

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            original_create = (
                renderer.create.side_effect
            )

            def create(layout):

                self.assertTrue(
                    parent.isHidden()
                )

                original_create(
                    layout
                )

            renderer.create.side_effect = create

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        self.create_environment()


    def test_environment_materialised(self):

        environment = self.create_environment()

        self.assertTrue(
            environment.is_materialised
        )


    def test_environment_hidden(self):

        environment = self.create_environment()

        self.assertFalse(
            environment.is_visible
        )

        self.assertTrue(
            environment.container.isHidden()
        )


    def test_environment_not_destroyed(self):

        environment = self.create_environment()

        self.assertFalse(
            environment.destroyed
        )

        environment.renderer.destroy.assert_not_called()


    def test_environment_can_be_shown(self):

        environment = self.create_environment()

        environment.show()

        self.assertTrue(
            environment.is_visible
        )


    def test_environment_gateways_exposed(self):

        environment = self.create_environment()

        gateways = (

            object(),

            object()
        )

        environment.renderer.get_directory_gateways.return_value = (
            gateways
        )

        self.assertEqual(

            environment.get_directory_gateways(),

            gateways
        )


    def test_snapshot_location_used(self):

        snapshot = DirectorySnapshot(

            directory_path=r"C:\PROJECTS",

            parent_path="C:\\",

            enumerated_at=self.snapshot.enumerated_at
        )

        self.enumerator.enumerate.return_value = (
            snapshot
        )

        environment = self.create_environment()

        self.assertEqual(

            environment.location.directory_path,

            snapshot.directory_path
        )

        self.assertEqual(

            environment.location,

            self.location
        )


    def test_invalid_location_type_rejected(self):

        locations = (

            None,

            r"C:\Projects",

            object(),

            123
        )

        for location in locations:

            with self.subTest(location=location):

                with self.assertRaises(TypeError):

                    self.factory.create(

                        parent=self.root,

                        location=location
                    )

        self.enumerator.enumerate.assert_not_called()

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_drive_hub_location_rejected(self):

        location = EnvironmentLocation.drive_hub()

        with self.assertRaises(ValueError):

            self.factory.create(

                parent=self.root,

                location=location
            )

        self.enumerator.enumerate.assert_not_called()

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_enumeration_failure(self):

        exception = DirectoryEnumerationError(

            directory_path=self.location.directory_path,

            original_exception=PermissionError(
                "Access denied."
            )
        )

        self.enumerator.enumerate.side_effect = (
            exception
        )

        with self.assertRaises(
            DirectoryEnumerationError
        ) as context:

            self.create_environment()

        self.assertIs(

            context.exception,

            exception
        )

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_layout_failure(self):

        exception = ValueError(
            "Layout construction failed."
        )

        self.builder.build.side_effect = (
            exception
        )

        with self.assertRaises(ValueError) as context:

            self.create_environment()

        self.assertIs(

            context.exception,

            exception
        )

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_container_creation_failure(self):

        parent = Mock()

        exception = RuntimeError(
            "Container creation failed."
        )

        parent.attachNewNode.side_effect = (
            exception
        )

        with self.assertRaises(RuntimeError) as context:

            self.create_environment(
                parent=parent
            )

        self.assertIs(

            context.exception,

            exception
        )

        self.renderer_factory.assert_not_called()


    def test_container_visibility_failure(self):

        parent = Mock()

        container = Mock()

        parent.attachNewNode.return_value = (
            container
        )

        exception = RuntimeError(
            "Container visibility failed."
        )

        container.hide.side_effect = (
            exception
        )

        with self.assertRaises(RuntimeError) as context:

            self.create_environment(
                parent=parent
            )

        self.assertIs(

            context.exception,

            exception
        )

        container.removeNode.assert_called_once_with()

        self.renderer_factory.assert_not_called()


    def test_renderer_construction_failure(self):

        exception = RuntimeError(
            "Renderer construction failed."
        )

        self.renderer_factory.side_effect = (
            exception
        )

        with self.assertRaises(RuntimeError) as context:

            self.create_environment()

        self.assertIs(

            context.exception,

            exception
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_renderer_materialisation_failure(self):

        original_factory = self.create_renderer

        exception = RuntimeError(
            "Renderer materialisation failed."
        )

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            def create(layout):

                renderer.node = parent.attachNewNode(
                    "partial_environment"
                )

                raise exception

            renderer.create.side_effect = create

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        with self.assertRaises(RuntimeError) as context:

            self.create_environment()

        self.assertIs(

            context.exception,

            exception
        )

        renderer = self.renderers[0]

        renderer.destroy.assert_called_once_with()

        self.assertTrue(
            renderer.parent.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_incomplete_materialisation_rejected(self):

        original_factory = self.create_renderer

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            renderer.create.side_effect = None

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        with self.assertRaisesRegex(

            RuntimeError,

            "was not materialised"
        ):

            self.create_environment()

        renderer = self.renderers[0]

        renderer.destroy.assert_called_once_with()

        self.assertTrue(
            renderer.parent.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_environment_construction_failure(self):

        snapshot = DirectorySnapshot(

            directory_path="relative_directory",

            parent_path=None,

            enumerated_at=self.snapshot.enumerated_at
        )

        self.enumerator.enumerate.return_value = (
            snapshot
        )

        with self.assertRaises(ValueError):

            self.create_environment()

        renderer = self.renderers[0]

        renderer.destroy.assert_called_once_with()

        self.assertTrue(
            renderer.parent.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_renderer_cleanup_failure_preserves_original_exception(self):

        original_factory = self.create_renderer

        exception = RuntimeError(
            "Materialisation failed."
        )

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            renderer.create.side_effect = (
                exception
            )

            renderer.destroy.side_effect = RuntimeError(
                "Renderer cleanup failed."
            )

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        with self.assertLogs(

            self.factory.logger,

            level="ERROR"
        ):

            with self.assertRaises(RuntimeError) as context:

                self.create_environment()

        self.assertIs(

            context.exception,

            exception
        )

        renderer = self.renderers[0]

        renderer.destroy.assert_called_once_with()

        self.assertTrue(
            renderer.parent.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_container_cleanup_failure_preserves_original_exception(self):

        parent = Mock()

        container = Mock()

        parent.attachNewNode.return_value = (
            container
        )

        container.removeNode.side_effect = RuntimeError(
            "Container cleanup failed."
        )

        exception = RuntimeError(
            "Renderer construction failed."
        )

        self.renderer_factory.side_effect = (
            exception
        )

        with self.assertLogs(

            self.factory.logger,

            level="ERROR"
        ):

            with self.assertRaises(RuntimeError) as context:

                self.create_environment(
                    parent=parent
                )

        self.assertIs(

            context.exception,

            exception
        )

        container.removeNode.assert_called_once_with()


    def test_cleanup_destroys_renderer_before_container(self):

        original_factory = self.create_renderer

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            original_destroy = (
                renderer.destroy.side_effect
            )

            renderer.create.side_effect = RuntimeError(
                "Materialisation failed."
            )

            def destroy():

                self.assertFalse(
                    parent.isEmpty()
                )

                original_destroy()

            renderer.destroy.side_effect = destroy

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        with self.assertRaises(RuntimeError):

            self.create_environment()

        self.assertTrue(
            self.renderers[0].parent.isEmpty()
        )


    def test_failed_creation_preserves_unrelated_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        self.renderer_factory.side_effect = RuntimeError(
            "Renderer construction failed."
        )

        with self.assertRaises(RuntimeError):

            self.create_environment()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_repeated_creation(self):

        first = self.create_environment()

        second = self.create_environment()

        self.assertIsNot(

            first,

            second
        )

        self.assertIsNot(

            first.renderer,

            second.renderer
        )

        self.assertNotEqual(

            first.container,

            second.container
        )

        self.assertEqual(

            first.location,

            second.location
        )

        self.assertEqual(

            self.root.getNumChildren(),

            2
        )


    def test_environments_have_independent_visibility(self):

        first = self.create_environment()

        second = self.create_environment()

        first.show()

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            second.is_visible
        )


    def test_environments_have_independent_lifecycles(self):

        first = self.create_environment()

        second = self.create_environment()

        first.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertFalse(
            second.destroyed
        )

        self.assertTrue(
            second.is_materialised
        )

        second.renderer.destroy.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_failed_creation_preserves_existing_environment(self):

        first = self.create_environment()

        first.show()

        self.renderer_factory.side_effect = RuntimeError(
            "Renderer construction failed."
        )

        with self.assertRaises(RuntimeError):

            self.create_environment()

        self.assertTrue(
            first.is_visible
        )

        self.assertTrue(
            first.is_materialised
        )

        self.assertFalse(
            first.destroyed
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_creation_can_be_retried_after_failure(self):

        self.renderer_factory.side_effect = RuntimeError(
            "Renderer construction failed."
        )

        with self.assertRaises(RuntimeError):

            self.create_environment()

        self.renderer_factory.side_effect = (
            self.create_renderer
        )

        environment = self.create_environment()

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_factory_supports_different_parents(self):

        first_parent = self.root.attachNewNode(
            "first_parent"
        )

        second_parent = self.root.attachNewNode(
            "second_parent"
        )

        first = self.create_environment(
            parent=first_parent
        )

        second = self.create_environment(
            parent=second_parent
        )

        self.assertEqual(

            first.container.getParent(),

            first_parent
        )

        self.assertEqual(

            second.container.getParent(),

            second_parent
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )