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

from datetime import datetime

from models.drive_metadata import DriveMetadata

from models.filesystem_warning import FilesystemWarning


@dataclass(frozen=True)
class DriveSnapshot:

    enumerated_at: datetime

    drives: tuple[DriveMetadata, ...] = ()

    warnings: tuple[FilesystemWarning, ...] = ()


    def __post_init__(self):

        if not isinstance(
            self.enumerated_at,
            datetime
        ):

            raise ValueError(
                "Invalid enumeration timestamp."
            )

        drives = tuple(
            self.drives
        )

        warnings = tuple(
            self.warnings
        )

        letters = set()

        for metadata in drives:

            if not isinstance(
                metadata,
                DriveMetadata
            ):

                raise TypeError(
                    "Invalid drive metadata."
                )

            if metadata.letter in letters:

                raise ValueError(
                    f"Duplicate drive letter: "
                    f"{metadata.letter}"
                )

            letters.add(
                metadata.letter
            )

        for warning in warnings:

            if not isinstance(
                warning,
                FilesystemWarning
            ):

                raise TypeError(
                    "Invalid filesystem warning."
                )

        object.__setattr__(
            self,
            "drives",
            drives
        )

        object.__setattr__(
            self,
            "warnings",
            warnings
        )


    @property
    def drive_count(self):

        return len(
            self.drives
        )


    @property
    def warning_count(self):

        return len(
            self.warnings
        )


    @property
    def has_warnings(self):

        return self.warning_count > 0


    @property
    def is_empty(self):

        return self.drive_count == 0