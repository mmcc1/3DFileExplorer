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

from functools import partial

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)


class MixedEnvironmentIntegrationTests(unittest.TestCase):

    file_rendering_mode = FileRenderingMode.INDIVIDUAL

    gateway_structure_rendering_mode = (
        GatewayStructureRenderingMode.INDIVIDUAL
    )

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.EAGER
    )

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

        renderer_factory = partial(

            EnvironmentRenderer,

            file_rendering_mode=self.file_rendering_mode,

            gateway_structure_rendering_mode=(
                self.gateway_structure_rendering_mode
            ),

            gateway_signage_rendering_mode=(
                self.gateway_signage_rendering_mode
            )
        )

        self.directory_factory = DirectoryEnvironmentFactory(

            directory_enumerator=self.directory_enumerator,

            environment_builder=self.directory_builder,

            renderer_factory=renderer_factory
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



    def assert_rendering_configuration(
        self,
        environment
    ):

        renderer = environment.renderer

        if environment.location.is_drive_hub:

            self.assertIsInstance(
                renderer,
                DriveHubRenderer
            )

            for gateway in environment.get_directory_gateways():

                self.assertIsNotNone(
                    gateway.left_pillar
                )

                self.assertIsNotNone(
                    gateway.right_pillar
                )

                self.assertIsNotNone(
                    gateway.header
                )

                self.assertTrue(
                    gateway.is_signage_materialised
                )

                self.assertEqual(

                    gateway.is_signage_visible,

                    environment.is_visible
                )

            return

        self.assertIsInstance(
            renderer,
            EnvironmentRenderer
        )

        self.assertEqual(

            renderer.file_rendering_mode,

            self.file_rendering_mode
        )

        self.assertEqual(

            renderer.gateway_structure_rendering_mode,

            self.gateway_structure_rendering_mode
        )

        self.assertEqual(

            renderer.gateway_signage_rendering_mode,

            self.gateway_signage_rendering_mode
        )

        self.assertEqual(

            renderer.file_monolith_count,

            environment.snapshot.file_count
        )

        self.assert_file_rendering(
            environment
        )

        self.assert_gateway_structure_rendering(
            environment
        )

        self.assert_gateway_signage_rendering(
            environment
        )


    def assert_file_rendering(
        self,
        environment
    ):

        renderer = environment.renderer

        if self.file_rendering_mode == FileRenderingMode.BATCHED:

            self.assertTrue(
                renderer.uses_batched_file_rendering
            )

            self.assertIsNotNone(
                renderer.batched_file_renderer
            )

            self.assertTrue(
                renderer.batched_file_renderer.is_materialised
            )

            self.assertEqual(

                renderer.batched_file_renderer.materialised_file_count,

                environment.snapshot.file_count
            )

            self.assertEqual(

                len(renderer.file_monoliths),

                0
            )

            self.assertIsNone(
                renderer.file_monoliths_node
            )

        else:

            self.assertFalse(
                renderer.uses_batched_file_rendering
            )

            self.assertIsNone(
                renderer.batched_file_renderer
            )

            self.assertEqual(

                len(renderer.file_monoliths),

                environment.snapshot.file_count
            )


    def assert_gateway_structure_rendering(
        self,
        environment
    ):

        renderer = environment.renderer

        gateways = environment.get_directory_gateways()

        placements = (
            environment.layout.get_gateway_placements()
        )

        self.assertEqual(

            len(gateways),

            len(placements)
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            len(placements)
        )

        for gateway, placement in zip(
            gateways,
            placements
        ):

            self.assertIs(

                gateway.metadata,

                placement.metadata
            )

            self.assertEqual(

                gateway.position,

                placement.position
            )

            self.assertEqual(

                gateway.heading,

                placement.heading
            )

            self.assertIsNotNone(
                gateway.energy_field
            )

        if (
            self.gateway_structure_rendering_mode
            == GatewayStructureRenderingMode.BATCHED
        ):

            self.assert_batched_gateway_structures(
                environment
            )

        else:

            self.assert_individual_gateway_structures(
                environment
            )

    def assert_gateway_signage_rendering(
        self,
        environment
    ):

        renderer = environment.renderer

        gateways = environment.get_directory_gateways()

        if (
            self.gateway_signage_rendering_mode
            == GatewaySignageRenderingMode.DYNAMIC
        ):

            self.assertTrue(
                renderer.uses_dynamic_gateway_signage
            )

            manager = renderer.gateway_signage_manager

            if gateways:

                self.assertIsNotNone(
                    manager
                )

                self.assertFalse(
                    manager.is_destroyed
                )

                self.assertEqual(

                    manager.get_gateways(),

                    gateways
                )

                self.assertEqual(

                    manager.materialised_signage_count,

                    renderer.materialised_gateway_signage_count
                )

                self.assertLessEqual(

                    manager.materialised_signage_count,

                    manager.policy.maximum_materialised_signage
                )

            else:

                self.assertIsNone(
                    manager
                )

            for gateway in gateways:

                self.assertFalse(
                    gateway.include_signage
                )

                self.assertTrue(
                    gateway.has_signage_metadata
                )

                if gateway.is_signage_materialised:

                    self.assertIsNotNone(
                        gateway.signage
                    )

                    self.assertEqual(

                        gateway.is_signage_visible,

                        environment.is_visible
                    )

                else:

                    self.assertIsNone(
                        gateway.signage
                    )

                    self.assertFalse(
                        gateway.is_signage_visible
                    )

        else:

            self.assertFalse(
                renderer.uses_dynamic_gateway_signage
            )

            self.assertIsNone(
                renderer.gateway_signage_manager
            )

            self.assertEqual(

                renderer.materialised_gateway_signage_count,

                len(gateways)
            )

            for gateway in gateways:

                self.assertTrue(
                    gateway.include_signage
                )

                self.assertIsNotNone(
                    gateway.signage
                )

                self.assertTrue(
                    gateway.is_signage_materialised
                )

                self.assertEqual(

                    gateway.is_signage_visible,

                    environment.is_visible
                )


    def assert_individual_gateway_structures(
        self,
        environment
    ):

        renderer = environment.renderer

        self.assertFalse(
            renderer.uses_batched_gateway_structure_rendering
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        for gateway in environment.get_directory_gateways():

            self.assertTrue(
                gateway.include_structure
            )

            self.assertIsNotNone(
                gateway.left_pillar
            )

            self.assertIsNotNone(
                gateway.right_pillar
            )

            self.assertIsNotNone(
                gateway.header
            )


    def assert_batched_gateway_structures(
        self,
        environment
    ):

        renderer = environment.renderer

        self.assertTrue(
            renderer.uses_batched_gateway_structure_rendering
        )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        self.assertIsNotNone(
            structure_renderer
        )

        self.assertTrue(
            structure_renderer.is_materialised
        )

        self.assertEqual(

            structure_renderer.gateway_count,

            renderer.directory_gateway_count
        )

        self.assertEqual(

            structure_renderer.materialised_gateway_count,

            renderer.directory_gateway_count
        )

        self.assertEqual(

            structure_renderer.batch_renderer_count,

            structure_renderer.batch_count
        )

        expected_geometry_nodes = (

            structure_renderer.batch_count

            * 2
        )

        self.assertEqual(

            structure_renderer.geometry_node_count,

            expected_geometry_nodes
        )

        geometry_nodes = (
            structure_renderer.node.findAllMatches(
                "**/+GeomNode"
            )
        )

        self.assertEqual(

            geometry_nodes.getNumPaths(),

            expected_geometry_nodes
        )

        self.assertEqual(

            structure_renderer.is_visible,

            environment.is_visible
        )

        for gateway in environment.get_directory_gateways():

            self.assertFalse(
                gateway.include_structure
            )

            self.assertIsNone(
                gateway.left_pillar
            )

            self.assertIsNone(
                gateway.right_pillar
            )

            self.assertIsNone(
                gateway.header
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

        self.assert_rendering_configuration(
            environment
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

        if environment.location.is_directory:

            renderer = environment.renderer

            self.assertIsNone(
                renderer.batched_file_renderer
            )

            self.assertIsNone(
                renderer.gateway_structure_renderer
            )

            self.assertIsNone(
                renderer.gateway_signage_manager
            )

            self.assertEqual(

                renderer.materialised_gateway_signage_count,

                0
            )

            self.assertIsNone(
                renderer.file_geometry_root
            )

            self.assertIsNone(
                renderer.gateway_geometry_root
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

                self.assert_rendering_configuration(
                    replacement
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

                self.assert_rendering_configuration(
                    previous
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

        created_structure_renderers = []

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

                if isinstance(
                    renderer,
                    EnvironmentRenderer
                ):

                    structure_renderer = (
                        renderer.gateway_structure_renderer
                    )

                    if structure_renderer is not None:

                        created_structure_renderers.append(
                            structure_renderer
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

        if (
            destination.is_directory

            and self.gateway_structure_rendering_mode
            == GatewayStructureRenderingMode.BATCHED
        ):

            self.assertEqual(

                len(created_structure_renderers),

                1
            )

        else:

            self.assertEqual(

                len(created_structure_renderers),

                0
            )

        for structure_renderer in created_structure_renderers:

            self.assertFalse(
                structure_renderer.is_materialised
            )

            self.assertIsNone(
                structure_renderer.node
            )

            self.assertEqual(

                structure_renderer.batch_renderer_count,

                0
            )

            self.assertEqual(

                structure_renderer.materialised_gateway_count,

                0
            )

            self.assertEqual(

                structure_renderer.geometry_node_count,

                0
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


class DynamicGatewaySignageTestsMixin:

    def materialise_gateway_signage(
        self,
        environment
    ):

        renderer = environment.renderer

        gateway = environment.get_directory_gateways()[0]

        camera = renderer.directory_gateways_node.attachNewNode(
            "signage_test_camera"
        )

        try:

            camera.setPos(
                *gateway.position
            )

            selection = renderer.update_gateway_signage(

                camera=camera,

                current_time=0.0
            )

            self.assertIsNotNone(
                selection
            )

            self.assertTrue(
                gateway.is_signage_materialised
            )

        finally:

            camera.removeNode()

        return gateway


    def assert_released_signage_manager(
        self,
        manager
    ):

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(

            manager.gateway_count,

            0
        )

        self.assertEqual(

            manager.materialised_signage_count,

            0
        )

        self.assertEqual(

            manager.get_gateways(),

            ()
        )

        self.assertIsNone(
            manager.last_selection
        )


    def test_initial_dynamic_signage_is_deferred(self):

        environment = self.manager.load_environment(
            self.root_location
        )

        renderer = environment.renderer

        self.assertIsNotNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            0
        )

        for gateway in environment.get_directory_gateways():

            self.assertIsNone(
                gateway.signage
            )

            self.assertFalse(
                gateway.is_signage_materialised
            )

        self.assert_stable_environment(
            environment
        )


    def test_active_environment_materialises_signage(self):

        environment = self.manager.load_environment(
            self.root_location
        )

        gateway = self.materialise_gateway_signage(
            environment
        )

        self.assertTrue(
            gateway.is_signage_visible
        )

        self.assertEqual(

            environment.renderer.materialised_gateway_signage_count,

            1
        )

        self.assert_stable_environment(
            environment
        )


    def test_preparation_preserves_active_signage(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        gateway = self.materialise_gateway_signage(
            previous
        )

        signage = gateway.signage

        manager = previous.renderer.gateway_signage_manager

        replacement = self.manager.prepare_environment(
            self.child_location
        )

        replacement_manager = (
            replacement.renderer.gateway_signage_manager
        )

        self.assertIsNot(

            replacement_manager,

            manager
        )

        self.assertIs(

            gateway.signage,

            signage
        )

        self.assertTrue(
            gateway.is_signage_visible
        )

        self.assertEqual(

            replacement_manager.materialised_signage_count,

            0
        )

        camera = self.root.attachNewNode(
            "pending_environment_camera"
        )

        try:

            selection = replacement.renderer.update_gateway_signage(

                camera=camera,

                current_time=0.0
            )

            self.assertIsNone(
                selection
            )

            self.assertEqual(

                replacement_manager.statistics.completed_updates,

                0
            )

        finally:

            camera.removeNode()

        self.manager.rollback_replacement()

        self.assert_released_signage_manager(
            replacement_manager
        )

        self.assertIs(

            gateway.signage,

            signage
        )

        self.assert_stable_environment(
            previous
        )


    def test_committed_rollback_preserves_signage(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        gateway = self.materialise_gateway_signage(
            previous
        )

        signage = gateway.signage

        manager = previous.renderer.gateway_signage_manager

        replacement = self.manager.prepare_environment(
            self.child_location
        )

        replacement_manager = (
            replacement.renderer.gateway_signage_manager
        )

        self.manager.commit_replacement()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        camera = self.root.attachNewNode(
            "hidden_environment_camera"
        )

        try:

            selection = previous.renderer.update_gateway_signage(

                camera=camera,

                current_time=100.0
            )

            self.assertIsNone(
                selection
            )

            self.assertEqual(

                manager.statistics.completed_updates,

                1
            )

        finally:

            camera.removeNode()

        replacement_gateway = self.materialise_gateway_signage(
            replacement
        )

        replacement_signage = replacement_gateway.signage

        self.manager.rollback_replacement()

        self.assertIs(

            previous.renderer.gateway_signage_manager,

            manager
        )

        self.assertIs(

            gateway.signage,

            signage
        )

        self.assertTrue(
            gateway.is_signage_visible
        )

        self.assertFalse(
            manager.is_destroyed
        )

        self.assertFalse(
            replacement_signage.is_materialised
        )

        self.assertIsNone(
            replacement_gateway.signage
        )

        self.assert_released_signage_manager(
            replacement_manager
        )

        self.assert_destroyed_environment(
            replacement
        )

        self.assert_stable_environment(
            previous
        )


    def test_finalisation_releases_previous_signage(self):

        previous = self.manager.load_environment(
            self.root_location
        )

        gateway = self.materialise_gateway_signage(
            previous
        )

        signage = gateway.signage

        manager = previous.renderer.gateway_signage_manager

        replacement = self.manager.prepare_environment(
            self.child_location
        )

        self.manager.commit_replacement()

        self.manager.finalise_replacement()

        self.assert_released_signage_manager(
            manager
        )

        self.assertFalse(
            signage.is_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assert_destroyed_environment(
            previous
        )

        self.assert_stable_environment(
            replacement
        )


    def test_repeated_navigation_releases_signage_managers(self):

        environment = self.manager.load_environment(
            self.root_location
        )

        released_resources = []

        destinations = (

            self.child_location,

            self.root_location,

            self.hub_location,

            self.root_location
        )

        for index in range(3):

            for destination in destinations:

                with self.subTest(

                    index=index,

                    destination=destination
                ):

                    if environment.location.is_directory:

                        gateway = self.materialise_gateway_signage(
                            environment
                        )

                        released_resources.append(

                            (
                                environment.renderer.gateway_signage_manager,

                                gateway,

                                gateway.signage
                            )
                        )

                    previous = environment

                    environment = self.manager.load_environment(
                        destination
                    )

                    self.assert_destroyed_environment(
                        previous
                    )

                    self.assert_stable_environment(
                        environment
                    )

        for manager, gateway, signage in released_resources:

            self.assert_released_signage_manager(
                manager
            )

            self.assertIsNone(
                gateway.signage
            )

            self.assertFalse(
                signage.is_materialised
            )

        self.assertEqual(

            environment.renderer.materialised_gateway_signage_count,

            0
        )


    def test_manager_destruction_releases_resident_signage(self):

        environment = self.manager.load_environment(
            self.root_location
        )

        gateway = self.materialise_gateway_signage(
            environment
        )

        signage = gateway.signage

        manager = environment.renderer.gateway_signage_manager

        self.manager.destroy()

        self.assert_released_signage_manager(
            manager
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertFalse(
            signage.is_materialised
        )

        self.assert_destroyed_environment(
            environment
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


class BatchedFileMixedEnvironmentIntegrationTests(
    MixedEnvironmentIntegrationTests
):

    file_rendering_mode = FileRenderingMode.BATCHED


class BatchedGatewayMixedEnvironmentIntegrationTests(
    MixedEnvironmentIntegrationTests
):

    gateway_structure_rendering_mode = (
        GatewayStructureRenderingMode.BATCHED
    )


class CombinedBatchedMixedEnvironmentIntegrationTests(
    MixedEnvironmentIntegrationTests
):

    file_rendering_mode = FileRenderingMode.BATCHED

    gateway_structure_rendering_mode = (
        GatewayStructureRenderingMode.BATCHED
    )


class DynamicSignageMixedEnvironmentIntegrationTests(
    DynamicGatewaySignageTestsMixin,
    MixedEnvironmentIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


class BatchedFileDynamicSignageMixedEnvironmentIntegrationTests(
    DynamicGatewaySignageTestsMixin,
    BatchedFileMixedEnvironmentIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


class BatchedGatewayDynamicSignageMixedEnvironmentIntegrationTests(
    DynamicGatewaySignageTestsMixin,
    BatchedGatewayMixedEnvironmentIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


class CombinedDynamicSignageMixedEnvironmentIntegrationTests(
    DynamicGatewaySignageTestsMixin,
    CombinedBatchedMixedEnvironmentIntegrationTests
):

    gateway_signage_rendering_mode = (
        GatewaySignageRenderingMode.DYNAMIC
    )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )