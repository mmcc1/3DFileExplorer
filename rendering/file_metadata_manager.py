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

from rendering.batched_file_renderer import BatchedFileRenderer
from rendering.file_metadata_surface import FileMetadataSurface

from spatial.file_metadata_policy import FileMetadataPolicy
from spatial.file_metadata_selector import FileMetadataSelector
from spatial.file_metadata_spatial_index import FileMetadataSpatialIndex
from spatial.file_spatial_bounds import FileSpatialBounds


logger = logging.getLogger(__name__)


@dataclass
class FileMetadataStatistics:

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


class FileMetadataManager:

    def __init__(
        self,
        file_renderer,
        policy=None
    ):

        if not isinstance(
            file_renderer,
            BatchedFileRenderer
        ):

            raise TypeError(
                "Expected a batched file renderer."
            )

        if not file_renderer.is_materialised:

            raise ValueError(
                "File renderer must be materialised."
            )

        if policy is None:

            policy = FileMetadataPolicy()

        if not isinstance(
            policy,
            FileMetadataPolicy
        ):

            raise ValueError(
                "Policy must be a FileMetadataPolicy."
            )

        self.file_renderer = file_renderer

        self.policy = policy

        self.spatial_index = FileMetadataSpatialIndex(
            city_layout=file_renderer.city_layout
        )

        self.selector = FileMetadataSelector(

            spatial_index=self.spatial_index,

            policy=self.policy
        )

        self._surfaces = {}

        self._statistics = FileMetadataStatistics()

        self._is_destroyed = False

        self._destruction_started = False

        self._last_update_time = None

        self._last_observed_time = None

        self._last_selection = None


    @property
    def is_destroyed(self):

        return self._is_destroyed


    @property
    def file_count(self):

        if self.spatial_index is None:

            return 0

        return self.spatial_index.file_count


    @property
    def resident_metadata_count(self):

        return len(
            self._surfaces
        )


    @property
    def materialised_metadata_count(self):

        count = sum(

            1

            for surface in self._surfaces.values()

            if surface.is_materialised
        )

        return count


    @property
    def visible_metadata_count(self):

        count = sum(

            1

            for surface in self._surfaces.values()

            if surface.is_visible
        )

        return count


    @property
    def available_capacity(self):

        capacity = (

            self.policy.maximum_materialised_metadata

            - self.resident_metadata_count
        )

        return max(
            0,
            capacity
        )


    @property
    def geometry_node_count(self):

        count = sum(

            surface.geometry_node_count

            for surface in self._surfaces.values()
        )

        return count


    @property
    def vertex_count(self):

        count = sum(

            surface.vertex_count

            for surface in self._surfaces.values()
        )

        return count


    @property
    def triangle_count(self):

        count = sum(

            surface.triangle_count

            for surface in self._surfaces.values()
        )

        return count


    @property
    def texture_count(self):

        count = sum(

            surface.texture_count

            for surface in self._surfaces.values()
        )

        return count


    @property
    def last_update_time(self):

        return self._last_update_time


    @property
    def last_selection(self):

        return self._last_selection


    @property
    def statistics(self):

        return replace(
            self._statistics
        )


    def get_resident_file_ids(self):

        return tuple(
            sorted(
                self._surfaces.keys()
            )
        )


    def get_materialised_file_ids(self):

        identifiers = tuple(
            sorted(

                file_id

                for file_id, surface in self._surfaces.items()

                if surface.is_materialised
            )
        )

        return identifiers


    def get_metadata_surface(
        self,
        file_id
    ):

        FileMetadataSpatialIndex.validate_file_id(
            file_id
        )

        return self._surfaces.get(
            file_id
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
                "Cannot update a destroyed metadata manager."
            )

        if self._destruction_started:

            raise RuntimeError(
                "Cannot update a metadata manager "
                "during destruction."
            )

        if not self.file_renderer.is_materialised:

            raise RuntimeError(
                "File renderer is no longer materialised."
            )

        camera_position = FileSpatialBounds.normalise_position(
            camera_position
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

        # Incomplete resources must be released before
        # their identifiers become eligible for recreation.

        recovery_attempts = self.release_incomplete_surfaces()

        selection = self.selector.select(

            camera_position=camera_position,

            materialised_file_ids=(
                self.get_resident_file_ids()
            )
        )

        self._last_update_time = current_time

        self._last_selection = selection

        remaining_release_budget = (

            self.policy.maximum_releases_per_update

            - len(recovery_attempts)
        )

        self.execute_releases(

            file_ids=selection.release_file_ids,

            maximum_releases=remaining_release_budget,

            excluded_file_ids=recovery_attempts
        )

        self.execute_creations(
            selection.creation_file_ids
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


    def release_incomplete_surfaces(self):

        attempted_file_ids = set()

        maximum_releases = (
            self.policy.maximum_releases_per_update
        )

        for file_id in self.get_resident_file_ids():

            if len(attempted_file_ids) >= maximum_releases:

                break

            surface = self._surfaces[file_id]

            if surface.is_materialised:

                continue

            attempted_file_ids.add(
                file_id
            )

            self.release_metadata(
                file_id
            )

        return attempted_file_ids


    def execute_releases(
        self,
        file_ids,
        maximum_releases,
        excluded_file_ids
    ):

        release_count = 0

        for file_id in file_ids:

            if release_count >= maximum_releases:

                break

            if file_id in excluded_file_ids:

                continue

            if file_id not in self._surfaces:

                continue

            self.release_metadata(
                file_id
            )

            release_count += 1


    def execute_creations(
        self,
        file_ids
    ):

        for file_id in file_ids:

            # The selector assumes successful releases.
            # Actual resource ownership determines capacity.

            if self.available_capacity == 0:

                break

            if file_id in self._surfaces:

                continue

            self.create_metadata(
                file_id
            )

            self.update_peak_materialised_count()


    def create_metadata(
        self,
        file_id
    ):

        started = perf_counter()

        try:

            indexed_file = self.spatial_index.get_file(
                file_id
            )

            if indexed_file is None:

                raise ValueError(
                    f"Unknown file ID: {file_id}."
                )

            block_renderer = self.file_renderer.get_block_renderer(
                indexed_file.block_index
            )

            if block_renderer is None:

                raise RuntimeError(
                    "Owning city block renderer was not found."
                )

            if not block_renderer.is_materialised:

                raise RuntimeError(
                    "Owning city block is not materialised."
                )

            surface = FileMetadataSurface(

                parent=block_renderer.node,

                placement=indexed_file.local_placement,

                surface_brightness=(
                    block_renderer.surface_brightness
                )
            )

            # Register the resource before checking its
            # postcondition so failed cleanup remains retryable.

            self._surfaces[file_id] = surface

            if not surface.is_materialised:

                raise RuntimeError(
                    "Metadata creation did not "
                    "materialise resources."
                )

        except Exception:

            self._statistics.creation_failures += 1

            logger.exception(

                "Failed to create metadata for file %s.",

                file_id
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


    @staticmethod
    def surface_resources_released(
        surface
    ):

        return (

            surface.node is None

            and surface.vertical_node is None

            and surface.top_node is None

            and surface.vertical_texture is None

            and surface.top_texture is None
        )


    def release_metadata(
        self,
        file_id
    ):

        surface = self._surfaces.get(
            file_id
        )

        if surface is None:

            return True

        started = perf_counter()

        try:

            surface.destroy()

            if not self.surface_resources_released(surface):

                raise RuntimeError(
                    "Metadata release did not "
                    "release all resources."
                )

        except Exception:

            self._statistics.release_failures += 1

            logger.exception(

                "Failed to release metadata for file %s.",

                file_id
            )

            return False

        else:

            del self._surfaces[file_id]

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

        count = self.materialised_metadata_count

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

        self._destruction_started = True

        failed_file_ids = []

        # Destruction is not constrained by the normal
        # per-update release budget.

        for file_id in self.get_resident_file_ids():

            released = self.release_metadata(
                file_id
            )

            if not released:

                failed_file_ids.append(
                    file_id
                )

        if failed_file_ids:

            raise RuntimeError(
                "Failed to release metadata for files: "
                f"{failed_file_ids}."
            )

        self._surfaces.clear()

        self._last_selection = None

        self._last_update_time = None

        self._last_observed_time = None

        self.selector = None

        self.spatial_index = None

        self.file_renderer = None

        self._is_destroyed = True