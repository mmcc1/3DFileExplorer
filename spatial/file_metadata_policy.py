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


@dataclass(frozen=True)
class FileMetadataPolicy:

    activation_distance: float = 100.0

    release_distance: float = 140.0

    maximum_materialised_metadata: int = 64

    maximum_creations_per_update: int = 1

    maximum_releases_per_update: int = 8

    update_interval_seconds: float = 0.1


    def __post_init__(self):

        self.validate_positive_number(
            self.activation_distance,
            "Activation distance"
        )

        self.validate_positive_number(
            self.release_distance,
            "Release distance"
        )

        if self.release_distance <= self.activation_distance:

            raise ValueError(
                "Release distance must be greater than "
                "activation distance."
            )

        self.validate_positive_integer(
            self.maximum_materialised_metadata,
            "Maximum materialised metadata"
        )

        self.validate_positive_integer(
            self.maximum_creations_per_update,
            "Maximum creations per update"
        )

        self.validate_positive_integer(
            self.maximum_releases_per_update,
            "Maximum releases per update"
        )

        if (
            self.maximum_creations_per_update
            > self.maximum_materialised_metadata
        ):

            raise ValueError(
                "Maximum creations per update must not "
                "exceed maximum materialised metadata."
            )

        if (
            self.maximum_releases_per_update
            > self.maximum_materialised_metadata
        ):

            raise ValueError(
                "Maximum releases per update must not "
                "exceed maximum materialised metadata."
            )

        self.validate_positive_number(
            self.update_interval_seconds,
            "Update interval"
        )


    @staticmethod
    def validate_positive_number(
        value,
        name
    ):

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):

            raise ValueError(
                f"{name} must be a finite positive number."
            )

        try:

            is_finite = math.isfinite(
                value
            )

        except OverflowError:

            is_finite = False

        if not is_finite or value <= 0:

            raise ValueError(
                f"{name} must be a finite positive number."
            )


    @staticmethod
    def validate_positive_integer(
        value,
        name
    ):

        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value <= 0
        ):

            raise ValueError(
                f"{name} must be a positive integer."
            )


    @property
    def activation_distance_squared(self):

        return (
            self.activation_distance
            * self.activation_distance
        )


    @property
    def release_distance_squared(self):

        return (
            self.release_distance
            * self.release_distance
        )


    @property
    def hysteresis_distance(self):

        return (
            self.release_distance
            - self.activation_distance
        )