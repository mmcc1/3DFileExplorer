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

from dataclasses import dataclass

from models.drive_type import DriveType

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)


@dataclass(frozen=True)
class DriveMetadata:

    letter: str

    drive_type: DriveType

    volume_information: DriveVolumeInformation | None = None

    storage_information: DriveStorageInformation | None = None


    def __post_init__(self):

        if not isinstance(
            self.letter,
            str
        ):

            raise ValueError(
                "Invalid drive letter."
            )

        letter = self.letter.upper()

        if len(self.letter) != 1 or letter not in (
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        ) or len(letter) != 1:

            raise ValueError(
                "Invalid drive letter."
            )

        if not isinstance(
            self.drive_type,
            DriveType
        ):

            raise ValueError(
                "Invalid drive type."
            )

        if self.volume_information is not None:

            if not isinstance(
                self.volume_information,
                DriveVolumeInformation
            ):

                raise TypeError(
                    "Invalid drive volume information."
                )

        if self.storage_information is not None:

            if not isinstance(
                self.storage_information,
                DriveStorageInformation
            ):

                raise TypeError(
                    "Invalid drive storage information."
                )

        object.__setattr__(
            self,
            "letter",
            letter
        )


    @property
    def name(self):

        return f"{self.letter}:"


    @property
    def absolute_path(self):

        return f"{self.letter}:\\"


    @property
    def type_label(self):

        return self.drive_type.type_label


    @property
    def has_volume_information(self):

        return self.volume_information is not None


    @property
    def has_storage_information(self):

        return self.storage_information is not None


    @property
    def has_complete_information(self):

        return (

            self.has_volume_information

            and self.has_storage_information
        )


    @property
    def display_name(self):

        information = self.volume_information

        if information is None:

            return self.name

        if not information.has_volume_label:

            return self.name

        return (
            f"{information.volume_label} "
            f"({self.name})"
        )