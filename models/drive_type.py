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


class DriveType(Enum):

    UNKNOWN = "unknown"

    NO_ROOT_DIRECTORY = "no_root_directory"

    REMOVABLE = "removable"

    FIXED = "fixed"

    NETWORK = "network"

    OPTICAL = "optical"

    RAM_DISK = "ram_disk"


    @property
    def type_label(self):

        labels = {
            DriveType.UNKNOWN: "UNKNOWN",
            DriveType.NO_ROOT_DIRECTORY: "NO ROOT DIRECTORY",
            DriveType.REMOVABLE: "REMOVABLE",
            DriveType.FIXED: "FIXED",
            DriveType.NETWORK: "NETWORK",
            DriveType.OPTICAL: "OPTICAL",
            DriveType.RAM_DISK: "RAM DISK"
        }

        return labels[self]