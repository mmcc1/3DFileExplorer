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

from models.filesystem_entry_type import FilesystemEntryType


@dataclass(frozen=True)
class DirectoryMetadata:

    name: str

    absolute_path: str

    created_at: datetime

    modified_at: datetime

    entry_type: FilesystemEntryType = (
        FilesystemEntryType.DIRECTORY
    )

    file_attributes: int | None = None

    reparse_tag: int | None = None


    def __post_init__(self):

        if not isinstance(
            self.name,
            str
        ) or not self.name.strip():

            raise ValueError(
                "Directory name cannot be empty."
            )

        if not isinstance(
            self.absolute_path,
            str
        ) or not self.absolute_path.strip():

            raise ValueError(
                "Directory path cannot be empty."
            )

        if not isinstance(
            self.entry_type,
            FilesystemEntryType
        ):

            raise ValueError(
                "Invalid filesystem entry type."
            )

        if self.entry_type.is_file:

            raise ValueError(
                "Directory metadata cannot represent a file."
            )