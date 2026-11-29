import unittest

from types import SimpleNamespace
from unittest.mock import Mock
from unittest.mock import call
from unittest.mock import patch

from base_explorer_app import BaseExplorerApp
from layout.city_layout import CityLayout

from layout.environment_bounds import EnvironmentBounds

from layout.environment_layout import EnvironmentLayout

class BaseExplorerAppTests(unittest.TestCase):

    def setUp(self):

        self.resources = Mock()

        self.app = SimpleNamespace(
            environment_renderer=self.resources.renderer,
            navigation_controller=self.resources.navigation,
            gateway_crossing_monitor=self.resources.monitor,
            rendering_effects=self.resources.effects,
            layout=object(),
            layout_engine=object(),
            ignore=self.resources.ignore,
            application_destroyed=False
        )

        self.app.destroy_application_resources = (
            lambda: BaseExplorerApp.destroy_application_resources(
                self.app
            )
        )


    def test_gateway_provider(self):

        gateways = (
            object(),
            object()
        )

        self.app.environment_renderer.is_materialised = True

        self.app.environment_renderer.get_directory_gateways.return_value = (
            gateways
        )

        result = BaseExplorerApp.get_directory_gateways(
            self.app
        )

        self.assertEqual(
            result,
            gateways
        )


    def test_gateway_provider_without_renderer(self):

        self.app.environment_renderer = None

        result = BaseExplorerApp.get_directory_gateways(
            self.app
        )

        self.assertEqual(
            result,
            ()
        )


    def test_gateway_provider_without_environment(self):

        self.app.environment_renderer.is_materialised = False

        result = BaseExplorerApp.get_directory_gateways(
            self.app
        )

        self.assertEqual(
            result,
            ()
        )

        self.resources.renderer.get_directory_gateways.assert_not_called()


    def test_resource_destruction_order(self):

        BaseExplorerApp.destroy_application_resources(
            self.app
        )

        expected_calls = [

            call.ignore("b"),

            call.navigation.set_reposition_handler(None),

            call.monitor.destroy(),

            call.navigation.destroy(),

            call.effects.destroy(),

            call.renderer.destroy()
        ]

        self.assertEqual(
            self.resources.mock_calls,
            expected_calls
        )


    def test_resource_references_released(self):

        BaseExplorerApp.destroy_application_resources(
            self.app
        )

        self.assertIsNone(
            self.app.gateway_crossing_monitor
        )

        self.assertIsNone(
            self.app.navigation_controller
        )

        self.assertIsNone(
            self.app.rendering_effects
        )

        self.assertIsNone(
            self.app.environment_renderer
        )

        self.assertIsNone(
            self.app.layout
        )

        self.assertIsNone(
            self.app.layout_engine
        )


    def test_partial_initialisation(self):

        self.app.navigation_controller = None

        self.app.gateway_crossing_monitor = None

        self.app.rendering_effects = None

        BaseExplorerApp.destroy_application_resources(
            self.app
        )

        self.resources.renderer.destroy.assert_called_once()

        self.assertIsNone(
            self.app.environment_renderer
        )

        self.assertIsNone(
            self.app.layout
        )


    def test_no_resources(self):

        self.app.navigation_controller = None

        self.app.gateway_crossing_monitor = None

        self.app.rendering_effects = None

        self.app.environment_renderer = None

        BaseExplorerApp.destroy_application_resources(
            self.app
        )

        self.assertEqual(
            self.resources.mock_calls,
            [call.ignore("b")]
        )


    def test_repeated_resource_destruction(self):

        BaseExplorerApp.destroy_application_resources(
            self.app
        )

        BaseExplorerApp.destroy_application_resources(
            self.app
        )

        self.resources.monitor.destroy.assert_called_once()

        self.resources.navigation.destroy.assert_called_once()

        self.resources.effects.destroy.assert_called_once()

        self.resources.renderer.destroy.assert_called_once()


    def test_initial_environment_creation(self):

        layout_engine = Mock()

        renderer = Mock()

        self.app.layout_engine = layout_engine

        self.app.render = object()

        with patch(
            "base_explorer_app.EnvironmentRenderer",
            return_value=renderer
        ) as renderer_factory:

            BaseExplorerApp.create_initial_environment(
                self.app
            )

        layout_engine.create_layout.assert_called_once()

        arguments = (
            layout_engine.create_layout.call_args.kwargs
        )

        self.assertEqual(
            len(arguments["files"]),
            150
        )

        self.assertEqual(
            len(arguments["gateway_items"]),
            20
        )

        renderer_factory.assert_called_once_with(
            parent=self.app.render
        )

        renderer.create.assert_called_once_with(
            self.app.layout
        )

        self.assertIs(
            self.app.environment_renderer,
            renderer
        )


    def test_camera_configuration(self):

        self.app.camera = Mock()

        bounds = EnvironmentBounds(
            minimum_x=-50.0,
            maximum_x=50.0,
            minimum_y=-150.0,
            maximum_y=50.0
        )

        city = CityLayout(
            blocks=(),
            streets=(),
            bounds=bounds,
            ring_count=1
        )

        self.app.layout = EnvironmentLayout(
            city=city,
            gateway_district=None,
            bounds=bounds
        )

        BaseExplorerApp.configure_camera(
            self.app
        )

        self.app.camera.setPos.assert_called_once_with(
            0.0,
            -210.0,
            160.0
        )

        self.app.camera.setHpr.assert_called_once_with(
            0.0,
            -45.0,
            0.0
        )

        self.app.camera.lookAt.assert_not_called()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )