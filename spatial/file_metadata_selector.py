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

from spatial.file_metadata_policy import FileMetadataPolicy

from spatial.file_metadata_spatial_index import (
    FileId,
    FileMetadataSpatialIndex
)

from spatial.file_spatial_bounds import FileSpatialBounds


@dataclass(frozen=True)
class FileMetadataSelection:

    desired_file_ids: tuple[FileId, ...]

    creation_file_ids: tuple[FileId, ...]

    release_file_ids: tuple[FileId, ...]

    retained_file_ids: tuple[FileId, ...]

    current_materialised_count: int


    @property
    def desired_count(self):

        return len(
            self.desired_file_ids
        )


    @property
    def creation_count(self):

        return len(
            self.creation_file_ids
        )


    @property
    def release_count(self):

        return len(
            self.release_file_ids
        )


    @property
    def retained_count(self):

        return len(
            self.retained_file_ids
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


class FileMetadataSelector:

    def __init__(
        self,
        spatial_index,
        policy=None
    ):

        if not isinstance(
            spatial_index,
            FileMetadataSpatialIndex
        ):

            raise TypeError(
                "Expected a file metadata spatial index."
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

        self.spatial_index = spatial_index

        self.policy = policy


    def select(
        self,
        camera_position,
        materialised_file_ids=()
    ):

        camera_position = FileSpatialBounds.normalise_position(
            camera_position
        )

        materialised_files = self.validate_materialised_files(
            materialised_file_ids
        )

        distances = self.calculate_candidate_distances(

            camera_position,

            materialised_files
        )

        desired_file_ids = self.select_desired_files(

            materialised_files,

            distances
        )

        desired_ids = set(
            desired_file_ids
        )

        release_file_ids = self.select_release_files(

            materialised_files,

            desired_ids,

            distances
        )

        release_ids = set(
            release_file_ids
        )

        retained_file_ids = tuple(
            sorted(

                file_id

                for file_id in materialised_files

                if file_id not in release_ids
            )
        )

        creation_file_ids = self.select_creation_files(

            desired_file_ids,

            materialised_files,

            len(release_file_ids)
        )

        selection = FileMetadataSelection(

            desired_file_ids=desired_file_ids,

            creation_file_ids=creation_file_ids,

            release_file_ids=release_file_ids,

            retained_file_ids=retained_file_ids,

            current_materialised_count=len(
                materialised_files
            )
        )

        return selection


    def validate_materialised_files(
        self,
        materialised_file_ids
    ):

        try:

            identifiers = iter(
                materialised_file_ids
            )

        except TypeError:

            raise ValueError(
                "Materialised file identifiers must be iterable."
            ) from None

        materialised_files = {}

        for file_id in identifiers:

            self.spatial_index.validate_file_id(
                file_id
            )

            if file_id in materialised_files:

                raise ValueError(
                    f"Duplicate materialised file ID: {file_id}."
                )

            indexed_file = self.spatial_index.get_file(
                file_id
            )

            if indexed_file is None:

                raise ValueError(
                    f"Unknown materialised file ID: {file_id}."
                )

            materialised_files[file_id] = indexed_file

        return materialised_files


    @staticmethod
    def calculate_distance(
        camera_position,
        bounds
    ):

        x, y, z = camera_position

        nearest_x = max(

            bounds.minimum_x,

            min(
                x,
                bounds.maximum_x
            )
        )

        nearest_y = max(

            bounds.minimum_y,

            min(
                y,
                bounds.maximum_y
            )
        )

        nearest_z = max(

            bounds.minimum_z,

            min(
                z,
                bounds.maximum_z
            )
        )

        nearest_point = (

            nearest_x,

            nearest_y,

            nearest_z
        )

        distance = math.dist(

            camera_position,

            nearest_point
        )

        return distance


    def calculate_candidate_distances(
        self,
        camera_position,
        materialised_files
    ):

        distances = {}

        # Discover new candidates using the activation
        # distance rather than the larger release distance.

        candidates = self.spatial_index.get_candidate_files(

            position=camera_position,

            radius=self.policy.activation_distance
        )

        for indexed_file in candidates:

            file_id = indexed_file.file_id

            distance = self.calculate_distance(

                camera_position,

                indexed_file.bounds
            )

            distances[file_id] = distance

        # Resident metadata must be evaluated independently
        # of the activation query, including distant files.

        for file_id, indexed_file in materialised_files.items():

            if file_id in distances:

                continue

            distance = self.calculate_distance(

                camera_position,

                indexed_file.bounds
            )

            distances[file_id] = distance

        return distances


    def select_desired_files(
        self,
        materialised_files,
        distances
    ):

        eligible_file_ids = []

        for file_id, distance in distances.items():

            if file_id in materialised_files:

                maximum_distance = (
                    self.policy.release_distance
                )

            else:

                maximum_distance = (
                    self.policy.activation_distance
                )

            if distance <= maximum_distance:

                eligible_file_ids.append(
                    file_id
                )

        # Prefer existing metadata when distances are equal
        # to avoid unnecessary resource replacement.

        eligible_file_ids.sort(
            key=lambda file_id: (

                distances[file_id],

                file_id not in materialised_files,

                file_id
            )
        )

        maximum_count = (
            self.policy.maximum_materialised_metadata
        )

        return tuple(
            eligible_file_ids[:maximum_count]
        )


    def select_release_files(
        self,
        materialised_files,
        desired_ids,
        distances
    ):

        release_candidates = [

            file_id

            for file_id in materialised_files

            if file_id not in desired_ids
        ]

        # Release the most distant metadata first.

        release_candidates.sort(
            key=lambda file_id: (

                -distances[file_id],

                file_id
            )
        )

        maximum_releases = (
            self.policy.maximum_releases_per_update
        )

        return tuple(
            release_candidates[:maximum_releases]
        )


    def select_creation_files(
        self,
        desired_file_ids,
        materialised_files,
        release_count
    ):

        remaining_materialised_count = (

            len(materialised_files)

            - release_count
        )

        available_capacity = max(

            0,

            self.policy.maximum_materialised_metadata
            - remaining_materialised_count
        )

        maximum_creations = min(

            available_capacity,

            self.policy.maximum_creations_per_update
        )

        creation_candidates = [

            file_id

            for file_id in desired_file_ids

            if file_id not in materialised_files
        ]

        return tuple(
            creation_candidates[:maximum_creations]
        )