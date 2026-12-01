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


@dataclass(frozen=True)
class DriveVolumeInformation:

    volume_label: str

    filesystem_name: str

    serial_number: int

    maximum_component_length: int

    filesystem_flags: int


    def __post_init__(self):

        if not isinstance(
            self.volume_label,
            str
        ):

            raise ValueError(
                "Invalid volume label."
            )

        if not isinstance(
            self.filesystem_name,
            str
        ) or not self.filesystem_name.strip():

            raise ValueError(
                "Invalid filesystem name."
            )

        properties = {

            "serial_number": self.serial_number,

            "maximum_component_length": (
                self.maximum_component_length
            ),

            "filesystem_flags": self.filesystem_flags
        }

        for name, value in properties.items():

            if type(value) is not int:

                raise ValueError(
                    f"Invalid {name}."
                )

            if not 0 <= value <= 0xFFFFFFFF:

                raise ValueError(
                    f"{name} is outside the DWORD range."
                )


    @property
    def has_volume_label(self):

        return bool(
            self.volume_label.strip()
        )


    @property
    def formatted_serial_number(self):

        serial_number = (
            f"{self.serial_number:08X}"
        )

        return (
            f"{serial_number[:4]}-"
            f"{serial_number[4:]}"
        )