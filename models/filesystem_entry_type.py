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

from enum import Enum


class FilesystemEntryType(Enum):

    FILE = "file"

    DIRECTORY = "directory"

    FILE_SYMBOLIC_LINK = "file_symbolic_link"

    DIRECTORY_SYMBOLIC_LINK = "directory_symbolic_link"

    JUNCTION = "junction"

    OTHER_REPARSE_POINT = "other_reparse_point"

    UNKNOWN = "unknown"


    @property
    def is_symbolic_link(self):

        return self in (

            FilesystemEntryType.FILE_SYMBOLIC_LINK,

            FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK
        )


    @property
    def is_directory(self):

        return self in (

            FilesystemEntryType.DIRECTORY,

            FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK,

            FilesystemEntryType.JUNCTION
        )


    @property
    def is_file(self):

        return self in (

            FilesystemEntryType.FILE,

            FilesystemEntryType.FILE_SYMBOLIC_LINK
        )