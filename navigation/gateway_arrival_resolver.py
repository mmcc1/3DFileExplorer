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

import math

import ntpath

from layout.environment_layout import EnvironmentLayout

from models.gateway_arrival import GatewayArrival

from models.gateway_type import GatewayType

from layout.drive_hub_layout import DriveHubLayout

from models.environment_location import EnvironmentLocation


class GatewayArrivalResolver:

    def __init__(
        self,
        arrival_clearance=3.0,
        minimum_clearance=0.5,
        arrival_height=1.7
    ):

        properties = {

            "arrival_clearance": arrival_clearance,

            "minimum_clearance": minimum_clearance,

            "arrival_height": arrival_height
        }

        for name, value in properties.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"{name} must be positive and finite."
                )

        if minimum_clearance > arrival_clearance:

            raise ValueError(
                "Minimum clearance cannot exceed "
                "arrival clearance."
            )

        self.arrival_clearance = arrival_clearance

        self.minimum_clearance = minimum_clearance

        self.arrival_height = arrival_height


    def resolve(
        self,
        previous_directory_path,
        destination_layout,
        departure_gateway_type
    ):

        previous_path = self.normalise_path(
            previous_directory_path
        )

        previous_location = EnvironmentLocation.directory(
            previous_path
        )

        arrival = self.resolve_location(

            previous_location=previous_location,

            destination_layout=destination_layout,

            departure_gateway_type=departure_gateway_type
        )

        return arrival


    def resolve_location(
        self,
        previous_location,
        destination_layout,
        departure_gateway_type
    ):

        if not isinstance(

            destination_layout,

            (
                EnvironmentLayout,
                DriveHubLayout
            )
        ):

            raise TypeError(
                "Expected an environment layout."
            )

        if not isinstance(

            departure_gateway_type,

            GatewayType
        ):

            raise ValueError(
                "Invalid departure gateway type."
            )

        if not isinstance(

            previous_location,

            EnvironmentLocation
        ):

            raise TypeError(
                "Expected an environment location."
            )

        reciprocal_gateway = self.find_reciprocal_gateway_for_location(

            previous_location=previous_location,

            destination_layout=destination_layout,

            departure_gateway_type=departure_gateway_type
        )

        if reciprocal_gateway is not None:

            arrival = self.create_gateway_arrival(

                gateway=reciprocal_gateway,

                destination_layout=destination_layout
            )

            if arrival is not None:

                return arrival

        return self.create_fallback_arrival(
            destination_layout
        )


    @staticmethod
    def normalise_path(
        path
    ):

        if not isinstance(
            path,
            str
        ) or not path.strip():

            raise ValueError(
                "Directory path cannot be empty."
            )

        normalised_path = ntpath.normpath(
            path
        )

        normalised_path = ntpath.normcase(
            normalised_path
        )

        return normalised_path


    @staticmethod
    def get_reciprocal_gateway_type(
        departure_gateway_type
    ):

        reciprocal_types = {

            GatewayType.CHILD_DIRECTORY:
                GatewayType.PARENT_DIRECTORY,

            GatewayType.PARENT_DIRECTORY:
                GatewayType.CHILD_DIRECTORY,

            GatewayType.DRIVE:
                GatewayType.DRIVE_HUB,

            GatewayType.DRIVE_HUB:
                GatewayType.DRIVE
        }

        return reciprocal_types.get(
            departure_gateway_type
        )


    def find_reciprocal_gateway(
        self,
        previous_directory_path,
        destination_layout,
        departure_gateway_type
    ):

        previous_path = self.normalise_path(
            previous_directory_path
        )

        previous_location = EnvironmentLocation.directory(
            previous_path
        )

        gateway = self.find_reciprocal_gateway_for_location(

            previous_location=previous_location,

            destination_layout=destination_layout,

            departure_gateway_type=departure_gateway_type
        )

        return gateway


    def find_reciprocal_gateway_for_location(
        self,
        previous_location,
        destination_layout,
        departure_gateway_type
    ):

        reciprocal_type = self.get_reciprocal_gateway_type(
            departure_gateway_type
        )

        if reciprocal_type is None:

            return None

        placements = (
            destination_layout.get_gateway_placements()
        )

        for placement in placements:

            if placement.gateway_type != reciprocal_type:

                continue

            destination_location = (
                placement.metadata.destination_location
            )

            if destination_location == previous_location:

                return placement

        return None


    def create_gateway_arrival(
        self,
        gateway,
        destination_layout
    ):

        x, y, z = gateway.position

        heading = gateway.heading

        depth = gateway.visual_properties.depth

        values = (
            x,
            y,
            z,
            heading,
            depth
        )

        if not all(
            math.isfinite(value)
            for value in values
        ):

            return None

        if depth <= 0:

            return None

        heading = self.normalise_heading(
            heading
        )

        forward_x, forward_y = (
            self.calculate_forward_direction(
                heading
            )
        )

        directions = self.order_arrival_directions(
            gateway_position=gateway.position,
            forward_direction=(forward_x, forward_y),
            navigation_origin=destination_layout.navigation_origin,
            heading=heading
        )

        for direction_x, direction_y, arrival_heading in directions:

            arrival = self.calculate_arrival(
                gateway=gateway,
                destination_layout=destination_layout,
                direction_x=direction_x,
                direction_y=direction_y,
                heading=arrival_heading
            )

            if arrival is not None:

                return arrival

        return None


    @staticmethod
    def normalise_heading(
        heading
    ):

        heading = (
            (heading + 180.0) % 360.0
        ) - 180.0

        return heading


    @staticmethod
    def calculate_forward_direction(
        heading
    ):

        radians = math.radians(
            heading
        )

        # Panda3D heading rotates the local positive
        # Y axis towards negative X.

        direction_x = -math.sin(
            radians
        )

        direction_y = math.cos(
            radians
        )

        if abs(direction_x) < 1e-12:

            direction_x = 0.0

        if abs(direction_y) < 1e-12:

            direction_y = 0.0

        return (
            direction_x,
            direction_y
        )


    def order_arrival_directions(
        self,
        gateway_position,
        forward_direction,
        navigation_origin,
        heading
    ):

        gateway_x, gateway_y, _ = (
            gateway_position
        )

        origin_x, origin_y, _ = (
            navigation_origin
        )

        forward_x, forward_y = (
            forward_direction
        )

        target_x = (
            origin_x - gateway_x
        )

        target_y = (
            origin_y - gateway_y
        )

        alignment = (

            forward_x * target_x

            +

            forward_y * target_y
        )

        forward = (
            forward_x,
            forward_y,
            heading
        )

        backward = (
            -forward_x,
            -forward_y,
            self.normalise_heading(
                heading + 180.0
            )
        )

        # Prefer the side facing the navigation
        # origin, but permit the opposite side
        # when the preferred side has insufficient
        # approach clearance.

        if alignment < 0:

            return (
                backward,
                forward
            )

        return (
            forward,
            backward
        )


    def calculate_arrival(
        self,
        gateway,
        destination_layout,
        direction_x,
        direction_y,
        heading
    ):

        x, y, z = gateway.position

        reserved_distance = (
            self.calculate_reserved_distance(

                gateway=gateway,

                direction_x=direction_x,

                direction_y=direction_y
            )
        )
        
        environment_distance = (
            self.calculate_available_distance(
                bounds=destination_layout.bounds,
                x=x,
                y=y,
                direction_x=direction_x,
                direction_y=direction_y
            )
        )

        available_distance = min(
            reserved_distance,
            environment_distance
        )

        half_depth = (
            gateway.visual_properties.depth / 2
        )

        available_clearance = (
            available_distance - half_depth
        )

        if (
            available_clearance < self.minimum_clearance

            and not math.isclose(
                available_clearance,
                self.minimum_clearance,
                rel_tol=0.0,
                abs_tol=1e-9
            )
        ):

            return None

        clearance = min(
            self.arrival_clearance,
            available_clearance
        )

        offset = (
            half_depth + clearance
        )

        arrival_x = (
            x + direction_x * offset
        )

        arrival_y = (
            y + direction_y * offset
        )

        arrival_z = (
            z + self.arrival_height
        )

        if not gateway.reserved_bounds.contains(
            arrival_x,
            arrival_y
        ):

            return None

        if not destination_layout.bounds.contains(
            arrival_x,
            arrival_y
        ):

            return None

        arrival = GatewayArrival(
            position=(
                arrival_x,
                arrival_y,
                arrival_z
            ),
            orientation=(
                heading,
                0.0,
                0.0
            ),
            reciprocal_gateway=gateway
        )

        return arrival


    def calculate_reserved_distance(
        self,
        gateway,
        direction_x,
        direction_y
    ):

        if gateway.has_reserved_plot:

            # Arrival directions follow the gateway's
            # local depth axis. The oriented plot is
            # centred on and aligned with the gateway.

            distance = (
                gateway.reserved_plot.depth / 2.0
            )

            return distance

        x, y, _ = gateway.position

        distance = self.calculate_available_distance(

            bounds=gateway.reserved_bounds,

            x=x,

            y=y,

            direction_x=direction_x,

            direction_y=direction_y
        )

        return distance


    @staticmethod
    def calculate_available_distance(
        bounds,
        x,
        y,
        direction_x,
        direction_y
    ):

        if not bounds.contains(
            x,
            y
        ):

            return 0.0

        distances = []

        if direction_x > 0:

            distances.append(
                (bounds.maximum_x - x)
                / direction_x
            )

        elif direction_x < 0:

            distances.append(
                (bounds.minimum_x - x)
                / direction_x
            )

        if direction_y > 0:

            distances.append(
                (bounds.maximum_y - y)
                / direction_y
            )

        elif direction_y < 0:

            distances.append(
                (bounds.minimum_y - y)
                / direction_y
            )

        if not distances:

            return 0.0

        distance = min(
            distances
        )

        return max(
            0.0,
            distance
        )


    def create_fallback_arrival(
        self,
        destination_layout
    ):

        x, y, z = (
            destination_layout.navigation_origin
        )

        arrival = GatewayArrival(
            position=(
                x,
                y,
                z + self.arrival_height
            ),
            orientation=(
                0.0,
                0.0,
                0.0
            )
        )

        return arrival