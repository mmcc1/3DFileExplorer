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

from models.drive_snapshot import DriveSnapshot

from models.drive_metadata import DriveMetadata

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.gateway_type import GatewayType

from layout.gateway_layout_item import GatewayLayoutItem

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DriveHubEnvironmentBuilder:

    def __init__(
        self,
        layout_engine
    ):

        self.layout_engine = layout_engine


    def build(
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

        gateway_items = self.create_gateway_items(
            snapshot
        )

        layout = self.layout_engine.create_layout(
            gateway_items=gateway_items
        )

        return layout


    def create_gateway_items(
        self,
        snapshot
    ):

        items = []

        for drive in snapshot.drives:

            item = self.create_drive_gateway(
                drive
            )

            items.append(
                item
            )

        return tuple(
            items
        )


    def create_drive_gateway(
        self,
        drive
    ):

        if not isinstance(
            drive,
            DriveMetadata
        ):

            raise TypeError(
                "Expected drive metadata."
            )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE
        )

        item = GatewayLayoutItem(

            metadata=metadata,

            visual_properties=visual_properties
        )

        return item