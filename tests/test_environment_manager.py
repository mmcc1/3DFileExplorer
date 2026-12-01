import unittest

from types import SimpleNamespace

from unittest.mock import Mock

from panda3d.core import NodePath

from environment.environment import Environment

from environment.environment_manager import EnvironmentManager

from models.environment_type import EnvironmentType

from models.environment_location import EnvironmentLocation


class EnvironmentManagerTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.first_location = EnvironmentLocation.directory(
            r"C:\Projects"
        )

        self.second_location = EnvironmentLocation.directory(
            r"C:\Documents"
        )

        self.hub_location = EnvironmentLocation.drive_hub()

        self.directory_factory = Mock()

        self.directory_factory.create.side_effect = (
            self.create_environment
        )

        self.drive_hub_factory = Mock()

        self.drive_hub_factory.create.side_effect = (
            self.create_environment
        )

        self.factories = {

            EnvironmentType.DIRECTORY: self.directory_factory,

            EnvironmentType.DRIVE_HUB: self.drive_hub_factory
        }

        self.environments = []

        self.manager = EnvironmentManager(

            parent=self.root,

            factories=self.factories
        )


    def tearDown(self):

        try:

            self.manager.destroy()

        finally:

            try:

                for environment in self.environments:

                    environment.destroy()

            finally:

                self.root.removeNode()


    def create_environment(
        self,
        parent,
        location
    ):

        container = parent.attachNewNode(
            "environment_container"
        )

        container.hide()

        renderer = Mock()

        renderer.is_materialised = True

        renderer.get_directory_gateways.return_value = (

            object(),

            object()
        )

        environment = Environment(

            location=location,

            snapshot=SimpleNamespace(),

            layout=SimpleNamespace(),

            renderer=renderer,

            container=container
        )

        self.environments.append(
            environment
        )

        return environment


    def load_first_environment(self):

        environment = self.manager.load_environment(
            self.first_location
        )

        return environment


    def prepare_second_environment(self):

        environment = self.manager.prepare_environment(
            self.second_location
        )

        return environment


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


    def test_initial_state(self):

        self.assertIsNone(
            self.manager.active_environment
        )

        self.assertIsNone(
            self.manager.active_location
        )

        self.assertFalse(
            self.manager.has_active_environment
        )

        self.assertFalse(
            self.manager.destroyed
        )

        self.assert_no_pending_replacement()


    def test_initial_retirement_state(self):

        self.assertFalse(
            self.manager.destruction_started
        )

        self.assertEqual(

            self.manager.retired_environment_count,

            0
        )

        self.assertEqual(

            self.manager.get_retired_environments(),

            ()
        )



    def test_finalise_retains_failed_environment(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.commit_replacement()

        first.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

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

            self.assertFalse(
                first.destroyed
            )

            self.assertTrue(
                first.destruction_started
            )

            self.assertFalse(
                first.is_visible
            )

            self.assertTrue(
                first.container.isHidden()
            )

            self.assertFalse(
                first.container.isEmpty()
            )

            self.assertEqual(

                self.manager.get_retired_environments(),

                (first,)
            )

            self.assert_no_pending_replacement()

        finally:

            first.renderer.destroy.side_effect = None



    def test_rollback_retains_failed_environment(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.commit_replacement()

        replacement.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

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
                replacement.destroyed
            )

            self.assertTrue(
                replacement.destruction_started
            )

            self.assertFalse(
                replacement.is_visible
            )

            self.assertTrue(
                replacement.container.isHidden()
            )

            self.assertEqual(

                self.manager.get_retired_environments(),

                (replacement,)
            )

            self.assert_no_pending_replacement()

        finally:

            replacement.renderer.destroy.side_effect = None


    def test_manager_node_parent(self):

        self.assertEqual(

            self.manager.node.getParent(),

            self.root
        )


    def test_retry_retired_environment(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = [

            RuntimeError("Renderer destruction failed."),

            None
        ]

        try:

            replacement = self.manager.load_environment(
                self.second_location
            )

            self.assertEqual(

                self.manager.retired_environment_count,

                1
            )

            released_count = (
                self.manager.retry_retired_environments()
            )

            self.assertEqual(

                released_count,

                1
            )

            self.assertTrue(
                first.destroyed
            )

            self.assertTrue(
                first.container.isEmpty()
            )

            self.assertEqual(

                self.manager.retired_environment_count,

                0
            )

            self.assertEqual(

                first.renderer.destroy.call_count,

                2
            )

            self.assertTrue(
                replacement.is_visible
            )

        finally:

            first.renderer.destroy.side_effect = None


    def test_factories_retained(self):

        self.assertEqual(

            self.manager.factories,

            self.factories
        )


    def test_preparation_retries_retired_environments(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = [

            RuntimeError("Renderer destruction failed."),

            None
        ]

        try:

            second = self.manager.load_environment(
                self.second_location
            )

            self.assertEqual(

                self.manager.retired_environment_count,

                1
            )

            replacement = self.manager.prepare_environment(
                self.hub_location
            )

            self.assertTrue(
                first.destroyed
            )

            self.assertEqual(

                self.manager.retired_environment_count,

                0
            )

            self.assertTrue(
                second.is_visible
            )

            self.assertFalse(
                replacement.is_visible
            )

        finally:

            first.renderer.destroy.side_effect = None


    def test_persistent_cleanup_failure_allows_navigation(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            second = self.manager.load_environment(
                self.second_location
            )

            third = self.manager.load_environment(
                self.hub_location
            )

            self.assertIs(

                self.manager.active_environment,

                third
            )

            self.assertTrue(
                third.is_visible
            )

            self.assertTrue(
                second.destroyed
            )

            self.assertFalse(
                first.destroyed
            )

            self.assertFalse(
                first.is_visible
            )

            self.assertEqual(

                self.manager.get_retired_environments(),

                (first,)
            )

            self.assertEqual(

                first.renderer.destroy.call_count,

                2
            )

            self.assert_no_pending_replacement()

        finally:

            first.renderer.destroy.side_effect = None


    def test_duplicate_retirement_prevented(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            self.manager.load_environment(
                self.second_location
            )

            self.manager.retry_retired_environments()

            self.manager.retry_retired_environments()

            self.assertEqual(

                self.manager.get_retired_environments(),

                (first,)
            )

            self.assertEqual(

                first.renderer.destroy.call_count,

                3
            )

        finally:

            first.renderer.destroy.side_effect = None


    def test_retired_environment_activation_rejected(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            replacement = self.manager.load_environment(
                self.second_location
            )

            with self.assertRaises(RuntimeError):

                self.manager.activate_environment(
                    first
                )

            self.assertIs(

                self.manager.active_environment,

                replacement
            )

            self.assertTrue(
                replacement.is_visible
            )

            self.assertFalse(
                first.is_visible
            )

        finally:

            first.renderer.destroy.side_effect = None


    def test_manager_destruction_can_be_retried(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = (

            RuntimeError("Renderer destruction failed.")
        )

        try:

            with self.assertRaises(RuntimeError):

                self.manager.destroy()

            self.assertFalse(
                self.manager.destroyed
            )

            self.assertTrue(
                self.manager.destruction_started
            )

            self.assertFalse(
                self.manager.has_active_environment
            )

            self.assertIsNone(
                self.manager.active_location
            )

            self.assertFalse(
                self.manager.node.isEmpty()
            )

            self.assertEqual(

                self.manager.get_retired_environments(),

                (first,)
            )

            self.assert_no_pending_replacement()

        finally:

            first.renderer.destroy.side_effect = None

        self.manager.destroy()

        self.assertTrue(
            self.manager.destroyed
        )

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            self.manager.node.isEmpty()
        )

        self.assertEqual(

            self.manager.retired_environment_count,

            0
        )

        self.assertEqual(

            first.renderer.destroy.call_count,

            2
        )

        self.manager.destroy()

        self.assertEqual(

            first.renderer.destroy.call_count,

            2
        )

    def test_shutdown_releases_other_environments_after_failure(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        first.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            with self.assertRaises(RuntimeError):

                self.manager.destroy()

            self.assertFalse(
                first.destroyed
            )

            self.assertTrue(
                replacement.destroyed
            )

            self.assertEqual(

                self.manager.get_retired_environments(),

                (first,)
            )

            self.assertFalse(
                self.manager.destroyed
            )

        finally:

            first.renderer.destroy.side_effect = None

        self.manager.destroy()

        self.assertTrue(
            self.manager.destroyed
        )

        self.assertTrue(
            first.destroyed
        )

        replacement.renderer.destroy.assert_called_once_with()



    def test_navigation_rejected_after_failed_shutdown(self):

        first = self.load_first_environment()

        first.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            with self.assertRaises(RuntimeError):

                self.manager.destroy()

            with self.assertRaises(RuntimeError):

                self.manager.prepare_environment(
                    self.second_location
                )

            with self.assertRaises(RuntimeError):

                self.manager.load_environment(
                    self.second_location
                )

            with self.assertRaises(RuntimeError):

                self.manager.reload_environment()

            self.assertEqual(

                self.manager.get_directory_gateways(),

                ()
            )

            self.directory_factory.create.assert_called_once()

        finally:

            first.renderer.destroy.side_effect = None
    


    def test_factory_dictionary_copied(self):

        self.factories.clear()

        self.assertEqual(

            len(self.manager.factories),

            2
        )


    def test_invalid_factory_dictionary(self):

        configurations = (

            None,

            [],

            "factories",

            123
        )

        for configuration in configurations:

            with self.subTest(configuration=configuration):

                with self.assertRaises(TypeError):

                    EnvironmentManager(

                        parent=self.root,

                        factories=configuration
                    )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_empty_factory_dictionary_rejected(self):

        with self.assertRaises(ValueError):

            EnvironmentManager(

                parent=self.root,

                factories={}
            )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_invalid_factory_key_rejected(self):

        with self.assertRaises(TypeError):

            EnvironmentManager(

                parent=self.root,

                factories={

                    "directory": self.directory_factory
                }
            )


    def test_invalid_factory_rejected(self):

        factories = (

            None,

            object(),

            SimpleNamespace(create=None)
        )

        for factory in factories:

            with self.subTest(factory=factory):

                with self.assertRaises(TypeError):

                    EnvironmentManager(

                        parent=self.root,

                        factories={

                            EnvironmentType.DIRECTORY: factory
                        }
                    )


    def test_single_factory_supported(self):

        manager = EnvironmentManager(

            parent=self.root,

            factories={

                EnvironmentType.DIRECTORY: self.directory_factory
            }
        )

        try:

            environment = manager.load_environment(
                self.first_location
            )

            self.assertTrue(
                environment.is_visible
            )

            with self.assertRaises(ValueError):

                manager.load_environment(
                    self.hub_location
                )

            self.assertIs(

                manager.active_environment,

                environment
            )

        finally:

            manager.destroy()


    def test_directory_factory_selected(self):

        environment = self.load_first_environment()

        self.directory_factory.create.assert_called_once_with(

            parent=self.manager.node,

            location=self.first_location
        )

        self.drive_hub_factory.create.assert_not_called()

        self.assertEqual(

            environment.location,

            self.first_location
        )


    def test_drive_hub_factory_selected(self):

        environment = self.manager.load_environment(
            self.hub_location
        )

        self.drive_hub_factory.create.assert_called_once_with(

            parent=self.manager.node,

            location=self.hub_location
        )

        self.directory_factory.create.assert_not_called()

        self.assertEqual(

            environment.location,

            self.hub_location
        )


    def test_invalid_location_rejected(self):

        locations = (

            None,

            r"C:\Projects",

            object()
        )

        for location in locations:

            with self.subTest(location=location):

                with self.assertRaises(TypeError):

                    self.manager.load_environment(
                        location
                    )

                self.assert_no_pending_replacement()

        self.directory_factory.create.assert_not_called()

        self.drive_hub_factory.create.assert_not_called()


    def test_initial_environment_loaded(self):

        environment = self.load_first_environment()

        self.assertIs(

            self.manager.active_environment,

            environment
        )

        self.assertTrue(
            environment.is_visible
        )

        self.assertTrue(
            self.manager.has_active_environment
        )

        self.assertEqual(

            self.manager.active_location,

            self.first_location
        )

        self.assert_no_pending_replacement()


    def test_initial_environment_prepared(self):

        environment = self.manager.prepare_environment(
            self.first_location
        )

        self.assertTrue(
            environment.is_materialised
        )

        self.assertFalse(
            environment.is_visible
        )

        self.assertIsNone(
            self.manager.active_environment
        )

        self.assertIs(

            self.manager.pending_environment,

            environment
        )

        self.assertTrue(
            self.manager.replacement_in_progress
        )


    def test_prepare_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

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
            first.is_visible
        )

        self.assertFalse(
            replacement.is_visible
        )

        self.assertEqual(

            self.manager.node.getNumChildren(),

            2
        )


    def test_commit_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        result = self.manager.commit_replacement()

        self.assertIs(

            result,

            replacement
        )

        self.assertIs(

            self.manager.active_environment,

            replacement
        )

        self.assertFalse(
            first.is_visible
        )

        self.assertTrue(
            first.is_materialised
        )

        self.assertTrue(
            replacement.is_visible
        )

        self.assertTrue(
            self.manager.has_committed_replacement
        )


    def test_finalise_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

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
            replacement.is_visible
        )

        self.assertEqual(

            self.manager.node.getNumChildren(),

            1
        )

        self.assert_no_pending_replacement()


    def test_rollback_prepared_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        result = self.manager.rollback_replacement()

        self.assertIs(

            result,

            first
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assertTrue(
            first.is_visible
        )

        self.assert_no_pending_replacement()


    def test_rollback_committed_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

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

            self.manager.active_location,

            self.first_location
        )

        self.assert_no_pending_replacement()


    def test_rollback_initial_preparation(self):

        replacement = self.manager.prepare_environment(
            self.first_location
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


    def test_rollback_initial_commit(self):

        replacement = self.manager.prepare_environment(
            self.first_location
        )

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

        self.assertTrue(
            replacement.destroyed
        )

        self.assertIsNone(
            self.manager.active_location
        )

        self.assert_no_pending_replacement()


    def test_prepare_while_replacement_pending_rejected(self):

        self.manager.prepare_environment(
            self.first_location
        )

        with self.assertRaises(RuntimeError):

            self.manager.prepare_environment(
                self.second_location
            )


    def test_commit_without_preparation_rejected(self):

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()


    def test_repeated_commit_rejected(self):

        self.manager.prepare_environment(
            self.first_location
        )

        self.manager.commit_replacement()

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()


    def test_finalise_without_preparation_rejected(self):

        with self.assertRaises(RuntimeError):

            self.manager.finalise_replacement()


    def test_finalise_before_commit_rejected(self):

        self.manager.prepare_environment(
            self.first_location
        )

        with self.assertRaises(RuntimeError):

            self.manager.finalise_replacement()


    def test_rollback_without_preparation_rejected(self):

        with self.assertRaises(RuntimeError):

            self.manager.rollback_replacement()


    def test_reload_without_active_environment_rejected(self):

        with self.assertRaises(RuntimeError):

            self.manager.reload_environment()


    def test_reload_directory_environment(self):

        first = self.load_first_environment()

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


    def test_reload_drive_hub_environment(self):

        first = self.manager.load_environment(
            self.hub_location
        )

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

        self.assertEqual(

            self.drive_hub_factory.create.call_count,

            2
        )


    def test_factory_failure_preserves_active_environment(self):

        first = self.load_first_environment()

        exception = RuntimeError(
            "Factory construction failed."
        )

        self.drive_hub_factory.create.side_effect = (
            exception
        )

        with self.assertRaises(RuntimeError) as context:

            self.manager.load_environment(
                self.hub_location
            )

        self.assertIs(

            context.exception,

            exception
        )

        self.assertIs(

            self.manager.active_environment,

            first
        )

        self.assertTrue(
            first.is_visible
        )

        self.assert_no_pending_replacement()


    def test_preparation_state_during_factory_creation(self):

        def create(parent, location):

            self.assertTrue(
                self.manager.preparation_in_progress
            )

            self.assertTrue(
                self.manager.replacement_in_progress
            )

            return self.create_environment(

                parent=parent,

                location=location
            )

        self.directory_factory.create.side_effect = create

        self.load_first_environment()

        self.assert_no_pending_replacement()


    def test_reentrant_preparation_rejected(self):

        def create(parent, location):

            with self.assertRaises(RuntimeError):

                self.manager.prepare_environment(
                    self.second_location
                )

            return self.create_environment(

                parent=parent,

                location=location
            )

        self.directory_factory.create.side_effect = create

        self.load_first_environment()


    def test_destroy_during_preparation_rejected(self):

        def create(parent, location):

            with self.assertRaises(RuntimeError):

                self.manager.destroy()

            return self.create_environment(

                parent=parent,

                location=location
            )

        self.directory_factory.create.side_effect = create

        self.load_first_environment()

        self.assertFalse(
            self.manager.destroyed
        )


    def test_invalid_factory_result_rejected(self):

        self.directory_factory.create.side_effect = None

        self.directory_factory.create.return_value = object()

        with self.assertRaises(TypeError):

            self.load_first_environment()

        self.assert_no_pending_replacement()


    def test_incorrect_environment_location_rejected(self):

        def create(parent, location):

            return self.create_environment(

                parent=parent,

                location=self.hub_location
            )

        self.directory_factory.create.side_effect = create

        with self.assertRaises(ValueError):

            self.load_first_environment()

        environment = self.environments[-1]

        self.assertTrue(
            environment.destroyed
        )

        self.assert_no_pending_replacement()


    def test_equivalent_environment_location_accepted(self):

        def create(parent, location):

            equivalent_location = EnvironmentLocation.directory(
                r"c:\PROJECTS"
            )

            return self.create_environment(

                parent=parent,

                location=equivalent_location
            )

        self.directory_factory.create.side_effect = create

        environment = self.load_first_environment()

        self.assertEqual(

            environment.location,

            self.first_location
        )


    def test_unmaterialised_environment_rejected(self):

        def create(parent, location):

            environment = self.create_environment(

                parent=parent,

                location=location
            )

            environment.renderer.is_materialised = False

            return environment

        self.directory_factory.create.side_effect = create

        with self.assertRaises(RuntimeError):

            self.load_first_environment()

        self.assertTrue(
            self.environments[-1].destroyed
        )

        self.assert_no_pending_replacement()


    def test_visible_environment_rejected(self):

        def create(parent, location):

            environment = self.create_environment(

                parent=parent,

                location=location
            )

            environment.show()

            return environment

        self.directory_factory.create.side_effect = create

        with self.assertRaises(RuntimeError):

            self.load_first_environment()

        self.assertTrue(
            self.environments[-1].destroyed
        )

        self.assert_no_pending_replacement()


    def test_factory_cannot_return_active_environment(self):

        first = self.load_first_environment()

        self.directory_factory.create.side_effect = None

        self.directory_factory.create.return_value = first

        with self.assertRaises(RuntimeError):

            self.manager.reload_environment()

        self.assertFalse(
            first.destroyed
        )

        self.assertTrue(
            first.is_visible
        )

        self.assert_no_pending_replacement()


    def test_commit_failure_restores_previous_environment(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        replacement.show = Mock(

            side_effect=RuntimeError(
                "Environment activation failed."
            )
        )

        with self.assertRaises(RuntimeError):

            self.manager.commit_replacement()

        self.assertTrue(
            first.is_visible
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assertIs(

            self.manager.active_environment,

            first
        )

        self.assert_no_pending_replacement()


    def test_finalisation_cleanup_failure(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.commit_replacement()

        first.renderer.destroy.side_effect = RuntimeError(
            "Renderer destruction failed."
        )

        try:

            with self.assertLogs(

                self.manager.logger,

                level="ERROR"
            ):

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

            self.assertFalse(
                first.container.isEmpty()
            )

            self.assertTrue(
                first.container.isHidden()
            )

            self.assertFalse(
                first.destroyed
            )

            self.assertTrue(
                first.destruction_started
            )

            self.assertFalse(
                first.is_materialised
            )

            self.assertFalse(
                first.is_visible
            )

            self.assertEqual(

                self.manager.get_retired_environments(),

                (first,)
            )

            self.assert_no_pending_replacement()

        finally:

            first.renderer.destroy.side_effect = None


    def test_gateways_without_active_environment(self):

        self.assertEqual(

            self.manager.get_directory_gateways(),

            ()
        )


    def test_preparation_preserves_active_gateways(self):

        first = self.load_first_environment()

        gateways = first.get_directory_gateways()

        self.prepare_second_environment()

        self.assertIs(

            self.manager.get_directory_gateways(),

            gateways
        )


    def test_commit_exposes_replacement_gateways(self):

        self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.commit_replacement()

        self.assertIs(

            self.manager.get_directory_gateways(),

            replacement.get_directory_gateways()
        )


    def test_rollback_restores_previous_gateways(self):

        first = self.load_first_environment()

        gateways = first.get_directory_gateways()

        self.prepare_second_environment()

        self.manager.commit_replacement()

        self.manager.rollback_replacement()

        self.assertIs(

            self.manager.get_directory_gateways(),

            gateways
        )


    def test_activate_environment(self):

        first = self.load_first_environment()

        replacement = self.manager.create_environment(
            self.second_location
        )

        self.manager.activate_environment(
            replacement
        )

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            replacement.is_visible
        )

        self.assertIs(

            self.manager.active_environment,

            replacement
        )


    def test_activate_current_environment_is_noop(self):

        first = self.load_first_environment()

        self.manager.activate_environment(
            first
        )

        self.assertFalse(
            first.destroyed
        )

        self.assertTrue(
            first.is_visible
        )


    def test_destroy_active_environment(self):

        first = self.load_first_environment()

        self.manager.destroy()

        self.assertTrue(
            first.destroyed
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


    def test_destroy_prepared_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.destroy()

        self.assertTrue(
            first.destroyed
        )

        self.assertTrue(
            replacement.destroyed
        )

        self.assert_no_pending_replacement()


    def test_destroy_committed_replacement(self):

        first = self.load_first_environment()

        replacement = self.prepare_second_environment()

        self.manager.commit_replacement()

        self.manager.destroy()

        first.renderer.destroy.assert_called_once_with()

        replacement.renderer.destroy.assert_called_once_with()

        self.assert_no_pending_replacement()


    def test_repeated_destruction(self):

        first = self.load_first_environment()

        self.manager.destroy()

        self.manager.destroy()

        first.renderer.destroy.assert_called_once_with()


    def test_destroy_preserves_unrelated_scene_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        self.load_first_environment()

        self.manager.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_load_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.load_first_environment()


    def test_reload_after_destruction_rejected(self):

        self.manager.destroy()

        with self.assertRaises(RuntimeError):

            self.manager.reload_environment()


    def test_gateways_after_destruction(self):

        self.load_first_environment()

        self.manager.destroy()

        self.assertEqual(

            self.manager.get_directory_gateways(),

            ()
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )