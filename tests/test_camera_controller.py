import unittest

from types import SimpleNamespace

from unittest.mock import Mock
from unittest.mock import patch

from panda3d.core import NodePath
from panda3d.core import Point3
from panda3d.core import Vec3
from panda3d.core import KeyboardButton

from navigation.camera_controller import CameraController

from navigation.navigation_mode import NavigationMode

from dataclasses import FrozenInstanceError

from models.camera_pose import CameraPose

from models.camera_state import CameraState



class CameraControllerTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.camera = self.root.attachNewNode(
            "test_camera"
        )

        self.camera.setPos(
            0.0,
            0.0,
            10.0
        )

        self.camera.setHpr(
            0.0,
            0.0,
            0.0
        )

        self.window = Mock()

        self.window.getXSize.return_value = 1280

        self.window.getYSize.return_value = 720

        self.window.movePointer.return_value = True

        self.window.hasPointer.return_value = True

        self.pointer = Mock()

        self.pointer.getX.return_value = 640

        self.pointer.getY.return_value = 360

        self.window.getPointer.return_value = (
            self.pointer
        )

        self.mouse_watcher = Mock()

        self.mouse_watcher.isButtonDown.return_value = False

        self.task_manager = Mock()

        self.app = SimpleNamespace(
            render=self.root,
            camera=self.camera,
            win=self.window,
            mouseWatcherNode=self.mouse_watcher,
            taskMgr=self.task_manager
        )

        self.controller = CameraController(
            app=self.app,
            movement_speed=10.0,
            boost_multiplier=3.0,
            mouse_sensitivity=0.15,
            ground_movement_speed=4.0,
            ground_boost_multiplier=2.0,
            eye_height=1.7
        )

        self.controller.clock = Mock()

        self.controller.clock.getDt.return_value = 0.1


    def tearDown(self):

        self.controller.destroy()

        self.root.removeNode()


    def assert_position(
        self,
        x,
        y,
        z
    ):

        position = self.camera.getPos(
            self.root
        )

        self.assertAlmostEqual(
            position.x,
            x,
            places=5
        )

        self.assertAlmostEqual(
            position.y,
            y,
            places=5
        )

        self.assertAlmostEqual(
            position.z,
            z,
            places=5
        )


    def assert_orientation(
        self,
        heading,
        pitch,
        roll
    ):

        orientation = self.camera.getHpr()

        self.assertAlmostEqual(
            orientation.x,
            heading,
            places=5
        )

        self.assertAlmostEqual(
            orientation.y,
            pitch,
            places=5
        )

        self.assertAlmostEqual(
            orientation.z,
            roll,
            places=5
        )


    def activate_movement(
        self,
        *actions
    ):

        self.controller.clear_key_states()

        for action in actions:

            self.controller.key_states[action] = True


    def set_camera_orientation(
        self,
        heading,
        pitch,
        roll=0.0
    ):

        self.camera.setHpr(
            heading,
            pitch,
            roll
        )

        self.controller.heading = heading

        self.controller.pitch = pitch


    def set_ground_level(self):

        self.controller.set_navigation_mode(
            NavigationMode.GROUND_LEVEL
        )


    def test_initial_position(self):

        self.assertEqual(
            self.controller.initial_position,
            Point3(
                0.0,
                0.0,
                10.0
            )
        )


    def test_initial_orientation(self):

        self.assertEqual(
            self.controller.initial_orientation,
            Vec3(
                0.0,
                0.0,
                0.0
            )
        )


    def test_initial_navigation_mode(self):

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )


    def test_initial_heading_and_pitch(self):

        self.assertEqual(
            self.controller.heading,
            0.0
        )

        self.assertEqual(
            self.controller.pitch,
            0.0
        )


    def test_initial_movement_state(self):

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_initial_mouse_capture(self):

        self.assertTrue(
            self.controller.mouse_captured
        )

        self.window.movePointer.assert_called_with(
            0,
            640,
            360
        )


    def test_update_task_registered(self):

        self.task_manager.add.assert_called_once_with(
            self.controller.update,
            self.controller.task_name
        )


    def test_no_movement_without_input(self):

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_free_flight_forward(self):

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            10.0,
            10.0
        )


    def test_free_flight_backward(self):

        self.activate_movement(
            "backward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            -10.0,
            10.0
        )


    def test_free_flight_left(self):

        self.activate_movement(
            "left"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            -10.0,
            0.0,
            10.0
        )


    def test_free_flight_right(self):

        self.activate_movement(
            "right"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            10.0,
            0.0,
            10.0
        )


    def test_free_flight_ascend(self):

        self.activate_movement(
            "ascend"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            20.0
        )


    def test_free_flight_descend(self):

        self.activate_movement(
            "descend"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            0.0
        )


    def test_free_flight_boost(self):

        self.activate_movement(
            "forward",
            "boost"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            30.0,
            10.0
        )


    def test_free_flight_delta_time(self):

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            0.25
        )

        self.assert_position(
            0.0,
            2.5,
            10.0
        )


    def test_free_flight_diagonal_normalisation(self):

        initial_position = self.camera.getPos()

        self.activate_movement(
            "forward",
            "right"
        )

        self.controller.update_movement(
            1.0
        )

        displacement = (

            self.camera.getPos()

            - initial_position
        )

        self.assertAlmostEqual(
            displacement.length(),
            10.0,
            places=5
        )

        self.assertAlmostEqual(
            displacement.x,
            displacement.y,
            places=5
        )


    def test_free_flight_three_axis_normalisation(self):

        initial_position = self.camera.getPos()

        self.activate_movement(
            "forward",
            "right",
            "ascend"
        )

        self.controller.update_movement(
            1.0
        )

        displacement = (

            self.camera.getPos()

            - initial_position
        )

        self.assertAlmostEqual(
            displacement.length(),
            10.0,
            places=5
        )


    def test_opposing_forward_movement_cancels(self):

        self.activate_movement(
            "forward",
            "backward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_opposing_lateral_movement_cancels(self):

        self.activate_movement(
            "left",
            "right"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_opposing_vertical_movement_cancels(self):

        self.activate_movement(
            "ascend",
            "descend"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_free_flight_respects_heading(self):

        self.set_camera_orientation(
            heading=90.0,
            pitch=0.0
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            -10.0,
            0.0,
            10.0
        )


    def test_free_flight_respects_pitch(self):

        self.set_camera_orientation(
            heading=0.0,
            pitch=30.0
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            8.660254,
            15.0
        )


    def test_ascending_independent_of_orientation(self):

        self.set_camera_orientation(
            heading=45.0,
            pitch=45.0
        )

        self.activate_movement(
            "ascend"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            20.0
        )


    def test_ground_level_sets_eye_height(self):

        self.set_ground_level()

        self.assert_position(
            0.0,
            0.0,
            1.7
        )


    def test_ground_level_preserves_horizontal_position(self):

        self.camera.setPos(
            12.0,
            -8.0,
            50.0
        )

        self.set_ground_level()

        self.assert_position(
            12.0,
            -8.0,
            1.7
        )


    def test_ground_level_forward(self):

        self.set_ground_level()

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            4.0,
            1.7
        )


    def test_ground_level_backward(self):

        self.set_ground_level()

        self.activate_movement(
            "backward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            -4.0,
            1.7
        )


    def test_ground_level_left(self):

        self.set_ground_level()

        self.activate_movement(
            "left"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            -4.0,
            0.0,
            1.7
        )


    def test_ground_level_right(self):

        self.set_ground_level()

        self.activate_movement(
            "right"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            4.0,
            0.0,
            1.7
        )


    def test_ground_level_boost(self):

        self.set_ground_level()

        self.activate_movement(
            "forward",
            "boost"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            8.0,
            1.7
        )


    def test_ground_level_ignores_ascend(self):

        self.set_ground_level()

        self.activate_movement(
            "ascend"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            1.7
        )


    def test_ground_level_ignores_descend(self):

        self.set_ground_level()

        self.activate_movement(
            "descend"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            0.0,
            1.7
        )


    def test_ground_level_ignores_pitch_for_movement(self):

        self.set_ground_level()

        self.set_camera_orientation(
            heading=0.0,
            pitch=60.0
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            4.0,
            1.7
        )


    def test_ground_level_respects_heading(self):

        self.set_ground_level()

        self.set_camera_orientation(
            heading=90.0,
            pitch=30.0
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            -4.0,
            0.0,
            1.7
        )


    def test_ground_level_diagonal_normalisation(self):

        self.set_ground_level()

        initial_position = self.camera.getPos()

        self.activate_movement(
            "forward",
            "right"
        )

        self.controller.update_movement(
            1.0
        )

        displacement = (

            self.camera.getPos()

            - initial_position
        )

        self.assertAlmostEqual(
            displacement.length(),
            4.0,
            places=5
        )


    def test_ground_level_movement_restores_eye_height(self):

        self.set_ground_level()

        self.camera.setZ(
            20.0
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            4.0,
            1.7
        )


    def test_toggle_navigation_mode_to_ground_level(self):

        self.controller.toggle_navigation_mode()

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.GROUND_LEVEL
        )


    def test_toggle_navigation_mode_to_free_flight(self):

        self.set_ground_level()

        self.controller.toggle_navigation_mode()

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )


    def test_free_flight_switch_preserves_position(self):

        self.set_ground_level()

        initial_position = self.camera.getPos()

        self.controller.set_navigation_mode(
            NavigationMode.FREE_FLIGHT
        )

        self.assertEqual(
            self.camera.getPos(),
            initial_position
        )


    def test_invalid_navigation_mode_rejected(self):

        with self.assertRaises(ValueError):

            self.controller.set_navigation_mode(
                "invalid"
            )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )


    def test_navigation_mode_change_clears_movement(self):

        self.activate_movement(
            "forward",
            "right",
            "boost"
        )

        self.set_ground_level()

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_same_navigation_mode_is_no_op(self):

        self.activate_movement(
            "forward"
        )

        self.controller.set_navigation_mode(
            NavigationMode.FREE_FLIGHT
        )

        self.assertTrue(
            self.controller.key_states["forward"]
        )


    def test_mouse_look_horizontal(self):

        self.pointer.getX.return_value = 660

        self.controller.update_mouse_look()

        self.assertAlmostEqual(
            self.controller.heading,
            -3.0
        )

        self.assert_orientation(
            -3.0,
            0.0,
            0.0
        )


    def test_mouse_look_vertical(self):

        self.pointer.getY.return_value = 380

        self.controller.update_mouse_look()

        self.assertAlmostEqual(
            self.controller.pitch,
            -3.0
        )

        self.assert_orientation(
            0.0,
            -3.0,
            0.0
        )


    def test_mouse_look_combined(self):

        self.pointer.getX.return_value = 660

        self.pointer.getY.return_value = 340

        self.controller.update_mouse_look()

        self.assert_orientation(
            -3.0,
            3.0,
            0.0
        )


    def test_mouse_look_upper_pitch_limit(self):

        self.controller.pitch = 88.0

        self.pointer.getY.return_value = 260

        self.controller.update_mouse_look()

        self.assertEqual(
            self.controller.pitch,
            89.0
        )

        self.assert_orientation(
            0.0,
            89.0,
            0.0
        )


    def test_mouse_look_lower_pitch_limit(self):

        self.controller.pitch = -88.0

        self.pointer.getY.return_value = 460

        self.controller.update_mouse_look()

        self.assertEqual(
            self.controller.pitch,
            -89.0
        )

        self.assert_orientation(
            0.0,
            -89.0,
            0.0
        )


    def test_mouse_look_without_pointer(self):

        self.window.hasPointer.return_value = False

        self.window.movePointer.reset_mock()

        self.controller.update_mouse_look()

        self.assert_orientation(
            0.0,
            0.0,
            0.0
        )

        self.window.movePointer.assert_not_called()


    def test_mouse_look_failed_recentering(self):

        self.pointer.getX.return_value = 660

        self.window.movePointer.return_value = False

        self.controller.update_mouse_look()

        self.assert_orientation(
            0.0,
            0.0,
            0.0
        )


    def test_mouse_look_recenters_pointer(self):

        self.window.movePointer.reset_mock()

        self.controller.update_mouse_look()

        self.window.movePointer.assert_called_once_with(
            0,
            640,
            360
        )


    def test_reset_restores_position(self):

        self.camera.setPos(
            50.0,
            -20.0,
            100.0
        )

        self.controller.reset_camera()

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_reset_restores_orientation(self):

        self.set_camera_orientation(
            heading=45.0,
            pitch=-30.0
        )

        self.controller.reset_camera()

        self.assert_orientation(
            0.0,
            0.0,
            0.0
        )


    def test_reset_synchronises_heading_and_pitch(self):

        self.set_camera_orientation(
            heading=45.0,
            pitch=-30.0
        )

        self.controller.reset_camera()

        self.assertEqual(
            self.controller.heading,
            0.0
        )

        self.assertEqual(
            self.controller.pitch,
            0.0
        )


    def test_reset_restores_free_flight(self):

        self.set_ground_level()

        self.controller.reset_camera()

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_reset_clears_movement(self):

        self.activate_movement(
            "forward",
            "ascend",
            "boost"
        )

        self.controller.reset_camera()

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_reset_recenters_captured_mouse(self):

        self.window.movePointer.reset_mock()

        self.controller.reset_camera()

        self.window.movePointer.assert_called_once_with(
            0,
            640,
            360
        )


    def test_reset_does_not_recenter_released_mouse(self):

        self.controller.release_mouse()

        self.window.movePointer.reset_mock()

        self.controller.reset_camera()

        self.window.movePointer.assert_not_called()


    def test_reset_notifies_reposition_handler(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.reset_camera()

        handler.assert_called_once_with()


    def test_ground_level_notifies_reposition_handler(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.set_ground_level()

        handler.assert_called_once_with()


    def test_free_flight_switch_does_not_notify(self):

        self.set_ground_level()

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.set_navigation_mode(
            NavigationMode.FREE_FLIGHT
        )

        handler.assert_not_called()


    def test_reposition_handler_can_be_removed(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.set_reposition_handler(
            None
        )

        self.controller.reset_camera()

        handler.assert_not_called()


    def test_movement_does_not_notify_reposition_handler(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        handler.assert_not_called()


    def test_clear_key_states(self):

        for action in self.controller.key_states:

            self.controller.key_states[action] = True

        self.controller.clear_key_states()

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_release_mouse(self):

        self.controller.release_mouse()

        self.assertFalse(
            self.controller.mouse_captured
        )


    def test_release_mouse_clears_movement(self):

        self.activate_movement(
            "forward",
            "boost"
        )

        self.controller.release_mouse()

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_capture_mouse(self):

        self.controller.release_mouse()

        self.controller.capture_mouse()

        self.assertTrue(
            self.controller.mouse_captured
        )


    def test_capture_mouse_clears_movement(self):

        self.controller.release_mouse()

        self.activate_movement(
            "forward"
        )

        self.controller.capture_mouse()

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_repeated_capture_is_no_op(self):

        self.window.movePointer.reset_mock()

        self.controller.capture_mouse()

        self.window.movePointer.assert_not_called()


    def test_window_focus_loss_releases_mouse(self):

        properties = Mock()

        properties.getForeground.return_value = False

        self.window.getProperties.return_value = (
            properties
        )

        self.controller.handle_window_event(
            self.window
        )

        self.assertFalse(
            self.controller.mouse_captured
        )


    def test_foreground_window_preserves_capture(self):

        properties = Mock()

        properties.getForeground.return_value = True

        self.window.getProperties.return_value = (
            properties
        )

        self.controller.handle_window_event(
            self.window
        )

        self.assertTrue(
            self.controller.mouse_captured
        )


    def test_unrelated_window_event_ignored(self):

        unrelated_window = Mock()

        self.controller.handle_window_event(
            unrelated_window
        )

        self.assertTrue(
            self.controller.mouse_captured
        )

        unrelated_window.getProperties.assert_not_called()


    def test_physical_movement_key_polling(self):

        pressed_buttons = {

            KeyboardButton.asciiKey("w"),

            KeyboardButton.asciiKey("d"),

            KeyboardButton.shift()
        }

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda button: button in pressed_buttons
        )

        self.controller.update_key_states()

        self.assertTrue(
            self.controller.key_states["forward"]
        )

        self.assertTrue(
            self.controller.key_states["right"]
        )

        self.assertTrue(
            self.controller.key_states["boost"]
        )

        self.assertFalse(
            self.controller.key_states["backward"]
        )

        self.assertFalse(
            self.controller.key_states["left"]
        )


    def test_released_movement_key_detected(self):

        self.activate_movement(
            "forward"
        )

        self.mouse_watcher.isButtonDown.return_value = False

        self.controller.update_key_states()

        self.assertFalse(
            self.controller.key_states["forward"]
        )


    def test_action_key_rising_edge(self):

        button = KeyboardButton.asciiKey(
            "f"
        )

        action = Mock()

        self.controller.action_bindings[button] = (
            action
        )

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda candidate: candidate == button
        )

        self.controller.update_action_keys()

        action.assert_called_once_with()


    def test_held_action_key_does_not_repeat(self):

        button = KeyboardButton.asciiKey(
            "f"
        )

        action = Mock()

        self.controller.action_bindings[button] = (
            action
        )

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda candidate: candidate == button
        )

        self.controller.update_action_keys()

        self.controller.update_action_keys()

        self.controller.update_action_keys()

        action.assert_called_once_with()


    def test_action_key_can_be_pressed_again(self):

        button = KeyboardButton.asciiKey(
            "f"
        )

        action = Mock()

        self.controller.action_bindings[button] = (
            action
        )

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda candidate: candidate == button
        )

        self.controller.update_action_keys()

        self.mouse_watcher.isButtonDown.side_effect = None

        self.mouse_watcher.isButtonDown.return_value = False

        self.controller.update_action_keys()

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda candidate: candidate == button
        )

        self.controller.update_action_keys()

        self.assertEqual(
            action.call_count,
            2
        )


    def test_synchronised_action_key_does_not_trigger(self):

        button = KeyboardButton.asciiKey(
            "f"
        )

        action = Mock()

        self.controller.action_bindings[button] = (
            action
        )

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda candidate: candidate == button
        )

        self.controller.synchronise_action_keys()

        self.controller.update_action_keys()

        action.assert_not_called()


    def test_update_ignored_when_mouse_released(self):

        self.controller.release_mouse()

        task = SimpleNamespace(
            cont=object()
        )

        with patch.object(
            self.controller,
            "update_movement"
        ) as movement:

            result = self.controller.update(
                task
            )

        movement.assert_not_called()

        self.assertIs(
            result,
            task.cont
        )


    def test_update_uses_clock_delta_time(self):

        task = SimpleNamespace(
            cont=object()
        )

        self.controller.clock.getDt.return_value = 0.05

        with patch.object(
            self.controller,
            "update_movement"
        ) as movement:

            result = self.controller.update(
                task
            )

        movement.assert_called_once_with(
            0.05
        )

        self.assertIs(
            result,
            task.cont
        )


    def test_update_limits_delta_time_after_stall(self):

        task = SimpleNamespace(
            cont=object()
        )

        self.controller.clock.getDt.return_value = 5.0

        with patch.object(
            self.controller,
            "update_movement"
        ) as movement:

            self.controller.update(
                task
            )

        movement.assert_called_once_with(
            0.1
        )


    def test_update_operation_order(self):

        task = SimpleNamespace(
            cont=object()
        )

        operations = Mock()

        with patch.object(
            self.controller,
            "update_action_keys",
            operations.action_keys
        ):

            with patch.object(
                self.controller,
                "update_key_states",
                operations.movement_keys
            ):

                with patch.object(
                    self.controller,
                    "update_mouse_look",
                    operations.mouse_look
                ):

                    with patch.object(
                        self.controller,
                        "update_movement",
                        operations.movement
                    ):

                        self.controller.update(
                            task
                        )

        operation_names = [

            operation[0]

            for operation in operations.mock_calls
        ]

        self.assertEqual(
            operation_names,
            [
                "action_keys",
                "movement_keys",
                "mouse_look",
                "movement"
            ]
        )


    def test_destroy_removes_update_task(self):

        self.controller.destroy()

        self.task_manager.remove.assert_called_once_with(
            self.controller.task_name
        )


    def test_destroy_releases_mouse(self):

        self.controller.destroy()

        self.assertFalse(
            self.controller.mouse_captured
        )


    def test_destroy_clears_movement(self):

        self.activate_movement(
            "forward",
            "boost"
        )

        self.controller.destroy()

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_reposition_changes_position(self):

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.assert_position(
            10.0,
            20.0,
            30.0
        )


    def test_reposition_changes_orientation(self):

        self.controller.reposition(
            position=(0.0, 0.0, 10.0),
            orientation=(45.0, -30.0, 0.0)
        )

        self.assert_orientation(
            45.0,
            -30.0,
            0.0
        )


    def test_reposition_synchronises_heading_and_pitch(self):

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, -30.0, 0.0)
        )

        self.assertAlmostEqual(
            self.controller.heading,
            45.0
        )

        self.assertAlmostEqual(
            self.controller.pitch,
            -30.0
        )


    def test_reposition_accepts_panda3d_vectors(self):

        self.controller.reposition(
            position=Point3(
                10.0,
                20.0,
                30.0
            ),
            orientation=Vec3(
                45.0,
                -30.0,
                0.0
            )
        )

        self.assert_position(
            10.0,
            20.0,
            30.0
        )

        self.assert_orientation(
            45.0,
            -30.0,
            0.0
        )


    def test_reposition_preserves_free_flight(self):

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )


    def test_reposition_preserves_ground_level(self):

        self.set_ground_level()

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.GROUND_LEVEL
        )

        self.assert_position(
            10.0,
            20.0,
            1.7
        )


    def test_reposition_switches_to_ground_level(self):

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 0.0, 0.0),
            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.GROUND_LEVEL
        )

        self.assert_position(
            10.0,
            20.0,
            1.7
        )


    def test_reposition_switches_to_free_flight(self):

        self.set_ground_level()

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0),
            navigation_mode=NavigationMode.FREE_FLIGHT
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )

        self.assert_position(
            10.0,
            20.0,
            30.0
        )


    def test_reposition_clears_movement(self):

        self.activate_movement(
            "forward",
            "right",
            "boost"
        )

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_reposition_recenters_captured_mouse(self):

        self.window.movePointer.reset_mock()

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.window.movePointer.assert_called_once_with(
            0,
            640,
            360
        )


    def test_reposition_does_not_recenter_released_mouse(self):

        self.controller.release_mouse()

        self.window.movePointer.reset_mock()

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.window.movePointer.assert_not_called()


    def test_reposition_notifies_handler_once(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        handler.assert_called_once_with()


    def test_ground_level_reposition_notifies_once(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0),
            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        handler.assert_called_once_with()


    def test_reposition_notification_observes_final_state(self):

        def handler():

            self.assert_position(
                10.0,
                20.0,
                1.7
            )

            self.assert_orientation(
                45.0,
                -10.0,
                0.0
            )

            self.assertEqual(
                self.controller.navigation_mode,
                NavigationMode.GROUND_LEVEL
            )

        callback = Mock(
            side_effect=handler
        )

        self.controller.set_reposition_handler(
            callback
        )

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, -10.0, 0.0),
            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        callback.assert_called_once_with()


    def test_reposition_clamps_upper_pitch(self):

        self.controller.reposition(
            position=(0.0, 0.0, 10.0),
            orientation=(0.0, 120.0, 0.0)
        )

        self.assert_orientation(
            0.0,
            89.0,
            0.0
        )


    def test_reposition_clamps_lower_pitch(self):

        self.controller.reposition(
            position=(0.0, 0.0, 10.0),
            orientation=(0.0, -120.0, 0.0)
        )

        self.assert_orientation(
            0.0,
            -89.0,
            0.0
        )


    def test_reposition_normalises_heading(self):

        self.controller.reposition(
            position=(0.0, 0.0, 10.0),
            orientation=(450.0, 0.0, 0.0)
        )

        self.assert_orientation(
            90.0,
            0.0,
            0.0
        )


    def test_reposition_removes_roll(self):

        self.controller.reposition(
            position=(0.0, 0.0, 10.0),
            orientation=(45.0, 10.0, 30.0)
        )

        self.assert_orientation(
            45.0,
            10.0,
            0.0
        )


    def test_reposition_rejects_invalid_position(self):

        invalid_positions = (

            None,

            (1.0, 2.0),

            (1.0, 2.0, 3.0, 4.0),

            ("invalid", 2.0, 3.0),

            (float("nan"), 2.0, 3.0),

            (1.0, float("inf"), 3.0)
        )

        for position in invalid_positions:

            with self.subTest(position=position):

                with self.assertRaises(ValueError):

                    self.controller.reposition(
                        position=position,
                        orientation=(0.0, 0.0, 0.0)
                    )

                self.assert_position(
                    0.0,
                    0.0,
                    10.0
                )


    def test_reposition_rejects_invalid_orientation(self):

        invalid_orientations = (

            None,

            (1.0, 2.0),

            (1.0, 2.0, 3.0, 4.0),

            ("invalid", 2.0, 3.0),

            (float("nan"), 2.0, 3.0),

            (1.0, float("inf"), 3.0)
        )

        for orientation in invalid_orientations:

            with self.subTest(orientation=orientation):

                with self.assertRaises(ValueError):

                    self.controller.reposition(
                        position=(10.0, 20.0, 30.0),
                        orientation=orientation
                    )

                self.assert_position(
                    0.0,
                    0.0,
                    10.0
                )

                self.assert_orientation(
                    0.0,
                    0.0,
                    0.0
                )


    def test_reposition_rejects_invalid_navigation_mode(self):

        with self.assertRaises(ValueError):

            self.controller.reposition(
                position=(10.0, 20.0, 30.0),
                orientation=(45.0, 0.0, 0.0),
                navigation_mode="invalid"
            )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )

        self.assert_orientation(
            0.0,
            0.0,
            0.0
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )


    def test_invalid_reposition_does_not_notify(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        with self.assertRaises(ValueError):

            self.controller.reposition(
                position=None,
                orientation=(0.0, 0.0, 0.0)
            )

        handler.assert_not_called()


    def test_invalid_reposition_preserves_movement(self):

        self.activate_movement(
            "forward"
        )

        with self.assertRaises(ValueError):

            self.controller.reposition(
                position=None,
                orientation=(0.0, 0.0, 0.0)
            )

        self.assertTrue(
            self.controller.key_states["forward"]
        )


    def test_reposition_does_not_change_reset_position(self):

        initial_position = Point3(
            self.controller.initial_position
        )

        initial_orientation = Vec3(
            self.controller.initial_orientation
        )

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.assertEqual(
            self.controller.initial_position,
            initial_position
        )

        self.assertEqual(
            self.controller.initial_orientation,
            initial_orientation
        )


    def test_set_reset_position_updates_position(self):

        self.controller.set_reset_position(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.assertEqual(
            self.controller.initial_position,
            Point3(
                10.0,
                20.0,
                30.0
            )
        )


    def test_set_reset_position_updates_orientation(self):

        self.controller.set_reset_position(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.assertEqual(
            self.controller.initial_orientation,
            Vec3(
                45.0,
                10.0,
                0.0
            )
        )


    def test_set_reset_position_does_not_move_camera(self):

        self.controller.set_reset_position(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )

        self.assert_orientation(
            0.0,
            0.0,
            0.0
        )


    def test_set_reset_position_does_not_notify(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.set_reset_position(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        handler.assert_not_called()


    def test_set_reset_position_preserves_navigation_mode(self):

        self.set_ground_level()

        self.controller.set_reset_position(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.GROUND_LEVEL
        )


    def test_set_reset_position_copies_input_vectors(self):

        position = Point3(
            10.0,
            20.0,
            30.0
        )

        orientation = Vec3(
            45.0,
            10.0,
            0.0
        )

        self.controller.set_reset_position(
            position=position,
            orientation=orientation
        )

        position.setX(
            100.0
        )

        orientation.setX(
            90.0
        )

        self.assertEqual(
            self.controller.initial_position.x,
            10.0
        )

        self.assertEqual(
            self.controller.initial_orientation.x,
            45.0
        )


    def test_invalid_reset_orientation_preserves_reset_state(self):

        initial_position = Point3(
            self.controller.initial_position
        )

        initial_orientation = Vec3(
            self.controller.initial_orientation
        )

        with self.assertRaises(ValueError):

            self.controller.set_reset_position(
                position=(10.0, 20.0, 30.0),
                orientation=None
            )

        self.assertEqual(
            self.controller.initial_position,
            initial_position
        )

        self.assertEqual(
            self.controller.initial_orientation,
            initial_orientation
        )


    def test_reset_uses_updated_position_and_orientation(self):

        self.controller.set_reset_position(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.controller.reset_camera()

        self.assert_position(
            10.0,
            20.0,
            30.0
        )

        self.assert_orientation(
            45.0,
            10.0,
            0.0
        )


    def test_reset_after_ground_level_reposition(self):

        self.controller.set_reset_position(
            position=(0.0, -100.0, 100.0),
            orientation=(0.0, -45.0, 0.0)
        )

        self.controller.reposition(
            position=(10.0, 20.0, 0.0),
            orientation=(90.0, 0.0, 0.0),
            navigation_mode=NavigationMode.GROUND_LEVEL
        )

        self.controller.reset_camera()

        self.assert_position(
            0.0,
            -100.0,
            100.0
        )

        self.assert_orientation(
            0.0,
            -45.0,
            0.0
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )


    def test_movement_after_reposition_uses_new_orientation(self):

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(90.0, 0.0, 0.0)
        )

        self.activate_movement(
            "forward"
        )

        self.controller.update_movement(
            1.0
        )

        self.assert_position(
            0.0,
            20.0,
            30.0
        )


    def test_mouse_look_after_reposition(self):

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(45.0, 10.0, 0.0)
        )

        self.pointer.getX.return_value = 660

        self.pointer.getY.return_value = 380

        self.controller.update_mouse_look()

        self.assert_orientation(
            42.0,
            7.0,
            0.0
        )


    def test_reposition_synchronises_held_action_keys(self):

        button = KeyboardButton.asciiKey(
            "f"
        )

        action = Mock()

        self.controller.action_bindings[button] = (
            action
        )

        self.mouse_watcher.isButtonDown.side_effect = (
            lambda candidate: candidate == button
        )

        self.controller.reposition(
            position=(10.0, 20.0, 30.0),
            orientation=(0.0, 0.0, 0.0)
        )

        self.controller.update_action_keys()

        action.assert_not_called()


    def test_capture_state_returns_camera_state(self):

        state = self.controller.capture_state()

        self.assertIsInstance(
            state,
            CameraState
        )


    def test_capture_state_contains_current_position(self):

        self.camera.setPos(
            10.0,
            20.0,
            30.0
        )

        state = self.controller.capture_state()

        self.assertEqual(
            state.pose.position,
            (10.0, 20.0, 30.0)
        )


    def test_capture_state_contains_current_orientation(self):

        self.set_camera_orientation(
            heading=45.0,
            pitch=-20.0
        )

        state = self.controller.capture_state()

        self.assertEqual(
            state.pose.orientation,
            (45.0, -20.0, 0.0)
        )


    def test_capture_state_contains_reset_pose(self):

        self.controller.set_reset_position(
            position=(100.0, 200.0, 300.0),
            orientation=(0.0, -45.0, 0.0)
        )

        state = self.controller.capture_state()

        self.assertEqual(
            state.reset_pose.position,
            (100.0, 200.0, 300.0)
        )

        self.assertEqual(
            state.reset_pose.orientation,
            (0.0, -45.0, 0.0)
        )


    def test_capture_state_contains_navigation_mode(self):

        self.set_ground_level()

        state = self.controller.capture_state()

        self.assertEqual(
            state.navigation_mode,
            NavigationMode.GROUND_LEVEL
        )


    def test_camera_state_is_immutable(self):

        state = self.controller.capture_state()

        with self.assertRaises(FrozenInstanceError):

            state.navigation_mode = (
                NavigationMode.GROUND_LEVEL
            )


    def test_captured_state_is_independent_of_camera(self):

        state = self.controller.capture_state()

        self.camera.setPos(
            100.0,
            200.0,
            300.0
        )

        self.assertEqual(
            state.pose.position,
            (0.0, 0.0, 10.0)
        )


    def test_capture_state_does_not_notify(self):

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.capture_state()

        handler.assert_not_called()


    def test_restore_state_restores_position(self):

        state = self.controller.capture_state()

        self.camera.setPos(
            100.0,
            200.0,
            300.0
        )

        self.controller.restore_state(
            state
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_restore_state_restores_orientation(self):

        self.set_camera_orientation(
            heading=45.0,
            pitch=-20.0
        )

        state = self.controller.capture_state()

        self.set_camera_orientation(
            heading=90.0,
            pitch=30.0
        )

        self.controller.restore_state(
            state
        )

        self.assert_orientation(
            45.0,
            -20.0,
            0.0
        )


    def test_restore_state_restores_free_flight(self):

        state = self.controller.capture_state()

        self.set_ground_level()

        self.controller.restore_state(
            state
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.FREE_FLIGHT
        )

        self.assert_position(
            0.0,
            0.0,
            10.0
        )


    def test_restore_state_restores_ground_level(self):

        self.set_ground_level()

        state = self.controller.capture_state()

        self.controller.set_navigation_mode(
            NavigationMode.FREE_FLIGHT
        )

        self.camera.setZ(
            100.0
        )

        self.controller.restore_state(
            state
        )

        self.assertEqual(
            self.controller.navigation_mode,
            NavigationMode.GROUND_LEVEL
        )

        self.assert_position(
            0.0,
            0.0,
            1.7
        )


    def test_restore_state_restores_reset_target(self):

        state = self.controller.capture_state()

        self.controller.set_reset_position(
            position=(100.0, 200.0, 300.0),
            orientation=(45.0, -45.0, 0.0)
        )

        self.controller.restore_state(
            state
        )

        self.assertEqual(
            tuple(self.controller.initial_position),
            state.reset_pose.position
        )

        self.assertEqual(
            tuple(self.controller.initial_orientation),
            state.reset_pose.orientation
        )


    def test_reset_after_state_restoration(self):

        state = self.controller.capture_state()

        self.controller.set_reset_position(
            position=(100.0, 200.0, 300.0),
            orientation=(45.0, -45.0, 0.0)
        )

        self.controller.restore_state(
            state
        )

        self.camera.setPos(
            10.0,
            20.0,
            30.0
        )

        self.controller.reset_camera()

        self.assert_position(
            0.0,
            0.0,
            10.0
        )

        self.assert_orientation(
            0.0,
            0.0,
            0.0
        )


    def test_restore_state_clears_movement(self):

        state = self.controller.capture_state()

        self.activate_movement(
            "forward",
            "right",
            "boost"
        )

        self.controller.restore_state(
            state
        )

        self.assertFalse(
            any(
                self.controller.key_states.values()
            )
        )


    def test_restore_state_notifies_once(self):

        state = self.controller.capture_state()

        handler = Mock()

        self.controller.set_reposition_handler(
            handler
        )

        self.controller.restore_state(
            state
        )

        handler.assert_called_once_with()


    def test_restore_notification_observes_reset_target(self):

        state = self.controller.capture_state()

        self.controller.set_reset_position(
            position=(100.0, 200.0, 300.0),
            orientation=(45.0, -45.0, 0.0)
        )

        def handler():

            self.assertEqual(
                tuple(self.controller.initial_position),
                state.reset_pose.position
            )

            self.assertEqual(
                tuple(self.controller.initial_orientation),
                state.reset_pose.orientation
            )

        callback = Mock(
            side_effect=handler
        )

        self.controller.set_reposition_handler(
            callback
        )

        self.controller.restore_state(
            state
        )

        callback.assert_called_once_with()


    def test_restore_state_preserves_released_mouse(self):

        state = self.controller.capture_state()

        self.controller.release_mouse()

        self.window.movePointer.reset_mock()

        self.controller.restore_state(
            state
        )

        self.assertFalse(
            self.controller.mouse_captured
        )

        self.window.movePointer.assert_not_called()


    def test_restore_invalid_state_rejected(self):

        with self.assertRaises(TypeError):

            self.controller.restore_state(
                None
            )


    def test_restore_invalid_pose_preserves_reset_target(self):

        original_state = (
            self.controller.capture_state()
        )

        state = CameraState(
            pose=CameraPose(
                position=(float("nan"), 0.0, 0.0),
                orientation=(0.0, 0.0, 0.0)
            ),
            reset_pose=CameraPose(
                position=(100.0, 200.0, 300.0),
                orientation=(0.0, -45.0, 0.0)
            ),
            navigation_mode=NavigationMode.FREE_FLIGHT
        )

        with self.assertRaises(ValueError):

            self.controller.restore_state(
                state
            )

        self.assertEqual(
            self.controller.capture_state(),
            original_state
        )


    def test_restore_invalid_reset_pose_preserves_camera(self):

        original_state = (
            self.controller.capture_state()
        )

        state = CameraState(
            pose=CameraPose(
                position=(10.0, 20.0, 30.0),
                orientation=(45.0, 0.0, 0.0)
            ),
            reset_pose=CameraPose(
                position=(float("inf"), 0.0, 0.0),
                orientation=(0.0, -45.0, 0.0)
            ),
            navigation_mode=NavigationMode.FREE_FLIGHT
        )

        with self.assertRaises(ValueError):

            self.controller.restore_state(
                state
            )

        self.assertEqual(
            self.controller.capture_state(),
            original_state
        )


    def test_restore_invalid_navigation_mode_preserves_state(self):

        original_state = (
            self.controller.capture_state()
        )

        state = CameraState(
            pose=CameraPose(
                position=(10.0, 20.0, 30.0),
                orientation=(45.0, 0.0, 0.0)
            ),
            reset_pose=original_state.reset_pose,
            navigation_mode="invalid"
        )

        with self.assertRaises(ValueError):

            self.controller.restore_state(
                state
            )

        self.assertEqual(
            self.controller.capture_state(),
            original_state
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )