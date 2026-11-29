import unittest

from datetime import datetime

from dataclasses import replace

from types import SimpleNamespace

from unittest.mock import Mock

from unittest.mock import patch

from panda3d.core import NodePath

from environment.environment import Environment

from environment.drive_hub_environment import (
    DriveHubEnvironment
)

from environment.drive_hub_environment_factory import (
    DriveHubEnvironmentFactory
)

from models.environment_location import EnvironmentLocation

from models.drive_snapshot import DriveSnapshot

from models.filesystem_warning import FilesystemWarning

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)

from filesystem.synthetic_drive_filesystem import (
    SyntheticDriveFilesystem
)

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from layout.drive_hub_layout_engine import DriveHubLayoutEngine

from rendering.drive_hub_renderer import DriveHubRenderer


class DriveHubEnvironmentFactoryTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.location = EnvironmentLocation.drive_hub()

        self.snapshot = DriveSnapshot(

            enumerated_at=datetime(
                2026,
                11,
                29,
                10,
                0
            )
        )

        self.layout = SimpleNamespace(
            name="drive_hub_layout"
        )

        self.enumerator = Mock()

        self.enumerator.enumerate.return_value = (
            self.snapshot
        )

        self.builder = Mock()

        self.builder.build.return_value = (
            self.layout
        )

        self.information_provider = Mock()

        self.information_provider.enrich_snapshot.return_value = (
            self.snapshot
        )

        self.renderers = []

        self.environments = []

        self.renderer_factory = Mock(
            side_effect=self.create_renderer
        )

        self.factory = DriveHubEnvironmentFactory(

            drive_enumerator=self.enumerator,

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
                "drive_hub_environment"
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


    def enable_information_provider(self):

        self.factory = DriveHubEnvironmentFactory(

            drive_enumerator=self.enumerator,

            environment_builder=self.builder,

            drive_information_provider=self.information_provider,

            renderer_factory=self.renderer_factory
        )


    def create_environment(
        self,
        parent=None
    ):

        if parent is None:

            parent = self.root

        environment = self.factory.create(

            parent=parent,

            location=self.location
        )

        self.environments.append(
            environment
        )

        return environment


    def test_enumerator_retained(self):

        self.assertIs(

            self.factory.drive_enumerator,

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

        factory = DriveHubEnvironmentFactory(

            drive_enumerator=self.enumerator,

            environment_builder=self.builder
        )

        self.assertIs(

            factory.renderer_factory,

            DriveHubRenderer
        )


    def test_information_provider_optional(self):

        self.assertIsNone(
            self.factory.drive_information_provider
        )


    def test_information_provider_retained(self):

        self.enable_information_provider()

        self.assertIs(

            self.factory.drive_information_provider,

            self.information_provider
        )


    def test_constructor_does_not_allocate_resources(self):

        self.enable_information_provider()

        self.enumerator.enumerate.assert_not_called()

        self.information_provider.enrich_snapshot.assert_not_called()

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_create_drive_hub_environment(self):

        environment = self.create_environment()

        self.assertIsInstance(

            environment,

            DriveHubEnvironment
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


    def test_enumerator_called_without_path(self):

        self.create_environment()

        self.enumerator.enumerate.assert_called_once_with()


    def test_builder_receives_original_snapshot(self):

        self.create_environment()

        self.builder.build.assert_called_once_with(
            self.snapshot
        )


    def test_snapshot_retained_without_enrichment(self):

        environment = self.create_environment()

        self.assertIs(

            environment.snapshot,

            self.snapshot
        )


    def test_information_provider_receives_snapshot(self):

        self.enable_information_provider()

        self.create_environment()

        self.information_provider.enrich_snapshot.assert_called_once_with(
            self.snapshot
        )


    def test_builder_receives_enriched_snapshot(self):

        self.enable_information_provider()

        enriched_snapshot = replace(
            self.snapshot
        )

        self.information_provider.enrich_snapshot.return_value = (
            enriched_snapshot
        )

        self.create_environment()

        self.builder.build.assert_called_once_with(
            enriched_snapshot
        )

        actual_snapshot = (
            self.builder.build.call_args.args[0]
        )

        self.assertIs(

            actual_snapshot,

            enriched_snapshot
        )


    def test_enriched_snapshot_retained(self):

        self.enable_information_provider()

        enriched_snapshot = replace(
            self.snapshot
        )

        self.information_provider.enrich_snapshot.return_value = (
            enriched_snapshot
        )

        environment = self.create_environment()

        self.assertIs(

            environment.snapshot,

            enriched_snapshot
        )


    def test_enrichment_warnings_retained(self):

        self.enable_information_provider()

        warning = FilesystemWarning(

            path="D:\\",

            operation="volume_information",

            message="Volume information unavailable."
        )

        enriched_snapshot = replace(

            self.snapshot,

            warnings=(warning,)
        )

        self.information_provider.enrich_snapshot.return_value = (
            enriched_snapshot
        )

        environment = self.create_environment()

        self.assertTrue(
            environment.snapshot.has_warnings
        )

        self.assertEqual(

            environment.snapshot.warnings,

            (warning,)
        )

        self.assertTrue(
            environment.is_materialised
        )


    def test_construction_order(self):

        self.enable_information_provider()

        operations = []

        def enumerate_drives():

            operations.append(
                "enumerate"
            )

            return self.snapshot

        def enrich_snapshot(snapshot):

            operations.append(
                "enrich"
            )

            return snapshot

        def build(snapshot):

            operations.append(
                "build"
            )

            return self.layout

        def create_renderer(parent):

            operations.append(
                "renderer"
            )

            return self.create_renderer(
                parent
            )

        self.enumerator.enumerate.side_effect = (
            enumerate_drives
        )

        self.information_provider.enrich_snapshot.side_effect = (
            enrich_snapshot
        )

        self.builder.build.side_effect = build

        self.renderer_factory.side_effect = (
            create_renderer
        )

        self.create_environment()

        self.assertEqual(

            operations,

            [

                "enumerate",

                "enrich",

                "build",

                "renderer"
            ]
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

            return original_factory(
                parent
            )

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


    def test_invalid_location_type_rejected(self):

        locations = (

            None,

            "Drive Hub",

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


    def test_directory_location_rejected(self):

        location = EnvironmentLocation.directory(
            "C:\\"
        )

        with self.assertRaises(ValueError):

            self.factory.create(

                parent=self.root,

                location=location
            )

        self.enumerator.enumerate.assert_not_called()

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()


    def test_enumeration_failure(self):

        self.enable_information_provider()

        exception = DriveEnumerationError(

            original_exception=OSError(
                "Drive enumeration failed."
            )
        )

        self.enumerator.enumerate.side_effect = (
            exception
        )

        with self.assertRaises(
            DriveEnumerationError
        ) as context:

            self.create_environment()

        self.assertIs(

            context.exception,

            exception
        )

        self.information_provider.enrich_snapshot.assert_not_called()

        self.builder.build.assert_not_called()

        self.renderer_factory.assert_not_called()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_enrichment_failure(self):

        self.enable_information_provider()

        exception = RuntimeError(
            "Drive information enrichment failed."
        )

        self.information_provider.enrich_snapshot.side_effect = (
            exception
        )

        with self.assertRaises(RuntimeError) as context:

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
            "Materialisation failed."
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

        exception = RuntimeError(
            "Environment construction failed."
        )

        with patch(

            "environment.drive_hub_environment_factory.DriveHubEnvironment",

            side_effect=exception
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


    def test_each_creation_enumerates_drives(self):

        self.create_environment()

        self.create_environment()

        self.assertEqual(

            self.enumerator.enumerate.call_count,

            2
        )


    def test_each_creation_enriches_snapshot(self):

        self.enable_information_provider()

        self.create_environment()

        self.create_environment()

        self.assertEqual(

            self.information_provider.enrich_snapshot.call_count,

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


class DriveHubEnvironmentFactoryIntegrationTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.location = EnvironmentLocation.drive_hub()

        self.filesystem = SyntheticDriveFilesystem()

        self.enumerator = Mock()

        self.layout_engine = DriveHubLayoutEngine()

        self.builder = DriveHubEnvironmentBuilder(
            layout_engine=self.layout_engine
        )

        self.factory = DriveHubEnvironmentFactory(

            drive_enumerator=self.enumerator,

            environment_builder=self.builder
        )

        self.environments = []


    def tearDown(self):

        try:

            for environment in self.environments:

                environment.destroy()

        finally:

            self.root.removeNode()


    def create_environment(
        self,
        drive_count
    ):

        snapshot = self.filesystem.create_snapshot(
            drive_count
        )

        self.enumerator.enumerate.return_value = (
            snapshot
        )

        environment = self.factory.create(

            parent=self.root,

            location=self.location
        )

        self.environments.append(
            environment
        )

        return environment


    def test_empty_drive_hub(self):

        environment = self.create_environment(
            0
        )

        self.assertTrue(
            environment.snapshot.is_empty
        )

        self.assertTrue(
            environment.layout.is_empty
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )

        self.assertEqual(

            environment.get_directory_gateways(),

            ()
        )


    def test_single_drive_hub(self):

        environment = self.create_environment(
            1
        )

        self.assertEqual(

            environment.snapshot.drive_count,

            1
        )

        self.assertEqual(

            environment.layout.gateway_count,

            1
        )

        self.assertEqual(

            len(environment.get_directory_gateways()),

            1
        )


    def test_six_drive_hub(self):

        environment = self.create_environment(
            6
        )

        self.assertEqual(

            environment.snapshot.drive_count,

            6
        )

        self.assertEqual(

            environment.layout.gateway_count,

            6
        )

        self.assertEqual(

            len(environment.get_directory_gateways()),

            6
        )


    def test_maximum_drive_hub(self):

        environment = self.create_environment(
            26
        )

        self.assertEqual(

            environment.snapshot.drive_count,

            26
        )

        self.assertEqual(

            environment.layout.gateway_count,

            26
        )

        self.assertEqual(

            len(environment.get_directory_gateways()),

            26
        )


    def test_environment_uses_real_renderer(self):

        environment = self.create_environment(
            1
        )

        self.assertIsInstance(

            environment.renderer,

            DriveHubRenderer
        )

        self.assertTrue(
            environment.renderer.is_materialised
        )


    def test_environment_initially_hidden(self):

        environment = self.create_environment(
            6
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )

        self.assertTrue(
            environment.container.isHidden()
        )


    def test_environment_activation(self):

        environment = self.create_environment(
            6
        )

        environment.show()

        self.assertTrue(
            environment.is_visible
        )

        self.assertFalse(
            environment.container.isHidden()
        )


    def test_environment_destruction(self):

        environment = self.create_environment(
            6
        )

        environment.destroy()

        self.assertTrue(
            environment.destroyed
        )

        self.assertFalse(
            environment.renderer.is_materialised
        )

        self.assertTrue(
            environment.container.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_changed_drive_inventory_preserves_location(self):

        first = self.create_environment(
            1
        )

        second = self.create_environment(
            6
        )

        self.assertEqual(

            first.location,

            second.location
        )

        self.assertNotEqual(

            first.snapshot.drive_count,

            second.snapshot.drive_count
        )

        self.assertNotEqual(

            first.layout.gateway_count,

            second.layout.gateway_count
        )


    def test_multiple_environments_are_independent(self):

        first = self.create_environment(
            1
        )

        first.show()

        second = self.create_environment(
            6
        )

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            second.is_visible
        )

        self.assertEqual(

            self.root.getNumChildren(),

            2
        )

        first.destroy()

        second.show()

        self.assertTrue(
            second.is_visible
        )

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )