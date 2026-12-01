import unittest

from types import SimpleNamespace

from unittest.mock import Mock

from panda3d.core import NodePath

from environment.environment import Environment

from models.environment_location import EnvironmentLocation


class EnvironmentTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.container = self.root.attachNewNode(
            "environment_container"
        )

        self.location = EnvironmentLocation.drive_hub()

        self.snapshot = SimpleNamespace()

        self.layout = SimpleNamespace()

        self.renderer = Mock()

        self.renderer.is_materialised = True

        self.renderer.get_directory_gateways.return_value = ()

        self.environment = Environment(

            location=self.location,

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


    def test_location_retained(self):

        self.assertIs(

            self.environment.location,

            self.location
        )


    def test_location_is_read_only(self):

        with self.assertRaises(AttributeError):

            self.environment.location = (
                EnvironmentLocation.directory(
                    "C:\\"
                )
            )


    def test_invalid_location_rejected(self):

        locations = (

            None,

            "Drive Hub",

            object(),

            123
        )

        for location in locations:

            with self.subTest(location=location):

                with self.assertRaises(TypeError):

                    Environment(

                        location=location,

                        snapshot=self.snapshot,

                        layout=self.layout,

                        renderer=self.renderer,

                        container=self.container
                    )

        self.renderer.destroy.assert_not_called()

        self.assertFalse(
            self.container.isEmpty()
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


    def test_initial_destruction_state(self):

        self.assertFalse(
            self.environment.destroyed
        )


    def test_materialised_environment(self):

        self.assertTrue(
            self.environment.is_materialised
        )


    def test_unmaterialised_environment(self):

        self.renderer.is_materialised = False

        self.assertFalse(
            self.environment.is_materialised
        )


    def test_materialisation_state_is_dynamic(self):

        self.renderer.is_materialised = False

        self.assertFalse(
            self.environment.is_materialised
        )

        self.renderer.is_materialised = True

        self.assertTrue(
            self.environment.is_materialised
        )


    def test_visible_environment(self):

        self.assertTrue(
            self.environment.is_visible
        )


    def test_hidden_environment(self):

        self.container.hide()

        self.assertFalse(
            self.environment.is_visible
        )


    def test_unmaterialised_environment_not_visible(self):

        self.renderer.is_materialised = False

        self.assertFalse(
            self.environment.is_visible
        )


    def test_hide_environment(self):

        self.environment.hide()

        self.assertTrue(
            self.container.isHidden()
        )

        self.assertFalse(
            self.environment.is_visible
        )

        self.assertTrue(
            self.environment.is_materialised
        )


    def test_show_environment(self):

        self.environment.hide()

        self.environment.show()

        self.assertFalse(
            self.container.isHidden()
        )

        self.assertTrue(
            self.environment.is_visible
        )


    def test_show_unmaterialised_environment_rejected(self):

        self.environment.hide()

        self.renderer.is_materialised = False

        with self.assertRaises(RuntimeError):

            self.environment.show()

        self.assertTrue(
            self.container.isHidden()
        )


    def test_materialised_environment_gateways(self):

        gateways = (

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


    def test_destroy_unmaterialised_environment(self):

        self.renderer.is_materialised = False

        self.environment.destroy()

        self.assertTrue(
            self.environment.destroyed
        )

        self.assertTrue(
            self.container.isEmpty()
        )

        self.renderer.destroy.assert_called_once_with()


    def test_repeated_destruction(self):

        self.environment.destroy()

        self.environment.destroy()

        self.renderer.destroy.assert_called_once_with()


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


    def test_gateways_after_destruction(self):

        self.environment.destroy()

        self.assertEqual(

            self.environment.get_directory_gateways(),

            ()
        )

        self.renderer.get_directory_gateways.assert_not_called()


    def test_renderer_destroyed_before_container_removed(self):

        def destroy():

            self.assertFalse(
                self.container.isEmpty()
            )

        self.renderer.destroy.side_effect = destroy

        self.environment.destroy()

        self.assertTrue(
            self.container.isEmpty()
        )


    def test_renderer_destruction_failure(self):

        exception = RuntimeError(
            "Renderer destruction failed."
        )

        self.renderer.destroy.side_effect = (
            exception
        )

        try:

            with self.assertRaises(RuntimeError) as context:

                self.environment.destroy()

            self.assertIs(

                context.exception,

                exception
            )

            self.assertFalse(
                self.environment.destroyed
            )

            self.assertTrue(
                self.environment.destruction_started
            )

            self.assertFalse(
                self.container.isEmpty()
            )

            self.assertTrue(
                self.container.isHidden()
            )

            self.assertFalse(
                self.environment.is_materialised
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

            self.renderer.destroy.side_effect = None


    def test_repeated_destruction_after_renderer_failure(self):

        self.renderer.destroy.side_effect = (

            RuntimeError(
                "Renderer destruction failed."
            )
        )

        try:

            with self.assertRaises(RuntimeError):

                self.environment.destroy()

            self.assertFalse(
                self.environment.destroyed
            )

            self.assertFalse(
                self.container.isEmpty()
            )

        finally:

            self.renderer.destroy.side_effect = None

        self.environment.destroy()

        self.assertTrue(
            self.environment.destroyed
        )

        self.assertTrue(
            self.container.isEmpty()
        )

        self.assertEqual(

            self.renderer.destroy.call_count,

            2
        )

        self.environment.destroy()

        self.assertEqual(

            self.renderer.destroy.call_count,

            2
        )



    def test_environment_hidden_before_renderer_destruction(self):

        def destroy():

            self.assertFalse(
                self.container.isEmpty()
            )

            self.assertTrue(
                self.container.isHidden()
            )

            self.assertTrue(
                self.environment.destruction_started
            )

            self.assertFalse(
                self.environment.destroyed
            )

            self.assertFalse(
                self.environment.is_materialised
            )

            self.assertFalse(
                self.environment.is_visible
            )

        self.renderer.destroy.side_effect = destroy

        self.environment.destroy()

        self.renderer.destroy.assert_called_once_with()


    def test_show_after_failed_destruction_rejected(self):

        self.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            with self.assertRaises(RuntimeError):

                self.environment.destroy()

            with self.assertRaises(RuntimeError):

                self.environment.show()

            self.assertTrue(
                self.container.isHidden()
            )

            self.assertFalse(
                self.environment.is_visible
            )

        finally:

            self.renderer.destroy.side_effect = None


    def test_gateways_after_failed_destruction(self):

        self.renderer.get_directory_gateways.return_value = (

            object(),

            object()
        )

        self.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            with self.assertRaises(RuntimeError):

                self.environment.destroy()

            self.assertEqual(

                self.environment.get_directory_gateways(),

                ()
            )

            self.renderer.get_directory_gateways.assert_not_called()

        finally:

            self.renderer.destroy.side_effect = None


    def test_renderer_materialisation_does_not_restore_environment(self):

        self.renderer.destroy.side_effect = (
            RuntimeError("Renderer destruction failed.")
        )

        try:

            with self.assertRaises(RuntimeError):

                self.environment.destroy()

            self.renderer.is_materialised = False

            self.assertFalse(
                self.environment.is_materialised
            )

            self.renderer.is_materialised = True

            self.assertFalse(
                self.environment.is_materialised
            )

            self.assertFalse(
                self.environment.is_visible
            )

        finally:

            self.renderer.destroy.side_effect = None



    def test_multiple_renderer_destruction_failures(self):

        self.renderer.destroy.side_effect = [

            RuntimeError("First destruction failure."),

            RuntimeError("Second destruction failure."),

            None
        ]

        try:

            for attempt in range(2):

                with self.subTest(attempt=attempt):

                    with self.assertRaises(RuntimeError):

                        self.environment.destroy()

                    self.assertFalse(
                        self.environment.destroyed
                    )

                    self.assertTrue(
                        self.environment.destruction_started
                    )

                    self.assertFalse(
                        self.container.isEmpty()
                    )

                    self.assertTrue(
                        self.container.isHidden()
                    )

            self.environment.destroy()

            self.assertTrue(
                self.environment.destroyed
            )

            self.assertTrue(
                self.container.isEmpty()
            )

            self.assertEqual(

                self.renderer.destroy.call_count,

                3
            )

        finally:

            self.renderer.destroy.side_effect = None



    def test_container_removal_failure(self):

        container = Mock(
            wraps=self.container
        )

        container.removeNode.side_effect = (
            RuntimeError("Container removal failed.")
        )

        self.environment.container = container

        try:

            with self.assertRaisesRegex(

                RuntimeError,

                "Container removal failed."
            ):

                self.environment.destroy()

            self.assertFalse(
                self.environment.destroyed
            )

            self.assertTrue(
                self.environment.destruction_started
            )

            self.assertFalse(
                self.environment.is_materialised
            )

            self.assertFalse(
                self.environment.is_visible
            )

            self.assertFalse(
                self.container.isEmpty()
            )

            self.assertTrue(
                self.container.isHidden()
            )

            self.renderer.destroy.assert_called_once_with()

            container.removeNode.assert_called_once_with()

        finally:

            container.removeNode.side_effect = None

        self.environment.destroy()

        self.assertTrue(
            self.environment.destroyed
        )

        self.assertTrue(
            self.container.isEmpty()
        )

        self.renderer.destroy.assert_called_once_with()

        self.assertEqual(

            container.removeNode.call_count,

            2
        )


    def test_container_hiding_failure(self):

        container = Mock(
            wraps=self.container
        )

        container.hide.side_effect = (
            RuntimeError("Container hiding failed.")
        )

        self.environment.container = container

        try:

            with self.assertRaisesRegex(

                RuntimeError,

                "Container hiding failed."
            ):

                self.environment.destroy()

            self.assertFalse(
                self.environment.destroyed
            )

            self.assertTrue(
                self.environment.destruction_started
            )

            self.assertFalse(
                self.environment.is_materialised
            )

            self.renderer.destroy.assert_not_called()

            container.removeNode.assert_not_called()

        finally:

            container.hide.side_effect = None

        self.environment.destroy()

        self.assertTrue(
            self.environment.destroyed
        )

        self.assertTrue(
            self.container.isEmpty()
        )

        self.renderer.destroy.assert_called_once_with()


    def test_initial_destruction_started_state(self):

        self.assertFalse(
            self.environment.destruction_started
        )


    def test_destruction_started_is_read_only(self):

        with self.assertRaises(AttributeError):

            self.environment.destruction_started = True


    def test_destruction_started_after_successful_destruction(self):

        self.environment.destroy()

        self.assertTrue(
            self.environment.destruction_started
        )

        self.assertTrue(
            self.environment.destroyed
        )


    def test_unrelated_scene_nodes_preserved(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        self.environment.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_location_retained_after_destruction(self):

        self.environment.destroy()

        self.assertIs(

            self.environment.location,

            self.location
        )


    def test_directory_location_supported(self):

        location = EnvironmentLocation.directory(
            r"C:\Projects"
        )

        container = self.root.attachNewNode(
            "directory_container"
        )

        renderer = Mock()

        renderer.is_materialised = True

        environment = Environment(

            location=location,

            snapshot=SimpleNamespace(),

            layout=SimpleNamespace(),

            renderer=renderer,

            container=container
        )

        try:

            self.assertTrue(
                environment.location.is_directory
            )

            self.assertTrue(
                environment.is_materialised
            )

            self.assertTrue(
                environment.is_visible
            )

        finally:

            environment.destroy()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )