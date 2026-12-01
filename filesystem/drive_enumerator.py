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

from datetime import datetime

from models.drive_type import DriveType

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.filesystem_warning import FilesystemWarning

from filesystem.windows_drive_api import WindowsDriveApi

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)


class DriveEnumerator:

    def __init__(
        self,
        drive_api=None
    ):

        if drive_api is None:

            drive_api = WindowsDriveApi()

        self.drive_api = drive_api


    def enumerate(self):

        drives = []

        warnings = []

        try:

            letters = self.drive_api.get_logical_drives()

        except OSError as exception:

            raise DriveEnumerationError(
                original_exception=exception
            ) from exception

        for letter in letters:

            self.process_drive(
                letter=letter,
                drives=drives,
                warnings=warnings
            )

        drives.sort(
            key=self.metadata_sort_key
        )

        warnings.sort(
            key=self.warning_sort_key
        )

        snapshot = DriveSnapshot(
            enumerated_at=datetime.now(),
            drives=tuple(drives),
            warnings=tuple(warnings)
        )

        return snapshot


    def process_drive(
        self,
        letter,
        drives,
        warnings
    ):

        metadata = DriveMetadata(
            letter=letter,
            drive_type=DriveType.UNKNOWN
        )

        try:

            drive_type = self.drive_api.get_drive_type(
                metadata.absolute_path
            )

        except OSError as exception:

            warning = FilesystemWarning.from_exception(
                path=metadata.absolute_path,
                operation="drive_type",
                exception=exception
            )

            warnings.append(
                warning
            )

            drives.append(
                metadata
            )

            return

        metadata = DriveMetadata(
            letter=letter,
            drive_type=drive_type
        )

        drives.append(
            metadata
        )


    @staticmethod
    def metadata_sort_key(
        metadata
    ):

        return metadata.letter


    @staticmethod
    def warning_sort_key(
        warning
    ):

        return (

            warning.path.casefold(),

            warning.path,

            warning.operation
        )