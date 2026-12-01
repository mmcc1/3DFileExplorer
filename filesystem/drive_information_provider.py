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

from dataclasses import replace

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.filesystem_warning import FilesystemWarning

from filesystem.windows_drive_api import WindowsDriveApi


class DriveInformationProvider:

    def __init__(
        self,
        drive_api=None
    ):

        if drive_api is None:

            drive_api = WindowsDriveApi()

        self.drive_api = drive_api


    def enrich_snapshot(
        self,
        snapshot
    ):

        if not isinstance(
            snapshot,
            DriveSnapshot
        ):

            raise TypeError(
                "Expected a drive snapshot."
            )

        drives = []

        warnings = list(
            snapshot.warnings
        )

        for metadata in snapshot.drives:

            enriched_metadata, drive_warnings = (
                self.enrich_drive(metadata)
            )

            drives.append(
                enriched_metadata
            )

            warnings.extend(
                drive_warnings
            )

        warnings.sort(
            key=self.warning_sort_key
        )

        enriched_snapshot = replace(

            snapshot,

            drives=tuple(drives),

            warnings=tuple(warnings)
        )

        return enriched_snapshot


    def enrich_drive(
        self,
        metadata
    ):

        if not isinstance(
            metadata,
            DriveMetadata
        ):

            raise TypeError(
                "Expected drive metadata."
            )

        warnings = []

        volume_information = (
            self.retrieve_volume_information(
                metadata=metadata,
                warnings=warnings
            )
        )

        storage_information = (
            self.retrieve_storage_information(
                metadata=metadata,
                warnings=warnings
            )
        )

        enriched_metadata = replace(

            metadata,

            volume_information=volume_information,

            storage_information=storage_information
        )

        return (

            enriched_metadata,

            tuple(warnings)
        )


    def retrieve_volume_information(
        self,
        metadata,
        warnings
    ):

        try:

            information = (
                self.drive_api.get_volume_information(
                    metadata.absolute_path
                )
            )

        except OSError as exception:

            warning = FilesystemWarning.from_exception(

                path=metadata.absolute_path,

                operation="volume_information",

                exception=exception
            )

            warnings.append(
                warning
            )

            return None

        return information


    def retrieve_storage_information(
        self,
        metadata,
        warnings
    ):

        try:

            information = (
                self.drive_api.get_storage_information(
                    metadata.absolute_path
                )
            )

        except OSError as exception:

            warning = FilesystemWarning.from_exception(

                path=metadata.absolute_path,

                operation="storage_information",

                exception=exception
            )

            warnings.append(
                warning
            )

            return None

        return information


    @staticmethod
    def warning_sort_key(
        warning
    ):

        return (

            warning.path.casefold(),

            warning.path,

            warning.operation
        )