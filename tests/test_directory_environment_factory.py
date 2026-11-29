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