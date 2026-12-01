import unittest

from datetime import datetime

from types import SimpleNamespace

from unittest.mock import Mock

from panda3d.core import NodePath

from environment.directory_environment import (
    DirectoryEnvironment
)

from environment.directory_environment_manager import (
    DirectoryEnvironmentManager
)

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from models.directory_snapshot import DirectorySnapshot

from environment.environment import Environment

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType

from pathlib import Path

from environment.environment_manager import EnvironmentManager

from environment.directory_environment_factory import (
    DirectoryEnvironmentFactory
)

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType


class DirectoryEnvironmentManagerTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.enumerator = Mock()

        self.builder = Mock()

        self.renderer_factory = Mock(
            side_effect=self.create_renderer
        )

        self.renderers = []

        self.first_snapshot = self.create_snapshot(
            r"C:\Projects",
            "C:\\"
        )

        self.second_snapshot = self.create_snapshot(
            r"C:\Projects\Example",
            r"C:\Projects"
        )

        self.first_layout = SimpleNamespace(
            name="first_layout"
        )

        self.second_layout = SimpleNamespace(
            name="second_layout"
        )

        self.enumerator.enumerate.return_value = (
            self.first_snapshot
        )

        self.builder.build.return_value = (
            self.first_layout
        )

        self.manager = DirectoryEnvironmentManager(
            parent=self.root,
            directory_enumerator=self.enumerator,
            environment_builder=self.builder,
            renderer_factory=self.renderer_factory
        )


    def tearDown(self):

        self.manager.destroy()

        self.root.removeNode()


    def create_snapshot(
        self,
        directory_path,
        parent_path
    ):

        snapshot = DirectorySnapshot(
            directory_path=directory_path,
            parent_path=parent_path,
            enumerated_at=datetime(
                2026,
                11,
                28,
                10,
                0
            )
        )

        return snapshot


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


    def configure_second_directory(self):

        self.enumerator.enumerate.return_value = (
            self.second_snapshot
        )

        self.builder.build.return_value = (
            self.second_layout
        )


    def load_first_directory(self):

        environment = self.manager.load_directory(
            self.first_snapshot.directory_path
        )

        return environment


    def load_second_directory(self):

        self.configure_second_directory()

        environment = self.manager.load_directory(
            self.second_snapshot.directory_path
        )

        return environment


    def test_initial_state(self):

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertIsNone(
            self.manager.active_environment
        )

        self.assertIsNone(
            self.manager.active_directory_path
        )

        self.assertEqual(
            self.manager.get_directory_gateways(),
            ()
        )


    def test_manager_root_created(self):

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )

        self.assertEqual(
            self.manager.node.getName(),
            "directory_environments"
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )


    def test_load_directory(self):

        environment = self.load_first_directory()

        self.assertIsInstance(
            environment,
            DirectoryEnvironment
        )

        self.assertIs(
            self.manager.active_environment,
            environment
        )

        self.assertTrue(
            self.manager.has_active_environment
        )


    def test_active_directory_path(self):

        self.load_first_directory()

        self.assertEqual(
            self.manager.active_directory_path,
            self.first_snapshot.directory_path
        )


    def test_normalised_snapshot_path_used(self):

        path = Path.cwd()

        directory_path = str(
            path
        )

        parent_path = None

        if path.parent != path:

            parent_path = str(
                path.parent
            )

        snapshot = self.create_snapshot(

            directory_path,

            parent_path
        )

        self.enumerator.enumerate.return_value = (
            snapshot
        )

        self.manager.load_directory(
            "."
        )

        self.assertEqual(

            self.manager.active_directory_path,

            snapshot.directory_path
        )

        self.enumerator.enumerate.assert_called_once_with(
            directory_path
        )


    def test_enumerator_called(self):

        self.load_first_directory()

        self.enumerator.enumerate.assert_called_once_with(
            self.first_snapshot.directory_path
        )


    def test_builder_receives_snapshot(self):

        self.load_first_directory()

        self.builder.build.assert_called_once_with(
            self.first_snapshot
        )


    def test_snapshot_retained(self):

        environment = self.load_first_directory()

        self.assertIs(
            environment.snapshot,
            self.first_snapshot
        )


    def test_layout_retained(self):

        environment = self.load_first_directory()

        self.assertIs(
            environment.layout,
            self.first_layout
        )


    def test_renderer_receives_layout(self):

        environment = self.load_first_directory()

        environment.renderer.create.assert_called_once_with(
            self.first_layout
        )


    def test_renderer_receives_container(self):

        environment = self.load_first_directory()

        self.renderer_factory.assert_called_once_with(
            parent=environment.container
        )


    def test_container_parent(self):

        environment = self.load_first_directory()

        self.assertEqual(
            environment.container.getParent(),
            self.manager.node
        )


    def test_environment_materialised(self):

        environment = self.load_first_directory()

        self.assertTrue(
            environment.is_materialised
        )


    def test_environment_visible_after_loading(self):

        environment = self.load_first_directory()

        self.assertTrue(
            environment.is_visible
        )

        self.assertFalse(
            environment.container.isHidden()
        )


    def test_container_hidden_before_materialisation(self):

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

        self.load_first_directory()


    def test_replace_environment(self):

        first = self.load_first_directory()

        second = self.load_second_directory()

        self.assertIsNot(
            first,
            second
        )

        self.assertIs(
            self.manager.active_environment,
            second
        )

        self.assertEqual(
            self.manager.active_directory_path,
            self.second_snapshot.directory_path
        )


    def test_previous_environment_destroyed(self):

        first = self.load_first_directory()

        self.load_second_directory()

        self.assertTrue(
            first.destroyed
        )

        self.assertFalse(
            first.is_materialised
        )

        self.assertTrue(
            first.container.isEmpty()
        )

        first.renderer.destroy.assert_called_once()


    def test_only_one_environment_after_replacement(self):

        self.load_first_directory()

        self.load_second_directory()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_previous_visible_during_materialisation(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        original_factory = self.create_renderer

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            original_create = renderer.create.side_effect

            def create(layout):

                self.assertTrue(
                    first.is_visible
                )

                self.assertTrue(
                    parent.isHidden()
                )

                self.assertIs(
                    self.manager.active_environment,
                    first
                )

                self.assertEqual(
                    self.manager.node.getNumChildren(),
                    2
                )

                original_create(
                    layout
                )

            renderer.create.side_effect = create

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        self.manager.load_directory(
            self.second_snapshot.directory_path
        )


    def test_replacement_committed_before_previous_cleanup(self):

        first = self.load_first_directory()

        original_destroy = (
            first.renderer.destroy.side_effect
        )

        def destroy():

            active = self.manager.active_environment

            self.assertIsNot(
                active,
                first
            )

            self.assertTrue(
                active.is_visible
            )

            self.assertFalse(
                first.is_visible
            )

            original_destroy()

        first.renderer.destroy.side_effect = destroy

        self.load_second_directory()


    def test_active_gateways_exposed(self):

        environment = self.load_first_directory()

        gateways = (
            object(),
            object()
        )

        environment.renderer.get_directory_gateways.return_value = (
            gateways
        )

        self.assertEqual(
            self.manager.get_directory_gateways(),
            gateways
        )


    def test_gateways_replaced(self):

        first = self.load_first_directory()

        first_gateways = (
            object(),
        )

        first.renderer.get_directory_gateways.return_value = (
            first_gateways
        )

        second = self.load_second_directory()

        second_gateways = (
            object(),
            object()
        )

        second.renderer.get_directory_gateways.return_value = (
            second_gateways
        )

        self.assertEqual(
            self.manager.get_directory_gateways(),
            second_gateways
        )

        self.assertEqual(
            first.get_directory_gateways(),
            ()
        )


    def test_reload_directory(self):

        first = self.load_first_directory()

        refreshed = self.manager.reload_directory()

        self.assertIsNot(
            first,
            refreshed
        )

        self.assertTrue(
            first.destroyed
        )

        self.assertEqual(
            self.enumerator.enumerate.call_count,
            2
        )

        self.enumerator.enumerate.assert_called_with(
            self.first_snapshot.directory_path
        )


    def test_reload_without_active_environment(self):

        with self.assertRaises(RuntimeError):

            self.manager.reload_directory()

        self.enumerator.enumerate.assert_not_called()


    def test_initial_enumeration_failure(self):

        exception = DirectoryEnumerationError(
            directory_path=r"C:\Missing",
            original_exception=FileNotFoundError(
                "Directory not found."
            )
        )

        self.enumerator.enumerate.side_effect = (
            exception
        )

        with self.assertRaises(
            DirectoryEnumerationError
        ) as context:

            self.manager.load_directory(
                r"C:\Missing"
            )

        self.assertIs(
            context.exception,
            exception
        )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()


    def test_enumeration_failure_preserves_active_environment(self):

        first = self.load_first_directory()

        self.enumerator.enumerate.side_effect = (
            DirectoryEnumerationError(
                directory_path=r"C:\Missing",
                original_exception=PermissionError(
                    "Access denied."
                )
            )
        )

        with self.assertRaises(
            DirectoryEnumerationError
        ):

            self.manager.load_directory(
                r"C:\Missing"
            )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            first.destroyed
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_layout_failure_preserves_active_environment(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        self.builder.build.side_effect = ValueError(
            "Invalid layout."
        )

        with self.assertRaises(ValueError):

            self.manager.load_directory(
                self.second_snapshot.directory_path
            )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )

        self.assertEqual(
            self.renderer_factory.call_count,
            1
        )


    def test_renderer_factory_failure(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        self.renderer_factory.side_effect = RuntimeError(
            "Renderer construction failed."
        )

        with self.assertRaises(RuntimeError):

            self.manager.load_directory(
                self.second_snapshot.directory_path
            )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_materialisation_failure_preserves_active_environment(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        original_factory = self.create_renderer

        def create_renderer(parent):

            renderer = original_factory(
                parent
            )

            def create(layout):

                renderer.node = parent.attachNewNode(
                    "partial_environment"
                )

                raise RuntimeError(
                    "Materialisation failed."
                )

            renderer.create.side_effect = create

            return renderer

        self.renderer_factory.side_effect = (
            create_renderer
        )

        with self.assertRaises(RuntimeError):

            self.manager.load_directory(
                self.second_snapshot.directory_path
            )

        failed_renderer = self.renderers[-1]

        failed_renderer.destroy.assert_called_once()

        self.assertTrue(
            failed_renderer.parent.isEmpty()
        )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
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

        with self.assertRaises(RuntimeError):

            self.load_first_directory()

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )


    def test_activation_failure_restores_previous_environment(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        replacement = self.manager.create_environment(
            self.second_snapshot.directory_path
        )

        replacement.show = Mock(
            side_effect=RuntimeError(
                "Activation failed."
            )
        )

        with self.assertRaises(RuntimeError):

            self.manager.activate_environment(
                replacement
            )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_initial_activation_failure(self):

        replacement = self.manager.create_environment(
            self.first_snapshot.directory_path
        )

        replacement.show = Mock(
            side_effect=RuntimeError(
                "Activation failed."
            )
        )

        with self.assertRaises(RuntimeError):

            self.manager.activate_environment(
                replacement
            )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )


    def test_previous_cleanup_failure_preserves_replacement(self):

        first = self.load_first_directory()

        original_destroy = first.renderer.destroy.side_effect

        first.renderer.destroy.side_effect = RuntimeError(
            "Renderer cleanup failed."
        )

        try:

            with self.assertLogs(
                self.manager.logger,
                level="ERROR"
            ):

                second = self.load_second_directory()

            self.assertIs(
                self.manager.active_environment,
                second
            )

            self.assertTrue(
                second.is_visible
            )

            self.assertFalse(
                first.container.isEmpty()
            )

            self.assertTrue(
                first.container.isHidden()
            )

            self.assertFalse(
                first.destroyed
            )

            self.assertEqual(
                self.manager.node.getNumChildren(),
                2
            )

        finally:

            first.renderer.destroy.side_effect = (
                original_destroy
            )

        self.manager.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            first.container.isEmpty()
        )

        self.assertTrue(
            second.destroyed
        )


    def test_destroy_active_environment(self):

        environment = self.load_first_directory()

        self.manager.destroy()

        self.assertTrue(
            environment.destroyed
        )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertIsNone(
            self.manager.active_environment
        )

        self.assertIsNone(
            self.manager.active_directory_path
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_without_active_environment(self):

        self.manager.destroy()

        self.assertTrue(
            self.manager.destroyed
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_repeated_destruction(self):

        environment = self.load_first_directory()

        self.manager.destroy()

        self.manager.destroy()

        environment.renderer.destroy.assert_called_once()


    def test_load_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.load_directory(
                self.first_snapshot.directory_path
            )

        self.enumerator.enumerate.assert_not_called()


    def test_reload_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.reload_directory()


    def test_gateways_after_destruction(self):

        self.load_first_directory()

        self.manager.destroy()

        self.assertEqual(
            self.manager.get_directory_gateways(),
            ()
        )


    def test_unrelated_scene_nodes_preserved(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        self.load_first_directory()

        self.manager.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )

    def prepare_second_directory(self):

        self.configure_second_directory()

        replacement = self.manager.prepare_directory(
            self.second_snapshot.directory_path
        )

        return replacement


    def assert_no_pending_replacement(self):

        self.assertFalse(
            self.manager.has_pending_replacement
        )

        self.assertFalse(
            self.manager.has_committed_replacement
        )

        self.assertFalse(
            self.manager.replacement_in_progress
        )

        self.assertIsNone(
            self.manager.pending_environment
        )

        self.assertIsNone(
            self.manager.previous_environment
        )

        self.assertFalse(
            self.manager.replacement_committed
        )

        self.assertFalse(
            self.manager.preparation_in_progress
        )


    def test_initial_replacement_state(self):

        self.assert_no_pending_replacement()


    def test_prepare_initial_environment(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        self.assertIsInstance(
            replacement,
            DirectoryEnvironment
        )

        self.assertTrue(
            replacement.is_materialised
        )

        self.assertFalse(
            replacement.is_visible
        )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )

        self.assertIsNone(
            self.manager.previous_environment
        )


    def test_prepare_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertIs(
            self.manager.previous_environment,
            first
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )

        self.assertTrue(
            self.manager.has_pending_replacement
        )

        self.assertTrue(
            self.manager.replacement_in_progress
        )

        self.assertFalse(
            self.manager.has_committed_replacement
        )


    def test_prepare_preserves_previous_visibility(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            replacement.is_visible
        )

        self.assertFalse(
            first.destroyed
        )

        self.assertTrue(
            replacement.is_materialised
        )


    def test_prepare_retains_both_containers(self):

        self.load_first_directory()

        self.prepare_second_directory()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            2
        )


    def test_prepare_preserves_active_directory_path(self):

        self.load_first_directory()

        self.prepare_second_directory()

        self.assertEqual(
            self.manager.active_directory_path,
            self.first_snapshot.directory_path
        )


    def test_prepare_preserves_active_gateways(self):

        first = self.load_first_directory()

        first_gateways = (
            object(),
            object()
        )

        first.renderer.get_directory_gateways.return_value = (
            first_gateways
        )

        replacement = self.prepare_second_directory()

        replacement.renderer.get_directory_gateways.return_value = (
            object(),
        )

        self.assertEqual(
            self.manager.get_directory_gateways(),
            first_gateways
        )


    def test_second_preparation_rejected(self):

        self.load_first_directory()

        replacement = self.prepare_second_directory()

        enumeration_count = (
            self.enumerator.enumerate.call_count
        )

        with self.assertRaises(RuntimeError):

            self.manager.prepare_directory(
                self.first_snapshot.directory_path
            )

        self.assertEqual(
            self.enumerator.enumerate.call_count,
            enumeration_count
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )


    def test_load_rejected_while_replacement_pending(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        with self.assertRaises(RuntimeError):

            self.manager.load_directory(
                self.first_snapshot.directory_path
            )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )


    def test_reload_rejected_while_replacement_pending(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        with self.assertRaises(RuntimeError):

            self.manager.reload_directory()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )


    def test_reentrant_preparation_rejected(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        def enumerate_directory(directory_path):

            self.assertTrue(
                self.manager.preparation_in_progress
            )

            self.assertTrue(
                self.manager.replacement_in_progress
            )

            with self.assertRaises(RuntimeError):

                self.manager.prepare_directory(
                    directory_path
                )

            return self.second_snapshot

        self.enumerator.enumerate.side_effect = (
            enumerate_directory
        )

        replacement = self.manager.prepare_directory(
            self.second_snapshot.directory_path
        )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )

        self.assertFalse(
            self.manager.preparation_in_progress
        )


    def test_preparation_failure_clears_state(self):

        first = self.load_first_directory()

        self.enumerator.enumerate.side_effect = (
            PermissionError(
                "Access denied."
            )
        )

        with self.assertRaises(PermissionError):

            self.manager.prepare_directory(
                self.second_snapshot.directory_path
            )

        self.assert_no_pending_replacement()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_preparation_layout_failure_clears_state(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        self.builder.build.side_effect = ValueError(
            "Invalid layout."
        )

        with self.assertRaises(ValueError):

            self.manager.prepare_directory(
                self.second_snapshot.directory_path
            )

        self.assert_no_pending_replacement()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )


    def test_preparation_can_be_retried_after_failure(self):

        first = self.load_first_directory()

        self.enumerator.enumerate.side_effect = (
            PermissionError(
                "Access denied."
            )
        )

        with self.assertRaises(PermissionError):

            self.manager.prepare_directory(
                self.second_snapshot.directory_path
            )

        self.enumerator.enumerate.side_effect = None

        replacement = self.prepare_second_directory()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )


    def test_commit_initial_environment(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        result = self.manager.commit_replacement()

        self.assertIs(
            result,
            replacement
        )

        self.assertIs(
            self.manager.active_environment,
            replacement
        )

        self.assertTrue(
            replacement.is_visible
        )

        self.assertTrue(
            self.manager.has_committed_replacement
        )


    def test_commit_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        result = self.manager.commit_replacement()

        self.assertIs(
            result,
            replacement
        )

        self.assertIs(
            self.manager.active_environment,
            replacement
        )

        self.assertIs(
            self.manager.previous_environment,
            first
        )

        self.assertTrue(
            self.manager.has_committed_replacement
        )


    def test_commit_changes_visibility(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        self.assertFalse(
            first.is_visible
        )

        self.assertTrue(
            replacement.is_visible
        )


    def test_commit_does_not_destroy_previous_environment(self):

        first = self.load_first_directory()

        self.prepare_second_directory()

        self.manager.commit_replacement()

        self.assertFalse(
            first.destroyed
        )

        self.assertTrue(
            first.is_materialised
        )

        first.renderer.destroy.assert_not_called()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            2
        )


    def test_commit_updates_active_directory_path(self):

        self.load_first_directory()

        self.prepare_second_directory()

        self.manager.commit_replacement()

        self.assertEqual(
            self.manager.active_directory_path,
            self.second_snapshot.directory_path
        )


    def test_commit_updates_active_gateways(self):

        first = self.load_first_directory()

        first.renderer.get_directory_gateways.return_value = (
            object(),
        )

        replacement = self.prepare_second_directory()

        replacement_gateways = (
            object(),
            object()
        )

        replacement.renderer.get_directory_gateways.return_value = (
            replacement_gateways
        )

        self.manager.commit_replacement()

        self.assertEqual(
            self.manager.get_directory_gateways(),
            replacement_gateways
        )


    def test_commit_without_preparation_rejected(self):

        first = self.load_first_directory()

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )


    def test_repeated_commit_rejected(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()

        self.assertIs(
            self.manager.active_environment,
            replacement
        )

        self.assertFalse(
            first.destroyed
        )

        self.assertTrue(
            self.manager.has_committed_replacement
        )


    def test_commit_failure_restores_previous_environment(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        replacement.show = Mock(
            side_effect=RuntimeError(
                "Activation failed."
            )
        )

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_initial_commit_failure(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        replacement.show = Mock(
            side_effect=RuntimeError(
                "Activation failed."
            )
        )

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )


    def test_finalise_initial_environment(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        self.manager.commit_replacement()

        result = self.manager.finalise_replacement()

        self.assertIs(
            result,
            replacement
        )

        self.assertIs(
            self.manager.active_environment,
            replacement
        )

        self.assertTrue(
            replacement.is_visible
        )

        self.assert_no_pending_replacement()


    def test_finalise_releases_previous_environment(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        result = self.manager.finalise_replacement()

        self.assertIs(
            result,
            replacement
        )

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            first.container.isEmpty()
        )

        first.renderer.destroy.assert_called_once()

        self.assertTrue(
            replacement.is_visible
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_finalise_without_preparation_rejected(self):

        first = self.load_first_directory()

        with self.assertRaises(RuntimeError):

            self.manager.finalise_replacement()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )


    def test_finalise_before_commit_rejected(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        with self.assertRaises(RuntimeError):

            self.manager.finalise_replacement()

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            replacement.is_visible
        )

        self.assertTrue(
            self.manager.has_pending_replacement
        )

        self.assertFalse(
            self.manager.has_committed_replacement
        )


    def test_repeated_finalisation_rejected(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.finalise_replacement()

        with self.assertRaises(RuntimeError):

            self.manager.finalise_replacement()

        first.renderer.destroy.assert_called_once()

        self.assertIs(
            self.manager.active_environment,
            replacement
        )


    def test_finalisation_cleanup_failure(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        original_destroy = first.renderer.destroy.side_effect

        first.renderer.destroy.side_effect = RuntimeError(
            "Renderer cleanup failed."
        )

        try:

            with self.assertLogs(
                self.manager.logger,
                level="ERROR"
            ):

                self.manager.finalise_replacement()

            self.assertIs(
                self.manager.active_environment,
                replacement
            )

            self.assertTrue(
                replacement.is_visible
            )

            self.assertFalse(
                first.container.isEmpty()
            )

            self.assertTrue(
                first.container.isHidden()
            )

            self.assertFalse(
                first.destroyed
            )

            self.assert_no_pending_replacement()

        finally:

            first.renderer.destroy.side_effect = (
                original_destroy
            )

        self.manager.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            first.container.isEmpty()
        )

        self.assertTrue(
            replacement.destroyed
        )


    def test_rollback_prepared_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        result = self.manager.rollback_replacement()

        self.assertIs(
            result,
            first
        )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            first.destroyed
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_rollback_committed_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        result = self.manager.rollback_replacement()

        self.assertIs(
            result,
            first
        )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertTrue(
            first.is_materialised
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assertTrue(
            replacement.container.isEmpty()
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            1
        )


    def test_rollback_restores_active_directory_path(self):

        self.load_first_directory()

        self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

        self.assertEqual(
            self.manager.active_directory_path,
            self.first_snapshot.directory_path
        )


    def test_rollback_restores_active_gateways(self):

        first = self.load_first_directory()

        first_gateways = (
            object(),
            object()
        )

        first.renderer.get_directory_gateways.return_value = (
            first_gateways
        )

        self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

        self.assertEqual(
            self.manager.get_directory_gateways(),
            first_gateways
        )


    def test_rollback_initial_preparation(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        result = self.manager.rollback_replacement()

        self.assertIsNone(
            result
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )


    def test_rollback_initial_commit(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

        self.assertTrue(
            replacement.destroyed
        )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.manager.node.getNumChildren(),
            0
        )


    def test_rollback_without_preparation_rejected(self):

        first = self.load_first_directory()

        with self.assertRaises(RuntimeError):

            self.manager.rollback_replacement()

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )


    def test_rollback_after_finalisation_rejected(self):

        self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.finalise_replacement()

        with self.assertRaises(RuntimeError):

            self.manager.rollback_replacement()

        self.assertIs(
            self.manager.active_environment,
            replacement
        )

        self.assertTrue(
            replacement.is_visible
        )


    def test_rollback_cleanup_failure(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        original_destroy = (
            replacement.renderer.destroy.side_effect
        )

        replacement.renderer.destroy.side_effect = (
            RuntimeError(
                "Renderer cleanup failed."
            )
        )

        try:

            with self.assertLogs(
                self.manager.logger,
                level="ERROR"
            ):

                self.manager.rollback_replacement()

            self.assertIs(
                self.manager.active_environment,
                first
            )

            self.assertTrue(
                first.is_visible
            )

            self.assertFalse(
                replacement.container.isEmpty()
            )

            self.assertTrue(
                replacement.container.isHidden()
            )

            self.assertFalse(
                replacement.destroyed
            )

            self.assert_no_pending_replacement()

        finally:

            replacement.renderer.destroy.side_effect = (
                original_destroy
            )

        self.manager.destroy()

        self.assertTrue(
            replacement.destroyed
        )

        self.assertTrue(
            replacement.container.isEmpty()
        )

        self.assertTrue(
            first.destroyed
        )


    def test_rollback_visibility_failure_propagates(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        first.show = Mock(
            side_effect=RuntimeError(
                "Visibility restoration failed."
            )
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Visibility restoration failed."
        ):

            self.manager.rollback_replacement()

        self.assertTrue(
            replacement.destroyed
        )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assert_no_pending_replacement()


    def test_prepare_after_rollback(self):

        first = self.load_first_directory()

        discarded = self.prepare_second_directory()

        self.manager.rollback_replacement()

        replacement = self.prepare_second_directory()

        self.assertIsNot(
            replacement,
            discarded
        )

        self.assertTrue(
            discarded.destroyed
        )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertIs(
            self.manager.pending_environment,
            replacement
        )


    def test_prepare_after_finalisation(self):

        self.load_first_directory()

        second = self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.finalise_replacement()

        third = self.prepare_second_directory()

        self.assertIs(
            self.manager.active_environment,
            second
        )

        self.assertIs(
            self.manager.previous_environment,
            second
        )

        self.assertIs(
            self.manager.pending_environment,
            third
        )


    def test_legacy_activation_rejected_during_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        with self.assertRaises(RuntimeError):

            self.manager.activate_environment(
                replacement
            )

        self.assertIs(
            self.manager.active_environment,
            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            replacement.is_visible
        )

        self.assertTrue(
            self.manager.has_pending_replacement
        )


    def test_load_directory_clears_replacement_state(self):

        self.load_first_directory()

        replacement = self.load_second_directory()

        self.assertIs(
            self.manager.active_environment,
            replacement
        )

        self.assert_no_pending_replacement()


    def test_destroy_with_prepared_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            replacement.destroyed
        )

        first.renderer.destroy.assert_called_once()

        replacement.renderer.destroy.assert_called_once()

        self.assert_no_pending_replacement()

        self.assertIsNone(
            self.manager.active_environment
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_with_committed_replacement(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            replacement.destroyed
        )

        first.renderer.destroy.assert_called_once()

        replacement.renderer.destroy.assert_called_once()

        self.assert_no_pending_replacement()

        self.assertIsNone(
            self.manager.active_environment
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_with_initial_preparation(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        self.manager.destroy()

        self.assertTrue(
            replacement.destroyed
        )

        replacement.renderer.destroy.assert_called_once()

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_with_initial_commit(self):

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        self.manager.commit_replacement()

        self.manager.destroy()

        self.assertTrue(
            replacement.destroyed
        )

        replacement.renderer.destroy.assert_called_once()

        self.assert_no_pending_replacement()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_rejected_during_preparation(self):

        def enumerate_directory(directory_path):

            with self.assertRaises(RuntimeError):

                self.manager.destroy()

            self.assertFalse(
                self.manager.destroyed
            )

            return self.first_snapshot

        self.enumerator.enumerate.side_effect = (
            enumerate_directory
        )

        replacement = self.manager.prepare_directory(
            self.first_snapshot.directory_path
        )

        self.assertTrue(
            replacement.is_materialised
        )

        self.assertFalse(
            self.manager.destroyed
        )


    def test_prepare_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.prepare_directory(
                self.first_snapshot.directory_path
            )

        self.enumerator.enumerate.assert_not_called()


    def test_commit_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()


    def test_finalise_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.finalise_replacement()


    def test_rollback_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.rollback_replacement()


    def test_replacement_destruction_preserves_unrelated_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        self.load_first_directory()

        self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_loaded_environment_location(self):

        environment = self.load_first_directory()

        expected = EnvironmentLocation.directory(
            self.first_snapshot.directory_path
        )

        self.assertEqual(

            environment.location,

            expected
        )


    def test_resolved_snapshot_location(self):

        directory_path = str(
            Path.cwd()
        )

        parent_path = Path(
            directory_path
        ).parent

        if str(parent_path) == directory_path:

            parent_path = None

        else:

            parent_path = str(
                parent_path
            )

        snapshot = self.create_snapshot(

            directory_path,

            parent_path
        )

        self.enumerator.enumerate.return_value = (
            snapshot
        )

        environment = self.manager.load_directory(
            "."
        )

        self.assertEqual(

            environment.location.directory_path,

            snapshot.directory_path
        )

        self.assertEqual(

            self.manager.active_location,

            EnvironmentLocation.directory(
                directory_path
            )
        )

        self.enumerator.enumerate.assert_called_once_with(
            directory_path
        )


    def test_reload_preserves_environment_location(self):

        first = self.load_first_directory()

        refreshed = self.manager.reload_directory()

        self.assertIsNot(

            first,

            refreshed
        )

        self.assertEqual(

            first.location,

            refreshed.location
        )

        self.assertTrue(
            first.destroyed
        )


    def test_replacement_has_distinct_environment_location(self):

        first = self.load_first_directory()

        replacement = self.prepare_second_directory()

        self.assertNotEqual(

            first.location,

            replacement.location
        )

        self.assertEqual(

            replacement.location,

            EnvironmentLocation.directory(
                self.second_snapshot.directory_path
            )
        )


    def test_rollback_restores_environment_location(self):

        first = self.load_first_directory()

        original_location = first.location

        self.prepare_second_directory()

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

        self.assertIs(

            self.manager.active_environment.location,

            original_location
        )


    def test_invalid_snapshot_location_preserves_active_environment(self):

        first = self.load_first_directory()

        self.configure_second_directory()

        self.enumerator.enumerate.return_value = (
            self.create_snapshot(

                "relative_directory",

                None
            )
        )

        with self.assertRaises(ValueError):

            self.manager.prepare_directory(
                self.second_snapshot.directory_path
            )

        self.assertIs(

            self.manager.active_environment,

            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            first.destroyed
        )

        self.assert_no_pending_replacement()

        failed_renderer = self.renderers[-1]

        failed_renderer.destroy.assert_called_once()

        self.assertTrue(
            failed_renderer.parent.isEmpty()
        )

        self.assertEqual(

            self.manager.node.getNumChildren(),

            1
        )


    def test_inherits_generic_environment_manager(self):

        self.assertIsInstance(

            self.manager,

            EnvironmentManager
        )


    def test_directory_factory_created(self):

        self.assertIsInstance(

            self.manager.directory_factory,

            DirectoryEnvironmentFactory
        )


    def test_directory_factory_registered(self):

        self.assertIs(

            self.manager.factories[
                EnvironmentType.DIRECTORY
            ],

            self.manager.directory_factory
        )


    def test_only_directory_factory_registered(self):

        self.assertEqual(

            set(self.manager.factories),

            {EnvironmentType.DIRECTORY}
        )


    def test_directory_factory_dependencies(self):

        factory = self.manager.directory_factory

        self.assertIs(

            factory.directory_enumerator,

            self.enumerator
        )

        self.assertIs(

            factory.environment_builder,

            self.builder
        )

        self.assertIs(

            factory.renderer_factory,

            self.renderer_factory
        )


    def test_directory_factory_logger(self):

        self.assertIs(

            self.manager.directory_factory.logger,

            self.manager.logger
        )


    def test_directory_location_from_absolute_path(self):

        location = self.manager.create_directory_location(
            self.first_snapshot.directory_path
        )

        expected = EnvironmentLocation.directory(
            self.first_snapshot.directory_path
        )

        self.assertEqual(

            location,

            expected
        )


    def test_directory_location_from_relative_path(self):

        location = self.manager.create_directory_location(
            "."
        )

        expected = EnvironmentLocation.directory(
            str(Path.cwd())
        )

        self.assertEqual(

            location,

            expected
        )


    def test_directory_location_from_path_object(self):

        path = Path(
            self.first_snapshot.directory_path
        )

        location = self.manager.create_directory_location(
            path
        )

        expected = EnvironmentLocation.directory(
            self.first_snapshot.directory_path
        )

        self.assertEqual(

            location,

            expected
        )


    def test_empty_directory_path_rejected(self):

        paths = (

            "",

            " ",

            "   "
        )

        for path in paths:

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    self.manager.load_directory(
                        path
                    )

                self.assert_no_pending_replacement()

        self.enumerator.enumerate.assert_not_called()


    def test_generic_load_environment_supported(self):

        location = EnvironmentLocation.directory(
            self.first_snapshot.directory_path
        )

        environment = self.manager.load_environment(
            location
        )

        self.assertIsInstance(

            environment,

            DirectoryEnvironment
        )

        self.assertEqual(

            self.manager.active_location,

            location
        )

        self.assertEqual(

            self.manager.active_directory_path,

            self.first_snapshot.directory_path
        )

        self.assertTrue(
            environment.is_visible
        )


    def test_generic_prepare_environment_supported(self):

        location = EnvironmentLocation.directory(
            self.first_snapshot.directory_path
        )

        environment = self.manager.prepare_environment(
            location
        )

        self.assertIsInstance(

            environment,

            DirectoryEnvironment
        )

        self.assertIs(

            self.manager.pending_environment,

            environment
        )

        self.assertFalse(
            environment.is_visible
        )

        self.manager.commit_replacement()

        self.manager.finalise_replacement()

        self.assertTrue(
            environment.is_visible
        )

        self.assert_no_pending_replacement()


    def test_drive_hub_location_not_supported(self):

        first = self.load_first_directory()

        location = EnvironmentLocation.drive_hub()

        with self.assertRaises(ValueError):

            self.manager.load_environment(
                location
            )

        self.assertIs(

            self.manager.active_environment,

            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            first.destroyed
        )

        self.assert_no_pending_replacement()


    def test_generic_reload_environment_supported(self):

        first = self.load_first_directory()

        replacement = self.manager.reload_environment()

        self.assertIsNot(

            first,

            replacement
        )

        self.assertEqual(

            first.location,

            replacement.location
        )

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            replacement.is_visible
        )

        self.assertEqual(

            self.manager.active_directory_path,

            self.first_snapshot.directory_path
        )


    def test_mismatched_snapshot_preserves_active_environment(self):

        first = self.load_first_directory()

        requested_location = EnvironmentLocation.directory(
            self.second_snapshot.directory_path
        )

        # The enumerator deliberately returns the first
        # snapshot rather than the requested second directory.

        with self.assertRaises(ValueError):

            self.manager.load_environment(
                requested_location
            )

        self.assertIs(

            self.manager.active_environment,

            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            first.destroyed
        )

        failed_renderer = self.renderers[-1]

        failed_renderer.destroy.assert_called_once_with()

        self.assertTrue(
            failed_renderer.parent.isEmpty()
        )

        self.assertEqual(

            self.manager.node.getNumChildren(),

            1
        )

        self.assert_no_pending_replacement()
        


class DirectoryEnvironmentTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.container = self.root.attachNewNode(
            "environment_container"
        )

        self.snapshot = DirectorySnapshot(
            directory_path=r"C:\Projects",
            parent_path="C:\\",
            enumerated_at=datetime(
                2026,
                11,
                28,
                10,
                0
            )
        )

        self.layout = SimpleNamespace()

        self.renderer = Mock()

        self.renderer.is_materialised = True

        self.environment = DirectoryEnvironment(
            snapshot=self.snapshot,
            layout=self.layout,
            renderer=self.renderer,
            container=self.container
        )


    def tearDown(self):

        self.environment.destroy()

        self.root.removeNode()


    def test_directory_path(self):

        self.assertEqual(
            self.environment.directory_path,
            self.snapshot.directory_path
        )


    def test_hide_environment(self):

        self.environment.hide()

        self.assertFalse(
            self.environment.is_visible
        )

        self.assertTrue(
            self.container.isHidden()
        )


    def test_show_environment(self):

        self.environment.hide()

        self.environment.show()

        self.assertTrue(
            self.environment.is_visible
        )


    def test_unmaterialised_environment_not_visible(self):

        self.renderer.is_materialised = False

        self.assertFalse(
            self.environment.is_visible
        )


    def test_show_unmaterialised_environment_rejected(self):

        self.renderer.is_materialised = False

        with self.assertRaises(RuntimeError):

            self.environment.show()


    def test_destroy_environment(self):

        self.environment.destroy()

        self.assertTrue(
            self.environment.destroyed
        )

        self.assertFalse(
            self.environment.is_materialised
        )

        self.assertFalse(
            self.environment.is_visible
        )

        self.assertTrue(
            self.container.isEmpty()
        )

        self.renderer.destroy.assert_called_once()


    def test_repeated_destruction(self):

        self.environment.destroy()

        self.environment.destroy()

        self.renderer.destroy.assert_called_once()


    def test_hide_after_destruction(self):

        self.environment.destroy()

        self.environment.hide()

        self.assertFalse(
            self.environment.is_visible
        )


    def test_show_after_destruction_rejected(self):

        self.environment.destroy()

        with self.assertRaises(RuntimeError):

            self.environment.show()


    def test_destroy_retains_container_on_renderer_failure(self):

        original_destroy = self.renderer.destroy.side_effect

        self.renderer.destroy.side_effect = RuntimeError(
            "Renderer destruction failed."
        )

        try:

            with self.assertRaises(RuntimeError):

                self.environment.destroy()

            self.assertFalse(
                self.container.isEmpty()
            )

            self.assertTrue(
                self.container.isHidden()
            )

            self.assertFalse(
                self.environment.destroyed
            )

            self.assertFalse(
                self.environment.is_visible
            )

            self.assertIs(
                self.environment.renderer,
                self.renderer
            )

            self.assertIs(
                self.environment.container,
                self.container
            )

        finally:

            self.renderer.destroy.side_effect = (
                original_destroy
            )

        self.environment.destroy()

        self.assertTrue(
            self.container.isEmpty()
        )

        self.assertTrue(
            self.environment.destroyed
        )

        self.assertFalse(
            self.environment.is_materialised
        )

        self.assertEqual(
            self.renderer.destroy.call_count,
            2
        )


    def test_gateways_after_destruction(self):

        self.environment.destroy()

        self.assertEqual(
            self.environment.get_directory_gateways(),
            ()
        )

        self.renderer.get_directory_gateways.assert_not_called()


    def test_inherits_common_environment(self):

        self.assertIsInstance(

            self.environment,

            Environment
        )


    def test_environment_location(self):

        self.assertIsInstance(

            self.environment.location,

            EnvironmentLocation
        )


    def test_environment_location_type(self):

        self.assertEqual(

            self.environment.location.environment_type,

            EnvironmentType.DIRECTORY
        )


    def test_environment_location_directory_path(self):

        self.assertEqual(

            self.environment.location.directory_path,

            self.snapshot.directory_path
        )


    def test_environment_location_identity(self):

        expected = EnvironmentLocation.directory(
            self.snapshot.directory_path
        )

        self.assertEqual(

            self.environment.location,

            expected
        )


    def test_environment_location_display_name(self):

        self.assertEqual(

            self.environment.location.display_name,

            self.snapshot.directory_path
        )


    def test_environment_location_is_directory(self):

        self.assertTrue(
            self.environment.location.is_directory
        )

        self.assertFalse(
            self.environment.location.is_drive_hub
        )


    def test_directory_path_retains_original_value(self):

        self.assertEqual(

            self.environment.directory_path,

            self.environment.location.directory_path
        )


    def test_environment_location_retained_after_destruction(self):

        location = self.environment.location

        self.environment.destroy()

        self.assertIs(

            self.environment.location,

            location
        )


    


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )