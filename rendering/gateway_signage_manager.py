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
import logging

from time import perf_counter

from dataclasses import dataclass
from dataclasses import replace

from rendering.directory_gateway import DirectoryGateway

from spatial.gateway_signage_policy import GatewaySignagePolicy

from spatial.gateway_signage_selector import (
    GatewaySignageState,
    GatewaySignageSelector,
    normalise_position
)


logger = logging.getLogger(__name__)


@dataclass
class GatewaySignageStatistics:

    completed_updates: int = 0

    skipped_updates: int = 0

    successful_creations: int = 0

    successful_releases: int = 0

    creation_failures: int = 0

    release_failures: int = 0

    peak_materialised_count: int = 0

    total_creation_duration: float = 0.0

    total_release_duration: float = 0.0

    total_update_duration: float = 0.0

    last_update_duration: float = 0.0

    maximum_update_duration: float = 0.0


    @property
    def creation_attempt_count(self):

        return (
            self.successful_creations
            + self.creation_failures
        )


    @property
    def release_attempt_count(self):

        return (
            self.successful_releases
            + self.release_failures
        )


    @property
    def average_creation_duration(self):

        if self.creation_attempt_count == 0:

            return 0.0

        return (
            self.total_creation_duration
            / self.creation_attempt_count
        )


    @property
    def average_release_duration(self):

        if self.release_attempt_count == 0:

            return 0.0

        return (
            self.total_release_duration
            / self.release_attempt_count
        )


    @property
    def average_update_duration(self):

        if self.completed_updates == 0:

            return 0.0

        return (
            self.total_update_duration
            / self.completed_updates
        )


class GatewaySignageManager:

    def __init__(
        self,
        gateways,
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

        self.selector = GatewaySignageSelector(
            policy=self.policy
        )

        self._gateways = self.create_gateway_registry(
            gateways
        )

        self._statistics = GatewaySignageStatistics()

        self._is_destroyed = False

        self._last_update_time = None

        self._last_observed_time = None

        self._last_selection = None

        self.update_peak_materialised_count()


    @staticmethod
    def create_gateway_registry(
        gateways
    ):

        try:

            gateways = tuple(
                gateways
            )

        except TypeError:

            raise ValueError(
                "Gateways must be iterable."
            ) from None

        registry = {}

        identities = set()

        for gateway_id, gateway in enumerate(gateways):

            if not isinstance(
                gateway,
                DirectoryGateway
            ):

                raise TypeError(
                    "Expected a directory gateway."
                )

            identity = id(
                gateway
            )

            if identity in identities:

                raise ValueError(
                    "Duplicate gateway registration."
                )

            identities.add(
                identity
            )

            registry[gateway_id] = gateway

        return registry


    @property
    def is_destroyed(self):

        return self._is_destroyed


    @property
    def gateway_count(self):

        return len(
            self._gateways
        )


    @property
    def eligible_gateway_count(self):

        count = sum(

            1

            for gateway in self._gateways.values()

            if (
                gateway.is_materialised
                and gateway.has_signage_metadata
            )
        )

        return count


    @property
    def materialised_signage_count(self):

        count = sum(

            1

            for gateway in self._gateways.values()

            if gateway.is_signage_materialised
        )

        return count


    @property
    def visible_signage_count(self):

        count = sum(

            1

            for gateway in self._gateways.values()

            if gateway.is_signage_visible
        )

        return count


    @property
    def available_capacity(self):

        capacity = (

            self.policy.maximum_materialised_signage

            - self.materialised_signage_count
        )

        return max(
            0,
            capacity
        )


    @property
    def last_update_time(self):

        return self._last_update_time


    @property
    def last_selection(self):

        return self._last_selection


    @property
    def statistics(self):

        # Return a snapshot so callers cannot modify
        # the manager's internal counters.

        return replace(
            self._statistics
        )


    def get_gateway_ids(self):

        return tuple(
            self._gateways.keys()
        )


    def get_gateways(self):

        return tuple(
            self._gateways.values()
        )


    def get_gateway(
        self,
        gateway_id
    ):

        return self._gateways.get(
            gateway_id
        )


    def get_materialised_gateway_ids(self):

        gateway_ids = tuple(

            gateway_id

            for gateway_id, gateway in self._gateways.items()

            if gateway.is_signage_materialised
        )

        return gateway_ids


    def collect_gateway_states(self):

        states = []

        for gateway_id, gateway in self._gateways.items():

            has_metadata = (

                gateway.is_materialised

                and gateway.has_signage_metadata
            )

            state = GatewaySignageState(

                gateway_id=gateway_id,

                position=gateway.position,

                is_materialised=(
                    gateway.is_signage_materialised
                ),

                has_metadata=has_metadata
            )

            states.append(
                state
            )

        return tuple(
            states
        )


    @staticmethod
    def validate_current_time(
        current_time
    ):

        if (
            isinstance(current_time, bool)
            or not isinstance(current_time, (int, float))
        ):

            raise ValueError(
                "Current time must be a finite "
                "non-negative number."
            )

        try:

            current_time = float(
                current_time
            )

        except OverflowError:

            raise ValueError(
                "Current time must be a finite "
                "non-negative number."
            ) from None

        if (
            not math.isfinite(current_time)
            or current_time < 0
        ):

            raise ValueError(
                "Current time must be a finite "
                "non-negative number."
            )

        return current_time


    def is_update_due(
        self,
        current_time
    ):

        if self._last_update_time is None:

            return True

        elapsed = (
            current_time
            - self._last_update_time
        )

        interval = (
            self.policy.update_interval_seconds
        )

        # Allow for ordinary floating-point rounding
        # at the update interval boundary.

        return (

            elapsed >= interval

            or math.isclose(

                elapsed,

                interval,

                rel_tol=1e-9,

                abs_tol=0.0
            )
        )


    def update(
        self,
        camera_position,
        current_time
    ):

        if self.is_destroyed:

            raise RuntimeError(
                "Cannot update a destroyed signage manager."
            )

        camera_position = normalise_position(
            camera_position,
            "Camera position"
        )

        current_time = self.validate_current_time(
            current_time
        )

        if self._last_observed_time is not None:

            if current_time < self._last_observed_time:

                raise ValueError(
                    "Current time must not move backwards."
                )

        self._last_observed_time = current_time

        if not self.is_update_due(current_time):

            self._statistics.skipped_updates += 1

            return None

        started = perf_counter()

        states = self.collect_gateway_states()

        selection = self.selector.select(

            camera_position=camera_position,

            gateway_states=states
        )

        self._last_update_time = current_time

        self._last_selection = selection

        self.update_peak_materialised_count()

        self.execute_releases(
            selection.release_gateway_ids
        )

        self.execute_creations(
            selection.creation_gateway_ids
        )

        self.update_peak_materialised_count()

        duration = (
            perf_counter()
            - started
        )

        self.record_completed_update(
            duration
        )

        return selection


    def execute_releases(
        self,
        gateway_ids
    ):

        for gateway_id in gateway_ids:

            gateway = self._gateways[gateway_id]

            self.release_signage(
                gateway_id,
                gateway
            )


    def execute_creations(
        self,
        gateway_ids
    ):

        for gateway_id in gateway_ids:

            # Scheduled releases may have failed.
            # Always use actual residency before creating.

            if self.available_capacity == 0:

                break

            gateway = self._gateways[gateway_id]

            if gateway.is_signage_materialised:

                continue

            if not gateway.is_materialised:

                continue

            if not gateway.has_signage_metadata:

                continue

            self.create_signage(
                gateway_id,
                gateway
            )

            self.update_peak_materialised_count()


    def create_signage(
        self,
        gateway_id,
        gateway
    ):

        started = perf_counter()

        try:

            gateway.create_signage()

            if not gateway.is_signage_materialised:

                raise RuntimeError(
                    "Signage creation did not "
                    "materialise resources."
                )

        except Exception:

            self._statistics.creation_failures += 1

            logger.exception(

                "Failed to create signage for gateway %s.",

                gateway_id
            )

            return False

        else:

            self._statistics.successful_creations += 1

            return True

        finally:

            duration = (
                perf_counter()
                - started
            )

            self._statistics.total_creation_duration += (
                duration
            )


    def release_signage(
        self,
        gateway_id,
        gateway
    ):

        started = perf_counter()

        try:

            gateway.destroy_signage()

            if gateway.is_signage_materialised:

                raise RuntimeError(
                    "Signage release did not "
                    "release resources."
                )

        except Exception:

            self._statistics.release_failures += 1

            logger.exception(

                "Failed to release signage for gateway %s.",

                gateway_id
            )

            return False

        else:

            self._statistics.successful_releases += 1

            return True

        finally:

            duration = (
                perf_counter()
                - started
            )

            self._statistics.total_release_duration += (
                duration
            )


    def update_peak_materialised_count(self):

        count = self.materialised_signage_count

        self._statistics.peak_materialised_count = max(

            self._statistics.peak_materialised_count,

            count
        )


    def record_completed_update(
        self,
        duration
    ):

        self._statistics.completed_updates += 1

        self._statistics.last_update_duration = duration

        self._statistics.total_update_duration += duration

        self._statistics.maximum_update_duration = max(

            self._statistics.maximum_update_duration,

            duration
        )


    def destroy(self):

        if self.is_destroyed:

            return

        failed_gateway_ids = []

        for gateway_id, gateway in self._gateways.items():

            if gateway.signage is None:

                continue

            released = self.release_signage(
                gateway_id,
                gateway
            )

            if not released:

                failed_gateway_ids.append(
                    gateway_id
                )

        if failed_gateway_ids:

            # Preserve registrations so destruction
            # can be retried after a release failure.

            raise RuntimeError(
                "Failed to release signage for gateways: "
                f"{failed_gateway_ids}."
            )

        self._gateways.clear()

        self._last_selection = None

        self._last_update_time = None

        self._last_observed_time = None

        self._is_destroyed = True