#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

from direct.showbase.DirectObject import DirectObject

from panda3d.core import ClockObject
from panda3d.core import Vec3
from panda3d.core import WindowProperties
from navigation.navigation_mode import NavigationMode
from panda3d.core import KeyboardButton
from models.camera_pose import CameraPose

from models.camera_state import CameraState

import math

from panda3d.core import Point3



class CameraController(DirectObject):

    def __init__(
        self,
        app,
        movement_speed=10.0,
        boost_multiplier=3.0,
        mouse_sensitivity=0.15,
        ground_movement_speed=4.0,
        ground_boost_multiplier=2.0,
        eye_height=1.7
    ):

        super().__init__()

        self.app = app

        self.camera = app.camera

        self.window = app.win

        self.reposition_handler = None

        self.clock = ClockObject.getGlobalClock()

        self.movement_speed = movement_speed

        self.boost_multiplier = boost_multiplier

        self.mouse_sensitivity = mouse_sensitivity

        self.ground_movement_speed = ground_movement_speed

        self.ground_boost_multiplier = ground_boost_multiplier

        self.eye_height = eye_height

        self.navigation_mode = NavigationMode.FREE_FLIGHT

        self.initial_position = self.camera.getPos(
            self.app.render
        )

        self.initial_orientation = self.camera.getHpr(
            self.app.render
        )

        self.heading = self.camera.getH()

        self.pitch = self.camera.getP()

        self.mouse_captured = False

        self.key_states = {
            "forward": False,
            "backward": False,
            "left": False,
            "right": False,
            "ascend": False,
            "descend": False,
            "boost": False
        }

        self.action_bindings = {
            KeyboardButton.asciiKey("f"): self.toggle_navigation_mode,
            KeyboardButton.asciiKey("r"): self.reset_camera
        }

        self.action_key_states = {
            button: False
            for button in self.action_bindings
        }

        self.task_name = f"camera_update_{id(self)}"

        self.register_events()

        self.capture_mouse()

        self.app.taskMgr.add(
            self.update,
            self.task_name
        )


    def register_events(self):

        self.accept(
            "escape",
            self.release_mouse
        )

        self.accept(
            "mouse1",
            self.capture_mouse
        )

        self.accept(
            "window-event",
            self.handle_window_event
        )


    def clear_key_states(self):

        for action in self.key_states:

            self.key_states[action] = False


    def capture_mouse(self):

        if self.mouse_captured:

            return

        self.clear_key_states()

        self.synchronise_action_keys()

        properties = WindowProperties()

        properties.setCursorHidden(True)

        properties.setMouseMode(
            WindowProperties.M_absolute
        )

        self.window.requestProperties(
            properties
        )

        self.mouse_captured = True

        self.centre_mouse()


    def release_mouse(self):

        self.mouse_captured = False

        self.clear_key_states()

        properties = WindowProperties()

        properties.setCursorHidden(False)

        self.window.requestProperties(
            properties
        )


    def centre_mouse(self):

        centre_x = self.window.getXSize() // 2

        centre_y = self.window.getYSize() // 2

        return self.window.movePointer(
            0,
            centre_x,
            centre_y
        )


    def handle_window_event(
        self,
        window
    ):

        if window != self.window:

            return

        properties = window.getProperties()

        if not properties.getForeground():

            self.release_mouse()


    def update(
        self,
        task
    ):

        if not self.mouse_captured:

            return task.cont

        # Limit movement after a stall or application
        # suspension to prevent sudden camera jumps.

        delta_time = min(
            self.clock.getDt(),
            0.1
        )

        self.update_action_keys()

        self.update_key_states()

        self.update_mouse_look()

        self.update_movement(
            delta_time
        )

        return task.cont


    def update_mouse_look(self):

        if not self.window.hasPointer(0):

            return

        pointer = self.window.getPointer(0)

        centre_x = self.window.getXSize() // 2

        centre_y = self.window.getYSize() // 2

        delta_x = pointer.getX() - centre_x

        delta_y = pointer.getY() - centre_y

        if not self.centre_mouse():

            return

        self.heading -= (
            delta_x * self.mouse_sensitivity
        )

        self.pitch -= (
            delta_y * self.mouse_sensitivity
        )

        self.pitch = max(
            -89.0,
            min(89.0, self.pitch)
        )

        self.camera.setHpr(
            self.heading,
            self.pitch,
            0
        )


    def update_movement(
        self,
        delta_time
    ):

        movement = Vec3(
            0,
            0,
            0
        )

        orientation = self.camera.getQuat(
            self.app.render
        )

        forward = orientation.getForward()

        right = orientation.getRight()

        up = Vec3(
            0,
            0,
            1
        )

        is_ground_level = (
            self.navigation_mode == NavigationMode.GROUND_LEVEL
        )

        if is_ground_level:

            # Project the movement vectors onto the
            # horizontal plane independently of camera pitch.

            forward.setZ(0)

            right.setZ(0)

            forward.normalize()

            right.normalize()

        if self.key_states["forward"]:

            movement += forward

        if self.key_states["backward"]:

            movement -= forward

        if self.key_states["right"]:

            movement += right

        if self.key_states["left"]:

            movement -= right

        if not is_ground_level:

            if self.key_states["ascend"]:

                movement += up

            if self.key_states["descend"]:

                movement -= up

        if movement.lengthSquared() == 0:

            return

        movement.normalize()

        if is_ground_level:

            speed = self.ground_movement_speed

            boost_multiplier = self.ground_boost_multiplier

        else:

            speed = self.movement_speed

            boost_multiplier = self.boost_multiplier

        if self.key_states["boost"]:

            speed *= boost_multiplier

        displacement = (
            movement * speed * delta_time
        )

        position = self.camera.getPos(
            self.app.render
        )

        new_position = position + displacement

        if is_ground_level:

            new_position.setZ(
                self.eye_height
            )

        self.camera.setPos(
            self.app.render,
            new_position
        )


    @staticmethod
    def validate_position(
        position
    ):

        try:

            x, y, z = position

            coordinates = (

                float(x),

                float(y),

                float(z)
            )

        except (TypeError, ValueError, OverflowError) as exception:

            raise ValueError(
                "Camera position must contain "
                "three numeric coordinates."
            ) from exception

        if not all(
            math.isfinite(value)
            for value in coordinates
        ):

            raise ValueError(
                "Camera position must contain "
                "finite coordinates."
            )

        result = Point3(
            *coordinates
        )

        if not all(
            math.isfinite(value)
            for value in result
        ):

            raise ValueError(
                "Camera position exceeds the "
                "supported coordinate range."
            )

        return result


    @staticmethod
    def validate_orientation(
        orientation
    ):

        try:

            heading, pitch, roll = orientation

            coordinates = (

                float(heading),

                float(pitch),

                float(roll)
            )

        except (TypeError, ValueError, OverflowError) as exception:

            raise ValueError(
                "Camera orientation must contain "
                "three numeric coordinates."
            ) from exception

        if not all(
            math.isfinite(value)
            for value in coordinates
        ):

            raise ValueError(
                "Camera orientation must contain "
                "finite coordinates."
            )

        heading, pitch, roll = coordinates

        heading = (
            (heading + 180.0) % 360.0
        ) - 180.0

        pitch = max(
            -89.0,
            min(89.0, pitch)
        )

        result = Vec3(
            heading,
            pitch,
            0.0
        )

        return result

    def reposition(
        self,
        position,
        orientation,
        navigation_mode=None
    ):

        target_position = self.validate_position(
            position
        )

        target_orientation = self.validate_orientation(
            orientation
        )

        if navigation_mode is None:

            navigation_mode = (
                self.navigation_mode
            )

        if not isinstance(
            navigation_mode,
            NavigationMode
        ):

            raise ValueError(
                "Invalid navigation mode."
            )

        if navigation_mode == NavigationMode.GROUND_LEVEL:

            target_position.setZ(
                self.eye_height
            )

        previous_mode = self.navigation_mode

        self.navigation_mode = navigation_mode

        self.clear_key_states()

        self.camera.setPos(
            self.app.render,
            target_position
        )

        self.camera.setHpr(
            self.app.render,
            target_orientation
        )

        self.heading = self.camera.getH()

        self.pitch = self.camera.getP()

        if self.mouse_captured:

            self.synchronise_action_keys()

            self.centre_mouse()

        if previous_mode != navigation_mode:

            print(
                f"Navigation mode: "
                f"{navigation_mode.value}"
            )

        # Notify only after the complete camera
        # transformation has been applied.

        self.notify_repositioned()


    def set_reset_position(
        self,
        position,
        orientation
    ):

        target_position = self.validate_position(
            position
        )

        target_orientation = self.validate_orientation(
            orientation
        )

        self.initial_position = target_position

        self.initial_orientation = target_orientation


    def capture_state(self):

        position = self.camera.getPos(
            self.app.render
        )

        orientation = self.camera.getHpr(
            self.app.render
        )

        pose = CameraPose(
            position=tuple(position),
            orientation=tuple(orientation)
        )

        reset_pose = CameraPose(
            position=tuple(self.initial_position),
            orientation=tuple(self.initial_orientation)
        )

        state = CameraState(
            pose=pose,
            reset_pose=reset_pose,
            navigation_mode=self.navigation_mode
        )

        return state


    def restore_state(
        self,
        state
    ):

        if not isinstance(
            state,
            CameraState
        ):

            raise TypeError(
                "Expected a camera state."
            )

        # Validate the complete state before changing
        # either the camera or its reset target.

        self.validate_position(
            state.pose.position
        )

        self.validate_orientation(
            state.pose.orientation
        )

        self.validate_position(
            state.reset_pose.position
        )

        self.validate_orientation(
            state.reset_pose.orientation
        )

        if not isinstance(
            state.navigation_mode,
            NavigationMode
        ):

            raise ValueError(
                "Invalid navigation mode."
            )

        self.set_reset_position(
            position=state.reset_pose.position,
            orientation=state.reset_pose.orientation
        )

        self.reposition(
            position=state.pose.position,
            orientation=state.pose.orientation,
            navigation_mode=state.navigation_mode
        )


    def reset_camera(self):

        self.reposition(
            position=self.initial_position,
            orientation=self.initial_orientation,
            navigation_mode=NavigationMode.FREE_FLIGHT
        )


    def destroy(self):

        self.app.taskMgr.remove(
            self.task_name
        )

        self.ignoreAll()

        self.release_mouse()

    
    def toggle_navigation_mode(self):

        if self.navigation_mode == NavigationMode.FREE_FLIGHT:

            self.set_navigation_mode(
                NavigationMode.GROUND_LEVEL
            )

        else:

            self.set_navigation_mode(
                NavigationMode.FREE_FLIGHT
            )


    def set_navigation_mode(
        self,
        navigation_mode
    ):

        if not isinstance(navigation_mode, NavigationMode):

            raise ValueError(
                "Invalid navigation mode."
            )

        if self.navigation_mode == navigation_mode:

            return

        self.navigation_mode = navigation_mode

        self.clear_key_states()

        if self.navigation_mode == NavigationMode.GROUND_LEVEL:

            self.camera.setZ(
                self.app.render,
                self.eye_height
            )

            self.notify_repositioned()

        print(
            f"Navigation mode: {self.navigation_mode.value}"
        )

    
    def update_key_states(self):

        mouse_watcher = self.app.mouseWatcherNode

        key_bindings = {
            "forward": KeyboardButton.asciiKey("w"),
            "backward": KeyboardButton.asciiKey("s"),
            "left": KeyboardButton.asciiKey("a"),
            "right": KeyboardButton.asciiKey("d"),
            "ascend": KeyboardButton.space(),
            "descend": KeyboardButton.control(),
            "boost": KeyboardButton.shift()
        }

        for action, button in key_bindings.items():

            self.key_states[action] = (
                mouse_watcher.isButtonDown(button)
            )


    def update_action_keys(self):

        mouse_watcher = self.app.mouseWatcherNode

        for button, action in self.action_bindings.items():

            is_pressed = mouse_watcher.isButtonDown(
                button
            )

            was_pressed = self.action_key_states[button]

            self.action_key_states[button] = is_pressed

            if is_pressed and not was_pressed:

                action()

    
    def synchronise_action_keys(self):

        mouse_watcher = self.app.mouseWatcherNode

        for button in self.action_bindings:

            self.action_key_states[button] = (
                mouse_watcher.isButtonDown(button)
            )



    def set_reposition_handler(
        self,
        handler
    ):

        self.reposition_handler = handler


    def notify_repositioned(self):

        if self.reposition_handler is not None:

            self.reposition_handler()