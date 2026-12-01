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
class DriveStorageInformation:

    total_bytes: int

    total_free_bytes: int

    available_free_bytes: int


    def __post_init__(self):

        properties = {

            "total_bytes": self.total_bytes,

            "total_free_bytes": self.total_free_bytes,

            "available_free_bytes": (
                self.available_free_bytes
            )
        }

        for name, value in properties.items():

            if type(value) is not int:

                raise ValueError(
                    f"Invalid {name}."
                )

            if not 0 <= value <= 0xFFFFFFFFFFFFFFFF:

                raise ValueError(
                    f"{name} is outside the "
                    f"unsigned 64-bit range."
                )


    @property
    def caller_capacity_bytes(self):

        return self.total_bytes


    @property
    def caller_free_bytes(self):

        return self.available_free_bytes


    @property
    def volume_free_bytes(self):

        return self.total_free_bytes


    @property
    def caller_used_bytes(self):

        # Capacity and available free space both describe
        # the storage allocation of the calling user.

        if self.caller_free_bytes > self.caller_capacity_bytes:

            return None

        used_bytes = (

            self.caller_capacity_bytes

            - self.caller_free_bytes
        )

        return used_bytes


    @property
    def caller_utilisation_percentage(self):

        used_bytes = self.caller_used_bytes

        if used_bytes is None:

            return None

        if self.caller_capacity_bytes == 0:

            return None

        percentage = (

            used_bytes

            / self.caller_capacity_bytes

            * 100.0
        )

        return percentage


    @property
    def used_bytes(self):

        return self.caller_used_bytes


    @property
    def utilisation_percentage(self):

        return self.caller_utilisation_percentage


    @property
    def formatted_total_size(self):

        return self.format_size(
            self.total_bytes
        )


    @property
    def formatted_free_size(self):

        return self.format_size(
            self.total_free_bytes
        )


    @property
    def formatted_available_size(self):

        return self.format_size(
            self.available_free_bytes
        )


    @property
    def formatted_used_size(self):

        used_bytes = self.used_bytes

        if used_bytes is None:

            return None

        return self.format_size(
            used_bytes
        )


    @property
    def formatted_caller_capacity(self):

        return self.format_size(
            self.caller_capacity_bytes
        )


    @property
    def formatted_caller_free_size(self):

        return self.format_size(
            self.caller_free_bytes
        )


    @property
    def formatted_volume_free_size(self):

        return self.format_size(
            self.volume_free_bytes
        )


    @property
    def formatted_caller_used_size(self):

        used_bytes = self.caller_used_bytes

        if used_bytes is None:

            return None

        return self.format_size(
            used_bytes
        )


    @staticmethod
    def format_size(
        size_bytes
    ):

        size = float(
            size_bytes
        )

        units = [

            "B",

            "KiB",

            "MiB",

            "GiB",

            "TiB",

            "PiB",

            "EiB"
        ]

        for unit in units:

            if size < 1024 or unit == units[-1]:

                if unit == "B":

                    return f"{int(size)} {unit}"

                return f"{size:.1f} {unit}"

            size /= 1024