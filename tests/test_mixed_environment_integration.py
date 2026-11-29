import unittest

from datetime import datetime

from unittest.mock import Mock
from unittest.mock import patch

from panda3d.core import NodePath

from base_explorer_app import BaseExplorerApp

from environment.environment_manager import EnvironmentManager

from environment.directory_environment import DirectoryEnvironment

from environment.drive_hub_environment import DriveHubEnvironment

from environment.directory_environment_factory import (
    DirectoryEnvironmentFactory
)

from environment.drive_hub_environment_factory import (
    DriveHubEnvironmentFactory
)

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from filesystem.synthetic_drive_filesystem import (
    SyntheticDriveFilesystem
)

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)

from layout.drive_hub_layout_engine import DriveHubLayoutEngine

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType

from models.directory_snapshot import DirectorySnapshot

from models.directory_metadata import DirectoryMetadata

from models.file_metadata import FileMetadata

from rendering.environment_renderer import EnvironmentRenderer

from rendering.drive_hub_renderer import DriveHubRenderer

from models.gateway_type import GatewayType


class MixedEnvironmentIntegrationTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.timestamp = datetime(
            2026,
            11,
            29,
            10,
            0
        )

        self.hub_location = EnvironmentLocation.drive_hub()

        self.root_location = EnvironmentLocation.directory(
            "C:\\"
        )

        self.child_location = EnvironmentLocation.directory(
            r"C:\Projects"
        )

        self.root_snapshot = self.create_root_snapshot()

        self.child_snapshot = self.create_child_snapshot()

        self.directory_snapshots = {

            self.root_location: self.root_snapshot,

            self.child_location: self.child_snapshot
        }

        self.directory_enumerator = Mock()

        self.directory_enumerator.enumerate.side_effect = (
            self.enumerate_directory
        )

        self.drive_filesystem = SyntheticDriveFilesystem()

        self.drive_snapshot = self.drive_filesystem.create_snapshot(
            3
        )

        self.drive_enumerator = Mock()

        self.drive_enumerator.enumerate.side_effect = (
            self.enumerate_drives
        )

        self.directory_layout_engine = (
            BaseExplorerApp.create_layout_engine(self)
        )

        self.drive_layout_engine = DriveHubLayoutEngine()

        self.directory_builder = DirectoryEnvironmentBuilder(
            layout_engine=self.directory_layout_engine
        )

        self.drive_builder = DriveHubEnvironmentBuilder(
            layout_engine=self.drive_layout_engine
        )

        self.directory_factory = DirectoryEnvironmentFactory(

            directory_enumerator=self.directory_enumerator,

            environment_builder=self.directory_builder
        )

        self.drive_factory = DriveHubEnvironmentFactory(

            drive_enumerator=self.drive_enumerator,

            environment_builder=self.drive_builder
        )

        self.manager = EnvironmentManager(

            parent=self.root,

            factories={

                EnvironmentType.DIRECTORY: self.directory_factory,

                EnvironmentType.DRIVE_HUB: self.drive_factory
            }
        )


    def tearDown(self):

        try:

            self.manager.destroy()

        finally:

            self.root.removeNode()


    def create_root_snapshot(self):

        file = FileMetadata(

            name="readme.txt",

            size_bytes=4096,

            created_at=self.timestamp,

            modified_at=self.timestamp,

            absolute_path=r"C:\readme.txt"
        )

        directory = DirectoryMetadata(

            name="Projects",

            absolute_path=r"C:\Projects",

            created_at=self.timestamp,

            modified_at=self.timestamp
        )

        snapshot = DirectorySnapshot(

            directory_path="C:\\",

            parent_path=None,

            enumerated_at=self.timestamp,

            files=(file,),

            directories=(directory,)
        )

        return snapshot


    def create_child_snapshot(self):

        file = FileMetadata(

            name="project.py",

            size_bytes=8192,

            created_at=self.timestamp,

            modified_at=self.timestamp,

            absolute_path=r"C:\Projects\project.py"
        )

        snapshot = DirectorySnapshot(

            directory_path=r"C:\Projects",

            parent_path="C:\\",

            enumerated_at=self.timestamp,

            files=(file,)
        )

        return snapshot


    def enumerate_directory(
        self,
        directory_path
    ):

        location = EnvironmentLocation.directory(
            directory_path
        )

        snapshot = self.directory_snapshots.get(
            location
        )

        if snapshot is None:

            raise DirectoryEnumerationError(

                directory_path=directory_path,

                original_exception=FileNotFoundError(
                    directory_path
                )
            )

        return snapshot


    def enumerate_drives(self):

        return self.drive_snapshot


    def get_transition_pairs(self):

        pairs = (

            (
                self.root_location,
                self.child_location
            ),

            (
                self.root_location,
                self.hub_location
            ),

            (
                self.hub_location,
                self.root_location
            ),

            (
                self.hub_location,
                self.hub_location
            )
        )

        return pairs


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

        self.assertFalse(
            self.manager.preparation_in_progress
        )

        self.assertFalse(
            self.manager.replacement_committed
        )

        self.assertIsNone(
            self.manager.pending_environment
        )

        self.assertIsNone(
            self.manager.previous_environment
        )


    def assert_active_environment(
        self,
        environment
    ):

        self.assertIs(

            self.manager.active_environment,

            environment
        )

        self.assertEqual(

            self.manager.active_location,

            environment.location
        )

        self.assertTrue(
            self.manager.has_active_environment
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertTrue(
            environment.is_visible
        )

        self.assertFalse(
            environment.destroyed
        )

        self.assertFalse(
            environment.container.isEmpty()
        )

        self.assertEqual(

            environment.container.getParent(),

            self.manager.node
        )

        self.assertEqual(

            self.manager.get_directory_gateways(),

            environment.get_directory_gateways()
        )


    def assert_destroyed_environment(
        self,
        environment
    ):

        self.assertTrue(
            environment.destroyed
        )

        self.assertFalse(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )

        self.assertFalse(
            environment.renderer.is_materialised
        )

        self.assertTrue(
            environment.container.isEmpty()
        )

        self.assertEqual(

            environment.get_directory_gateways(),

            ()
        )

        self.assertEqual(

            environment.renderer.file_monolith_count,

            0
        )

        self.assertEqual(

            environment.renderer.directory_gateway_count,

            0
        )


    def assert_stable_environment(
        self,
        environment
    ):

        self.assert_active_environment(
            environment
        )

        self.assert_no_pending_replacement()

        self.assertEqual(

            self.manager.node.getNumChildren(),

            1
        )


    def assert_environment_type(
        self,
        environment,
        location
    ):

        self.assertEqual(

            environment.location,

            location
        )

        if location.is_directory:

            self.assertIsInstance(

                environment,

                DirectoryEnvironment
            )

            self.assertIsInstance(

                environment.renderer,

                EnvironmentRenderer
            )

        else:

            self.assertIsInstance(

                environment,

                DriveHubEnvironment
            )

            self.assertIsInstance(

                environment.renderer,

                DriveHubRenderer
            )


    def test_initial_directory_environment(self):

        environment = self.manager.load_environment(
            self.root_location
        )

        self.assert_environment_type(

            environment,

            self.root_location
        )

        self.assertIs(

            environment.snapshot,

            self.root_snapshot
        )

        self.assertEqual(

            environment.renderer.file_monolith_count,

            1
        )

        gateways = environment.get_directory_gateways()

        self.assertEqual(

            len(gateways),

            2
        )

        gateways_by_type = {

            gateway.metadata.gateway_type: gateway

            for gateway in gateways
        }

        self.assertEqual(

            set(gateways_by_type),

            {
                GatewayType.DRIVE_HUB,
                GatewayType.CHILD_DIRECTORY
            }
        )

        drive_hub = gateways_by_type[
            GatewayType.DRIVE_HUB
        ]

        child = gateways_by_type[
            GatewayType.CHILD_DIRECTORY
        ]

        self.assertEqual(

            drive_hub.metadata.name,

            "Drive Hub"
        )

        self.assertIsNone(
            drive_hub.metadata.destination_path
        )

        self.assertEqual(

            drive_hub.metadata.destination_location,

            self.hub_location
        )

        self.assertEqual(

            child.metadata.name,

            "Projects"
        )

        self.assertEqual(

            child.metadata.destination_location,

            self.child_location
        )

        self.assertFalse(
            environment.snapshot.has_parent
        )

        self.assert_stable_environment(
            environment
        )

        self.drive_enumerator.enumerate.assert_not_called()


    def test_initial_drive_hub_environment(self):

        environment = self.manager.load_environment(
            self.hub_location
        )

        self.assert_environment_type(

            environment,

            self.hub_location
        )

        self.assertIs(

            environment.snapshot,

            self.drive_snapshot
        )

        self.assertEqual(

            environment.renderer.drive_gateway_count,

            3
        )

        self.assertEqual(

            environment.renderer.file_monolith_count,

            0
        )

        self.assert_stable_environment(
            environment
        )

        self.directory_enumerator.enumerate.assert_not_called()


    def test_directory_to_directory(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        replacement = self.manager.load_environment(
            self.child_location
        )

        self.assert_environment_type(

            replacement,

            self.child_location
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_directory_to_drive_hub(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        replacement = self.manager.load_environment(
            self.hub_location
        )

        self.assert_environment_type(

            replacement,

            self.hub_location
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_drive_hub_to_directory(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        replacement = self.manager.load_environment(
            self.root_location
        )

        self.assert_environment_type(

            replacement,

            self.root_location
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_drive_hub_to_drive_hub(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        replacement = self.manager.load_environment(
            self.hub_location
        )

        self.assertIsNot(

            previous,

            replacement
        )

        self.assert_environment_type(

            replacement,

            self.hub_location
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_prepare_all_transition_combinations(self):

        for source, destination in self.get_transition_pairs():

            with self.subTest(

                source=source,

                destination=destination
            ):

                previous = self.manager.load_environment(
                    source
                )

                gateways = previous.get_directory_gateways()

                replacement = self.manager.prepare_environment(
                    destination
                )

                self.assert_active_environment(
                    previous
                )

                self.assert_environment_type(

                    replacement,

                    destination
                )

                self.assertIs(

                    self.manager.previous_environment,

                    previous
                )

                self.assertIs(

                    self.manager.pending_environment,

                    replacement
                )

                self.assertTrue(
                    replacement.is_materialised
                )

                self.assertFalse(
                    replacement.is_visible
                )

                self.assertFalse(
                    replacement.destroyed
                )

                self.assertTrue(
                    self.manager.has_pending_replacement
                )

                self.assertFalse(
                    self.manager.has_committed_replacement
                )

                self.assertEqual(

                    self.manager.get_directory_gateways(),

                    gateways
                )

                self.assertEqual(

                    self.manager.node.getNumChildren(),

                    2
                )

                self.manager.rollback_replacement()

                self.assert_destroyed_environment(
                    replacement
                )

                self.assert_stable_environment(
                    previous
                )


    def test_commit_all_transition_combinations(self):

        for source, destination in self.get_transition_pairs():

            with self.subTest(

                source=source,

                destination=destination
            ):

                previous = self.manager.load_environment(
                    source
                )

                replacement = self.manager.prepare_environment(
                    destination
                )

                result = self.manager.commit_replacement()

                self.assertIs(

                    result,

                    replacement
                )

                self.assert_active_environment(
                    replacement
                )

                self.assertTrue(
                    previous.is_materialised
                )

                self.assertFalse(
                    previous.is_visible
                )

                self.assertFalse(
                    previous.destroyed
                )

                self.assertTrue(
                    self.manager.has_committed_replacement
                )

                self.assertEqual(

                    self.manager.node.getNumChildren(),

                    2
                )

                self.manager.finalise_replacement()

                self.assert_destroyed_environment(
                    previous
                )

                self.assert_stable_environment(
                    replacement
                )


    def test_rollback_all_committed_transition_combinations(self):

        for source, destination in self.get_transition_pairs():

            with self.subTest(

                source=source,

                destination=destination
            ):

                previous = self.manager.load_environment(
                    source
                )

                previous_gateways = (
                    previous.get_directory_gateways()
                )

                replacement = self.manager.prepare_environment(
                    destination
                )

                self.manager.commit_replacement()

                result = self.manager.rollback_replacement()

                self.assertIs(

                    result,

                    previous
                )

                self.assert_destroyed_environment(
                    replacement
                )

                self.assert_stable_environment(
                    previous
                )

                self.assertEqual(

                    self.manager.get_directory_gateways(),

                    previous_gateways
                )


    def test_directory_reload(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        replacement = self.manager.reload_environment()

        self.assertIsNot(

            previous,

            replacement
        )

        self.assertIsNot(

            previous.renderer,

            replacement.renderer
        )

        self.assertEqual(

            previous.location,

            replacement.location
        )

        self.assertEqual(

            self.directory_enumerator.enumerate.call_count,

            2
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_drive_hub_reload_with_changed_drive_count(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        self.assertEqual(

            previous.renderer.drive_gateway_count,

            3
        )

        self.drive_snapshot = (
            self.drive_filesystem.create_snapshot(6)
        )

        replacement = self.manager.reload_environment()

        self.assertEqual(

            replacement.snapshot.drive_count,

            6
        )

        self.assertEqual(

            replacement.renderer.drive_gateway_count,

            6
        )

        self.assertEqual(

            previous.location,

            replacement.location
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_drive_hub_reload_to_empty_snapshot(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        self.drive_snapshot = (
            self.drive_filesystem.create_snapshot(0)
        )

        replacement = self.manager.reload_environment()

        self.assertTrue(
            replacement.snapshot.is_empty
        )

        self.assertTrue(
            replacement.layout.is_empty
        )

        self.assertEqual(

            self.manager.get_directory_gateways(),

            ()
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_directory_enumeration_failure_preserves_hub(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        destination = EnvironmentLocation.directory(
            r"C:\MissingDirectory"
        )

        with self.assertRaises(DirectoryEnumerationError):

            self.manager.load_environment(
                destination
            )

        self.assert_stable_environment(
            previous
        )


    def test_drive_enumeration_failure_preserves_directory(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        exception = DriveEnumerationError(

            original_exception=OSError(
                "Drive enumeration failed."
            )
        )

        self.drive_enumerator.enumerate.side_effect = (
            exception
        )

        with self.assertRaises(DriveEnumerationError) as context:

            self.manager.load_environment(
                self.hub_location
            )

        self.assertIs(

            context.exception,

            exception
        )

        self.assert_stable_environment(
            previous
        )


    def test_directory_layout_failure_preserves_hub(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        exception = RuntimeError(
            "Directory layout construction failed."
        )

        with patch.object(

            self.directory_builder,

            "build",

            side_effect=exception
        ):

            with self.assertRaises(RuntimeError) as context:

                self.manager.load_environment(
                    self.root_location
                )

        self.assertIs(

            context.exception,

            exception
        )

        self.assert_stable_environment(
            previous
        )


    def test_drive_layout_failure_preserves_directory(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        exception = RuntimeError(
            "Drive layout construction failed."
        )

        with patch.object(

            self.drive_builder,

            "build",

            side_effect=exception
        ):

            with self.assertRaises(RuntimeError) as context:

                self.manager.load_environment(
                    self.hub_location
                )

        self.assertIs(

            context.exception,

            exception
        )

        self.assert_stable_environment(
            previous
        )


    def assert_materialisation_failure(
        self,
        source,
        destination,
        factory
    ):

        previous = self.manager.load_environment(
            source
        )

        original_factory = factory.renderer_factory

        renderers = []

        exception = RuntimeError(
            "Renderer materialisation failed."
        )

        def create_renderer(parent):

            renderer = original_factory(
                parent=parent
            )

            original_create = renderer.create

            renderers.append(
                renderer
            )

            def create(layout):

                original_create(
                    layout
                )

                self.assertTrue(
                    renderer.is_materialised
                )

                self.assertTrue(
                    parent.isHidden()
                )

                self.assertTrue(
                    previous.is_visible
                )

                raise exception

            renderer.create = create

            return renderer

        with patch.object(

            factory,

            "renderer_factory",

            side_effect=create_renderer
        ):

            with self.assertRaises(RuntimeError) as context:

                self.manager.load_environment(
                    destination
                )

        self.assertIs(

            context.exception,

            exception
        )

        self.assertEqual(

            len(renderers),

            1
        )

        renderer = renderers[0]

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertTrue(
            renderer.parent.isEmpty()
        )

        self.assertEqual(

            renderer.file_monolith_count,

            0
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            0
        )

        self.assert_stable_environment(
            previous
        )

        # Construction must remain possible after
        # releasing the failed destination.

        replacement = self.manager.load_environment(
            destination
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_directory_materialisation_failure_preserves_hub(self):

        self.assert_materialisation_failure(

            source=self.hub_location,

            destination=self.root_location,

            factory=self.directory_factory
        )


    def test_drive_materialisation_failure_preserves_directory(self):

        self.assert_materialisation_failure(

            source=self.root_location,

            destination=self.hub_location,

            factory=self.drive_factory
        )


    def assert_commit_failure(
        self,
        source,
        destination
    ):

        previous = self.manager.load_environment(
            source
        )

        previous_gateways = (
            previous.get_directory_gateways()
        )

        replacement = self.manager.prepare_environment(
            destination
        )

        exception = RuntimeError(
            "Destination activation failed."
        )

        with patch.object(

            replacement,

            "show",

            side_effect=exception
        ):

            with self.assertRaises(RuntimeError) as context:

                self.manager.commit_replacement()

        self.assertIs(

            context.exception,

            exception
        )

        self.assert_destroyed_environment(
            replacement
        )

        self.assert_stable_environment(
            previous
        )

        self.assertEqual(

            self.manager.get_directory_gateways(),

            previous_gateways
        )


    def test_directory_commit_failure_preserves_hub(self):

        self.assert_commit_failure(

            source=self.hub_location,

            destination=self.root_location
        )


    def test_drive_hub_commit_failure_preserves_directory(self):

        self.assert_commit_failure(

            source=self.root_location,

            destination=self.hub_location
        )


    def test_drive_information_provider_integration(self):

        basic_snapshot = self.drive_filesystem.create_snapshot(
            1
        )

        enriched_snapshot = self.drive_filesystem.create_snapshot(
            1
        )

        provider = Mock()

        provider.enrich_snapshot.return_value = (
            enriched_snapshot
        )

        self.drive_snapshot = basic_snapshot

        self.drive_factory.drive_information_provider = (
            provider
        )

        environment = self.manager.load_environment(
            self.hub_location
        )

        provider.enrich_snapshot.assert_called_once_with(
            basic_snapshot
        )

        self.assertIs(

            environment.snapshot,

            enriched_snapshot
        )

        self.assert_stable_environment(
            environment
        )


    def test_drive_information_failure_preserves_directory(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        provider = Mock()

        exception = RuntimeError(
            "Drive information retrieval failed."
        )

        provider.enrich_snapshot.side_effect = (
            exception
        )

        self.drive_factory.drive_information_provider = (
            provider
        )

        with self.assertRaises(RuntimeError) as context:

            self.manager.load_environment(
                self.hub_location
            )

        self.assertIs(

            context.exception,

            exception
        )

        self.assert_stable_environment(
            previous
        )


    def test_mismatched_directory_snapshot_preserves_hub(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        self.directory_enumerator.enumerate.side_effect = None

        self.directory_enumerator.enumerate.return_value = (
            self.child_snapshot
        )

        with self.assertRaisesRegex(

            ValueError,

            "incorrect location"
        ):

            self.manager.load_environment(
                self.root_location
            )

        self.assert_stable_environment(
            previous
        )


    def test_repeated_mixed_environment_transitions(self):

        locations = (

            self.hub_location,

            self.root_location,

            self.child_location,

            self.root_location,

            self.hub_location,

            self.root_location,

            self.hub_location
        )

        previous = None

        released = []

        for location in locations:

            environment = self.manager.load_environment(
                location
            )

            self.assert_environment_type(

                environment,

                location
            )

            self.assert_stable_environment(
                environment
            )

            if previous is not None:

                released.append(
                    previous
                )

            for old_environment in released:

                self.assert_destroyed_environment(
                    old_environment
                )

            previous = environment


    def test_destroy_during_prepared_mixed_replacement(self):

        previous = self.manager.load_environment(
            self.hub_location
        )

        replacement = self.manager.prepare_environment(
            self.root_location
        )

        self.manager.destroy()

        self.assert_destroyed_environment(
            previous
        )

        self.assert_destroyed_environment(
            replacement
        )

        self.assertTrue(
            self.manager.destroyed
        )

        self.assertTrue(
            self.manager.node.isEmpty()
        )

        self.assertIsNone(
            self.manager.active_location
        )

        self.assert_no_pending_replacement()


    def test_destroy_during_committed_mixed_replacement(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        replacement = self.manager.prepare_environment(
            self.hub_location
        )

        self.manager.commit_replacement()

        self.manager.destroy()

        self.assert_destroyed_environment(
            previous
        )

        self.assert_destroyed_environment(
            replacement
        )

        self.assertTrue(
            self.manager.destroyed
        )

        self.assertTrue(
            self.manager.node.isEmpty()
        )

        self.assert_no_pending_replacement()


    def test_mixed_transitions_preserve_unrelated_scene_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        self.manager.load_environment(
            self.hub_location
        )

        self.manager.load_environment(
            self.root_location
        )

        self.manager.load_environment(
            self.hub_location
        )

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            2
        )

        self.manager.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )