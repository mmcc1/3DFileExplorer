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

from models.drive_metadata import DriveMetadata

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType


@dataclass(frozen=True)
class DriveGatewayMetadata(GatewayMetadata):

    drive_metadata: DriveMetadata


    def __post_init__(self):

        super().__post_init__()

        if not isinstance(
            self.drive_metadata,
            DriveMetadata
        ):

            raise TypeError(
                "Invalid drive metadata."
            )

        if self.gateway_type != GatewayType.DRIVE:

            raise ValueError(
                "Drive gateway metadata requires "
                "the drive gateway type."
            )

        if self.destination_path != (
            self.drive_metadata.absolute_path
        ):

            raise ValueError(
                "Gateway destination does not match "
                "the drive root path."
            )

        if self.name != self.drive_metadata.display_name:

            raise ValueError(
                "Gateway name does not match "
                "the drive display name."
            )


    @classmethod
    def from_drive(
        cls,
        drive_metadata
    ):

        if not isinstance(
            drive_metadata,
            DriveMetadata
        ):

            raise TypeError(
                "Expected drive metadata."
            )

        metadata = cls(

            name=drive_metadata.display_name,

            destination_path=drive_metadata.absolute_path,

            gateway_type=GatewayType.DRIVE,

            drive_metadata=drive_metadata
        )

        return metadata