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
from pathlib import Path
from models.filesystem_entry_type import FilesystemEntryType

@dataclass(frozen=True)
class FileMetadata:

    name: str

    size_bytes: int

    created_at: datetime

    modified_at: datetime

    absolute_path: str | None = None

    entry_type: FilesystemEntryType = (
        FilesystemEntryType.FILE
    )

    file_attributes: int | None = None

    reparse_tag: int | None = None


    @property
    def extension(self):

        extension = Path(
            self.name
        ).suffix

        if not extension:

            return "FILE"

        return extension.lstrip(".").upper()


    @property
    def formatted_size(self):

        size = float(
            self.size_bytes
        )

        units = [
            "B",
            "KiB",
            "MiB",
            "GiB",
            "TiB",
            "PiB"
        ]

        for unit in units:

            if size < 1024 or unit == units[-1]:

                if unit == "B":

                    return f"{int(size)} {unit}"

                return f"{size:.1f} {unit}"

            size /= 1024