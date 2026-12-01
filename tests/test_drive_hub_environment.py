import unittest

from datetime import datetime

from types import SimpleNamespace

from unittest.mock import Mock

from panda3d.core import NodePath

from environment.environment import Environment

from environment.drive_hub_environment import DriveHubEnvironment

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType

from models.drive_snapshot import DriveSnapshot

from filesystem.synthetic_drive_filesystem import (
    SyntheticDriveFilesystem
)

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from layout.drive_hub_layout_engine import DriveHubLayoutEngine

from rendering.drive_hub_renderer import DriveHubRenderer


class DriveHubEnvironmentTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.container = self.root.attachNewNode(
            "environment_container"
        )

        self.snapshot = DriveSnapshot(

            enumerated_at=datetime(
                2026,
                11,
                29,
                10,
                0
            )
        )

        self.layout = SimpleNamespace()

        self.renderer = Mock()

        self.renderer.is_materialised = True

        self.renderer.get_directory_gateways.return_value = ()

        self.environment = DriveHubEnvironment(

            snapshot=self.snapshot,

            layout=self.layout,

            renderer=self.renderer,

            container=self.container
        )


    def tearDown(self):

        try:

            self.environment.destroy()

        finally:

            self.root.removeNode()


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

            EnvironmentType.DRIVE_HUB
        )


    def test_environment_location_identity(self):

        expected = EnvironmentLocation.drive_hub()

        self.assertEqual(

            self.environment.location,

            expected
        )


    def test_environment_location_is_drive_hub(self):

        self.assertTrue(
            self.environment.location.is_drive_hub
        )

        self.assertFalse(
            self.environment.location.is_directory
        )


    def test_environment_location_has_no_directory_path(self):

        self.assertIsNone(
            self.environment.location.directory_path
        )


    def test_environment_location_has_no_identity_path(self):

        self.assertIsNone(
            self.environment.location.identity_path
        )


    def test_environment_location_display_name(self):

        self.assertEqual(

            self.environment.location.display_name,

            "Drive Hub"
        )


    def test_environment_location_is_read_only(self):

        with self.assertRaises(AttributeError):

            self.environment.location = (
                EnvironmentLocation.directory(
                    "C:\\"
                )
            )


    def test_snapshot_retained(self):

        self.assertIs(

            self.environment.snapshot,

            self.snapshot
        )


    def test_layout_retained(self):

        self.assertIs(

            self.environment.layout,

            self.layout
        )


    def test_renderer_retained(self):

        self.assertIs(

            self.environment.renderer,

            self.renderer
        )


    def test_container_retained(self):

        self.assertIs(

            self.environment.container,

            self.container
        )


    def test_constructor_does_not_materialise_renderer(self):

        self.renderer.create.assert_not_called()


    def test_constructor_does_not_change_visibility(self):

        container = self.root.attachNewNode(
            "hidden_environment_container"
        )

        container.hide()

        renderer = Mock()

        renderer.is_materialised = True

        environment = DriveHubEnvironment(

            snapshot=self.snapshot,

            layout=self.layout,

            renderer=renderer,

            container=container
        )

        try:

            self.assertTrue(
                container.isHidden()
            )

            self.assertFalse(
                environment.is_visible
            )

            self.assertTrue(
                environment.is_materialised
            )

        finally:

            environment.destroy()


    def test_materialised_environment(self):

        self.assertTrue(
            self.environment.is_materialised
        )


    def test_unmaterialised_environment(self):

        self.renderer.is_materialised = False

        self.assertFalse(
            self.environment.is_materialised
        )


    def test_hide_environment(self):

        self.environment.hide()

        self.assertFalse(
            self.environment.is_visible
        )

        self.assertTrue(
            self.environment.is_materialised
        )


    def test_show_environment(self):

        self.environment.hide()

        self.environment.show()

        self.assertTrue(
            self.environment.is_visible
        )


    def test_show_unmaterialised_environment_rejected(self):

        self.renderer.is_materialised = False

        with self.assertRaises(RuntimeError):

            self.environment.show()


    def test_drive_gateways_exposed(self):

        gateways = (

            object(),

            object(),

            object()
        )

        self.renderer.get_directory_gateways.return_value = (
            gateways
        )

        result = self.environment.get_directory_gateways()

        self.assertIs(

            result,

            gateways
        )

        self.renderer.get_directory_gateways.assert_called_once_with()


    def test_unmaterialised_environment_gateways(self):

        self.renderer.is_materialised = False

        self.assertEqual(

            self.environment.get_directory_gateways(),

            ()
        )

        self.renderer.get_directory_gateways.assert_not_called()


    def test_hidden_environment_retains_gateways(self):

        gateways = (

            object(),

            object()
        )

        self.renderer.get_directory_gateways.return_value = (
            gateways
        )

        self.environment.hide()

        self.assertEqual(

            self.environment.get_directory_gateways(),

            gateways
        )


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

        self.renderer.destroy.assert_called_once_with()


    def test_repeated_destruction(self):

        self.environment.destroy()

        self.environment.destroy()

        self.renderer.destroy.assert_called_once_with()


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


    def test_location_retained_after_destruction(self):

        location = self.environment.location

        self.environment.destroy()

        self.assertIs(

            self.environment.location,

            location
        )


    def test_distinct_instances_share_location_identity(self):

        container = self.root.attachNewNode(
            "second_environment_container"
        )

        renderer = Mock()

        renderer.is_materialised = True

        snapshot = DriveSnapshot(

            enumerated_at=datetime(
                2026,
                11,
                29,
                11,
                0
            )
        )

        environment = DriveHubEnvironment(

            snapshot=snapshot,

            layout=SimpleNamespace(),

            renderer=renderer,

            container=container
        )

        try:

            self.assertIsNot(

                self.environment,

                environment
            )

            self.assertIsNot(

                self.environment.snapshot,

                environment.snapshot
            )

            self.assertEqual(

                self.environment.location,

                environment.location
            )

        finally:

            environment.destroy()


class DriveHubEnvironmentIntegrationTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.filesystem = SyntheticDriveFilesystem()

        self.layout_engine = DriveHubLayoutEngine()

        self.builder = DriveHubEnvironmentBuilder(
            layout_engine=self.layout_engine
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

        layout = self.builder.build(
            snapshot
        )

        container = self.root.attachNewNode(
            "environment_container"
        )

        container.hide()

        renderer = None

        try:

            renderer = DriveHubRenderer(
                parent=container
            )

            renderer.create(
                layout
            )

            environment = DriveHubEnvironment(

                snapshot=snapshot,

                layout=layout,

                renderer=renderer,

                container=container
            )

        except Exception:

            try:

                if renderer is not None:

                    renderer.destroy()

            finally:

                container.removeNode()

            raise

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


    def test_prepared_environment_is_hidden(self):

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


    def test_show_prepared_environment(self):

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


    def test_hide_visible_environment(self):

        environment = self.create_environment(
            6
        )

        environment.show()

        environment.hide()

        self.assertFalse(
            environment.is_visible
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertEqual(

            len(environment.get_directory_gateways()),

            6
        )


    def test_gateways_match_renderer_gateways(self):

        environment = self.create_environment(
            6
        )

        expected = environment.renderer.get_drive_gateways()

        self.assertEqual(

            environment.get_directory_gateways(),

            expected
        )


    def test_destroy_materialised_environment(self):

        environment = self.create_environment(
            6
        )

        environment.destroy()

        self.assertTrue(
            environment.destroyed
        )

        self.assertFalse(
            environment.is_materialised
        )

        self.assertFalse(
            environment.renderer.is_materialised
        )

        self.assertTrue(
            environment.container.isEmpty()
        )

        self.assertEqual(

            environment.renderer.drive_gateway_count,

            0
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_destroy_preserves_unrelated_scene_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        environment = self.create_environment(
            6
        )

        environment.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_multiple_environments_are_independent(self):

        first = self.create_environment(
            1
        )

        second = self.create_environment(
            6
        )

        first.show()

        self.assertTrue(
            first.is_visible
        )

        self.assertFalse(
            second.is_visible
        )

        self.assertEqual(

            first.location,

            second.location
        )

        self.assertEqual(

            len(first.get_directory_gateways()),

            1
        )

        self.assertEqual(

            len(second.get_directory_gateways()),

            6
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        second.show()

        self.assertTrue(
            second.is_visible
        )


    def test_environment_location_independent_of_drive_count(self):

        counts = (

            0,

            1,

            6,

            26
        )

        expected = EnvironmentLocation.drive_hub()

        for count in counts:

            with self.subTest(drive_count=count):

                environment = self.create_environment(
                    count
                )

                try:

                    self.assertEqual(

                        environment.location,

                        expected
                    )

                finally:

                    environment.destroy()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )