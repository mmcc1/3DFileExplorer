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

from dataclasses import dataclass

from spatial.gateway_signage_policy import GatewaySignagePolicy


def normalise_position(
    position,
    name
):

    try:

        coordinates = tuple(
            position
        )

    except TypeError:

        raise ValueError(
            f"{name} must contain three finite coordinates."
        ) from None

    if len(coordinates) != 3:

        raise ValueError(
            f"{name} must contain three finite coordinates."
        )

    normalised = []

    for coordinate in coordinates:

        if (
            isinstance(coordinate, bool)
            or not isinstance(coordinate, (int, float))
        ):

            raise ValueError(
                f"{name} must contain three finite coordinates."
            )

        try:

            coordinate = float(
                coordinate
            )

        except OverflowError:

            raise ValueError(
                f"{name} must contain three finite coordinates."
            ) from None

        if not math.isfinite(coordinate):

            raise ValueError(
                f"{name} must contain three finite coordinates."
            )

        normalised.append(
            coordinate
        )

    return tuple(
        normalised
    )


@dataclass(frozen=True)
class GatewaySignageState:

    gateway_id: int

    position: tuple[float, float, float]

    is_materialised: bool = False

    has_metadata: bool = True


    def __post_init__(self):

        if (
            isinstance(self.gateway_id, bool)
            or not isinstance(self.gateway_id, int)
            or self.gateway_id < 0
        ):

            raise ValueError(
                "Gateway ID must be a non-negative integer."
            )

        position = normalise_position(
            self.position,
            "Gateway position"
        )

        object.__setattr__(
            self,
            "position",
            position
        )

        if not isinstance(
            self.is_materialised,
            bool
        ):

            raise ValueError(
                "Materialised state must be a boolean."
            )

        if not isinstance(
            self.has_metadata,
            bool
        ):

            raise ValueError(
                "Metadata state must be a boolean."
            )


@dataclass(frozen=True)
class GatewaySignageSelection:

    desired_gateway_ids: tuple[int, ...]

    creation_gateway_ids: tuple[int, ...]

    release_gateway_ids: tuple[int, ...]

    retained_gateway_ids: tuple[int, ...]

    current_materialised_count: int


    @property
    def desired_count(self):

        return len(
            self.desired_gateway_ids
        )


    @property
    def creation_count(self):

        return len(
            self.creation_gateway_ids
        )


    @property
    def release_count(self):

        return len(
            self.release_gateway_ids
        )


    @property
    def retained_count(self):

        return len(
            self.retained_gateway_ids
        )


    @property
    def projected_materialised_count(self):

        return (
            self.current_materialised_count
            - self.release_count
            + self.creation_count
        )


    @property
    def has_changes(self):

        return (
            self.creation_count > 0
            or self.release_count > 0
        )


class GatewaySignageSelector:

    def __init__(
        self,
        policy=None
    ):

        if policy is None:

            policy = GatewaySignagePolicy()

        if not isinstance(
            policy,
            GatewaySignagePolicy
        ):

            raise ValueError(
                "Policy must be a GatewaySignagePolicy."
            )

        self.policy = policy


    def select(
        self,
        camera_position,
        gateway_states
    ):

        camera_position = normalise_position(
            camera_position,
            "Camera position"
        )

        gateway_states = self.validate_gateway_states(
            gateway_states
        )

        distances = self.calculate_distances(
            camera_position,
            gateway_states
        )

        desired_states = self.select_desired_states(
            gateway_states,
            distances
        )

        desired_gateway_ids = tuple(

            state.gateway_id

            for state in desired_states
        )

        desired_ids = set(
            desired_gateway_ids
        )

        materialised_states = tuple(

            state

            for state in gateway_states

            if state.is_materialised
        )

        release_states = self.select_release_states(
            materialised_states,
            desired_ids,
            distances
        )

        release_gateway_ids = tuple(

            state.gateway_id

            for state in release_states
        )

        release_ids = set(
            release_gateway_ids
        )

        retained_gateway_ids = tuple(
            sorted(

                state.gateway_id

                for state in materialised_states

                if state.gateway_id not in release_ids
            )
        )

        creation_states = self.select_creation_states(
            desired_states,
            len(materialised_states),
            len(release_states)
        )

        creation_gateway_ids = tuple(

            state.gateway_id

            for state in creation_states
        )

        return GatewaySignageSelection(

            desired_gateway_ids=desired_gateway_ids,

            creation_gateway_ids=creation_gateway_ids,

            release_gateway_ids=release_gateway_ids,

            retained_gateway_ids=retained_gateway_ids,

            current_materialised_count=len(
                materialised_states
            )
        )


    @staticmethod
    def validate_gateway_states(
        gateway_states
    ):

        try:

            gateway_states = tuple(
                gateway_states
            )

        except TypeError:

            raise ValueError(
                "Gateway states must be iterable."
            ) from None

        gateway_ids = set()

        for state in gateway_states:

            if not isinstance(
                state,
                GatewaySignageState
            ):

                raise ValueError(
                    "Gateway states must contain "
                    "GatewaySignageState instances."
                )

            if state.gateway_id in gateway_ids:

                raise ValueError(
                    f"Duplicate gateway ID: {state.gateway_id}."
                )

            gateway_ids.add(
                state.gateway_id
            )

        return gateway_states


    @staticmethod
    def calculate_distances(
        camera_position,
        gateway_states
    ):

        distances = {}

        for state in gateway_states:

            distance = math.dist(
                camera_position,
                state.position
            )

            distances[state.gateway_id] = distance

        return distances


    def select_desired_states(
        self,
        gateway_states,
        distances
    ):

        eligible_states = []

        for state in gateway_states:

            if not state.has_metadata:

                continue

            distance = distances[
                state.gateway_id
            ]

            if state.is_materialised:

                maximum_distance = (
                    self.policy.release_distance
                )

            else:

                maximum_distance = (
                    self.policy.activation_distance
                )

            if distance <= maximum_distance:

                eligible_states.append(
                    state
                )

        eligible_states.sort(
            key=lambda state: (

                distances[state.gateway_id],

                not state.is_materialised,

                state.gateway_id
            )
        )

        maximum_count = (
            self.policy.maximum_materialised_signage
        )

        return tuple(
            eligible_states[:maximum_count]
        )


    def select_release_states(
        self,
        materialised_states,
        desired_ids,
        distances
    ):

        release_candidates = [

            state

            for state in materialised_states

            if state.gateway_id not in desired_ids
        ]

        # Invalid or distant signage is released first.
        release_candidates.sort(
            key=lambda state: (

                state.has_metadata,

                -distances[state.gateway_id],

                state.gateway_id
            )
        )

        maximum_releases = (
            self.policy.maximum_releases_per_update
        )

        return tuple(
            release_candidates[:maximum_releases]
        )


    def select_creation_states(
        self,
        desired_states,
        current_materialised_count,
        release_count
    ):

        remaining_materialised_count = (
            current_materialised_count
            - release_count
        )

        available_capacity = max(

            0,

            self.policy.maximum_materialised_signage
            - remaining_materialised_count
        )

        maximum_creations = min(

            available_capacity,

            self.policy.maximum_creations_per_update
        )

        creation_candidates = [

            state

            for state in desired_states

            if not state.is_materialised
        ]

        return tuple(
            creation_candidates[:maximum_creations]
        )