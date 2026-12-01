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

import ntpath

from dataclasses import dataclass

from dataclasses import field

from models.environment_type import EnvironmentType


@dataclass(frozen=True)
class EnvironmentLocation:

    environment_type: EnvironmentType

    directory_path: str | None = field(
        default=None,
        compare=False
    )

    identity_path: str | None = field(
        init=False,
        repr=False
    )


    def __post_init__(self):

        if not isinstance(
            self.environment_type,
            EnvironmentType
        ):

            raise ValueError(
                "Invalid environment type."
            )

        identity_path = None

        if self.environment_type == EnvironmentType.DIRECTORY:

            self.validate_directory_path(
                self.directory_path
            )

            identity_path = self.normalise_path(
                self.directory_path
            )

        elif self.environment_type == EnvironmentType.DRIVE_HUB:

            if self.directory_path is not None:

                raise ValueError(
                    "A drive hub cannot have "
                    "a directory path."
                )

        object.__setattr__(

            self,

            "identity_path",

            identity_path
        )


    @staticmethod
    def validate_directory_path(
        directory_path
    ):

        if not isinstance(
            directory_path,
            str
        ) or not directory_path.strip():

            raise ValueError(
                "Directory path cannot be empty."
            )

        if "\x00" in directory_path:

            raise ValueError(
                "Directory path cannot contain "
                "null characters."
            )

        drive, remainder = ntpath.splitdrive(
            directory_path
        )

        if not drive or not ntpath.isabs(
            directory_path
        ):

            raise ValueError(
                "Directory path must be absolute."
            )

        # Drive-relative paths must not depend on
        # the process's current working directory.

        if not remainder.startswith(
            ("\\", "/")
        ):

            if not (
                drive.startswith(("\\\\", "//"))
                and not remainder
            ):

                raise ValueError(
                    "Directory path must be absolute."
                )


    @staticmethod
    def normalise_path(
        directory_path
    ):

        path = ntpath.normpath(
            directory_path
        )

        path = ntpath.normcase(
            path
        )

        # UNC share roots may be represented with
        # or without a trailing directory separator.

        drive, remainder = ntpath.splitdrive(
            path
        )

        if drive.startswith("\\\\"):

            if remainder in ("", "\\"):

                path = drive + "\\"

        return path


    @classmethod
    def directory(
        cls,
        directory_path
    ):

        location = cls(

            environment_type=EnvironmentType.DIRECTORY,

            directory_path=directory_path
        )

        return location


    @classmethod
    def drive_hub(cls):

        location = cls(

            environment_type=EnvironmentType.DRIVE_HUB
        )

        return location


    @property
    def is_directory(self):

        return (

            self.environment_type

            == EnvironmentType.DIRECTORY
        )


    @property
    def is_drive_hub(self):

        return (

            self.environment_type

            == EnvironmentType.DRIVE_HUB
        )


    @property
    def display_name(self):

        if self.is_drive_hub:

            return "Drive Hub"

        return self.directory_path