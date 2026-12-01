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

from panda3d.core import Point3

from models.gateway_crossing_event import GatewayCrossingEvent

from navigation.gateway_crossing_detector import GatewayCrossingDetector


class GatewayCrossingMonitor:

    def __init__(
        self,
        app,
        gateway_provider,
        crossing_handler
    ):

        self.app = app

        self.camera = app.camera

        self.gateway_provider = gateway_provider

        self.crossing_handler = crossing_handler

        self.detector = GatewayCrossingDetector()

        self.previous_positions = {}

        self.enabled = True

        self.task_name = (
            f"gateway_crossing_monitor_{id(self)}"
        )

        self.reset()

        self.app.taskMgr.add(
            self.update,
            self.task_name,
            sort=10
        )


    def update(
        self,
        task
    ):

        if not self.enabled:

            return task.cont

        current_position = self.camera.getPos(
            self.app.render
        )

        gateways = tuple(
            self.gateway_provider()
        )

        next_positions = {}

        crossings = []

        for gateway in gateways:

            if gateway.node is None:

                continue

            if gateway.metadata is None:

                continue

            local_current_position = (
                gateway.node.getRelativePoint(
                    self.app.render,
                    current_position
                )
            )

            previous_position = (
                self.previous_positions.get(
                    gateway
                )
            )

            # Preserve the last non-plane position when
            # the camera lands exactly on the gateway plane.

            if local_current_position.y == 0:

                if previous_position is not None:

                    next_positions[gateway] = (
                        previous_position
                    )

                continue

            next_positions[gateway] = Point3(
                local_current_position
            )

            if previous_position is None:

                continue

            intersection = self.detect_crossing(
                gateway,
                previous_position,
                local_current_position
            )

            if intersection is not None:

                crossings.append(
                    (gateway, intersection)
                )

        self.previous_positions = next_positions

        if crossings:

            self.dispatch_first_crossing(
                crossings
            )

        return task.cont


    def detect_crossing(
        self,
        gateway,
        previous_position,
        current_position
    ):

        properties = gateway.visual_properties

        intersection = self.detector.detect(
            previous_position=previous_position,
            current_position=current_position,
            entrance_width=properties.entrance_width,
            entrance_height=properties.entrance_height
        )

        return intersection


    def dispatch_first_crossing(
        self,
        crossings
    ):

        gateway, intersection = min(
            crossings,
            key=lambda crossing: (
                crossing[1].segment_fraction
            )
        )

        local_position = Point3(
            *intersection.position
        )

        world_position = (
            self.app.render.getRelativePoint(
                gateway.node,
                local_position
            )
        )

        event = GatewayCrossingEvent(
            metadata=gateway.metadata,
            intersection=intersection,
            world_position=(
                world_position.x,
                world_position.y,
                world_position.z
            )
        )

        self.crossing_handler(
            event
        )


    def reset(self):

        self.previous_positions = {}

        current_position = self.camera.getPos(
            self.app.render
        )

        for gateway in self.gateway_provider():

            if gateway.node is None:

                continue

            if gateway.metadata is None:

                continue

            local_position = (
                gateway.node.getRelativePoint(
                    self.app.render,
                    current_position
                )
            )

            if local_position.y != 0:

                self.previous_positions[gateway] = (
                    Point3(local_position)
                )


    def enable(self):

        self.reset()

        self.enabled = True


    def disable(self):

        self.enabled = False

        self.previous_positions.clear()


    def destroy(self):

        self.disable()

        self.app.taskMgr.remove(
            self.task_name
        )