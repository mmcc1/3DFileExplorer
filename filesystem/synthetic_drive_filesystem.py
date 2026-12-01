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

from models.drive_metadata import DriveMetadata

from models.drive_snapshot import DriveSnapshot

from models.drive_type import DriveType

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)


class SyntheticDriveFilesystem:

    DRIVE_LETTERS = "CDEFGHIJKLMNOPQRSTUVWXYZAB"

    GIB = 1024 ** 3


    def create_snapshot(
        self,
        count
    ):

        if type(count) is not int:

            raise ValueError(
                "Drive count must be an integer."
            )

        if not 0 <= count <= 26:

            raise ValueError(
                "Drive count must be between zero and 26."
            )

        drives = []

        for index in range(count):

            drive = self.create_drive(
                index
            )

            drives.append(
                drive
            )

        # Match the ordering used by native drive discovery.

        drives.sort(
            key=lambda drive: drive.letter
        )

        snapshot = DriveSnapshot(

            enumerated_at=datetime.now(),

            drives=tuple(drives)
        )

        return snapshot


    def create_drive(
        self,
        index
    ):

        if type(index) is not int:

            raise ValueError(
                "Drive index must be an integer."
            )

        if not 0 <= index < 26:

            raise ValueError(
                "Drive index must be between zero and 25."
            )

        letter = self.DRIVE_LETTERS[index]

        scenario = index % 6

        if scenario == 0:

            return self.create_windows_drive(
                letter
            )

        if scenario == 1:

            return self.create_projects_drive(
                letter
            )

        if scenario == 2:

            return self.create_archive_drive(
                letter
            )

        if scenario == 3:

            return self.create_removable_drive(
                letter
            )

        if scenario == 4:

            return self.create_optical_drive(
                letter
            )

        return self.create_network_drive(
            letter
        )


    def create_windows_drive(
        self,
        letter
    ):

        return self.create_populated_drive(

            letter=letter,

            drive_type=DriveType.FIXED,

            volume_label="Windows",

            filesystem_name="NTFS",

            capacity_gib=1000,

            utilisation_percentage=52
        )


    def create_projects_drive(
        self,
        letter
    ):

        return self.create_populated_drive(

            letter=letter,

            drive_type=DriveType.FIXED,

            volume_label="Projects",

            filesystem_name="NTFS",

            capacity_gib=2000,

            utilisation_percentage=85
        )


    def create_archive_drive(
        self,
        letter
    ):

        return self.create_populated_drive(

            letter=letter,

            drive_type=DriveType.FIXED,

            volume_label="Archive",

            filesystem_name="NTFS",

            capacity_gib=4000,

            utilisation_percentage=97
        )


    def create_removable_drive(
        self,
        letter
    ):

        return self.create_populated_drive(

            letter=letter,

            drive_type=DriveType.REMOVABLE,

            volume_label="USB Storage",

            filesystem_name="exFAT",

            capacity_gib=100,

            utilisation_percentage=35
        )


    def create_optical_drive(
        self,
        letter
    ):

        drive = DriveMetadata(

            letter=letter,

            drive_type=DriveType.OPTICAL
        )

        return drive


    def create_network_drive(
        self,
        letter
    ):

        return self.create_populated_drive(

            letter=letter,

            drive_type=DriveType.NETWORK,

            volume_label="Shared Storage",

            filesystem_name="NTFS",

            capacity_gib=200,

            utilisation_percentage=75,

            volume_free_gib=400
        )


    def create_populated_drive(
        self,
        letter,
        drive_type,
        volume_label,
        filesystem_name,
        capacity_gib,
        utilisation_percentage,
        volume_free_gib=None
    ):

        volume_information = (
            self.create_volume_information(

                letter=letter,

                volume_label=volume_label,

                filesystem_name=filesystem_name
            )
        )

        storage_information = (
            self.create_storage_information(

                capacity_gib=capacity_gib,

                utilisation_percentage=(
                    utilisation_percentage
                ),

                volume_free_gib=volume_free_gib
            )
        )

        drive = DriveMetadata(

            letter=letter,

            drive_type=drive_type,

            volume_information=volume_information,

            storage_information=storage_information
        )

        return drive


    def create_volume_information(
        self,
        letter,
        volume_label,
        filesystem_name
    ):

        # Assign stable, distinct synthetic serial numbers.

        serial_number = (

            0x10000000

            + ord(letter)

            - ord("A")
        )

        information = DriveVolumeInformation(

            volume_label=volume_label,

            filesystem_name=filesystem_name,

            serial_number=serial_number,

            maximum_component_length=255,

            filesystem_flags=0
        )

        return information


    def create_storage_information(
        self,
        capacity_gib,
        utilisation_percentage,
        volume_free_gib=None
    ):

        capacity_bytes = (

            capacity_gib

            * self.GIB
        )

        used_bytes = (

            capacity_bytes

            * utilisation_percentage

            // 100
        )

        caller_free_bytes = (

            capacity_bytes

            - used_bytes
        )

        if volume_free_gib is None:

            volume_free_bytes = caller_free_bytes

        else:

            volume_free_bytes = (

                volume_free_gib

                * self.GIB
            )

        information = DriveStorageInformation(

            total_bytes=capacity_bytes,

            total_free_bytes=volume_free_bytes,

            available_free_bytes=caller_free_bytes
        )

        return information