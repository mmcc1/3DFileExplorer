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

from pathlib import PureWindowsPath

from models.directory_snapshot import DirectorySnapshot

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from layout.gateway_layout_item import GatewayLayoutItem

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DirectoryEnvironmentBuilder:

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
            DirectorySnapshot
        ):

            raise TypeError(
                "Expected a directory snapshot."
            )

        gateway_items = self.create_gateway_items(
            snapshot
        )

        layout = self.layout_engine.create_layout(
            files=snapshot.files,
            gateway_items=gateway_items
        )

        return layout


    def create_gateway_items(
        self,
        snapshot
    ):

        items = []

        if snapshot.has_parent:

            parent = self.create_parent_gateway(
                snapshot.parent_path
            )

            items.append(
                parent
            )

        elif self.is_drive_root(
            snapshot.directory_path
        ):

            drive_hub = self.create_drive_hub_gateway()

            items.append(
                drive_hub
            )

        for directory in snapshot.directories:

            child = self.create_child_gateway(
                directory
            )

            items.append(
                child
            )

        return tuple(
            items
        )


    @staticmethod
    def is_drive_root(
        directory_path
    ):

        path = PureWindowsPath(
            directory_path
        )

        drive = path.drive

        if len(drive) != 2:

            return False

        if drive[1] != ":":

            return False

        if drive[0].upper() not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

            return False

        if path.root != "\\":

            return False

        return path == PureWindowsPath(
            path.anchor
        )


    def create_parent_gateway(
        self,
        parent_path
    ):

        path = PureWindowsPath(
            parent_path
        )

        name = path.name

        # Drive roots and UNC share roots do not
        # have a final directory name.

        if not name:

            name = str(
                path
            )

        item = self.create_gateway_item(
            name=name,
            destination_path=parent_path,
            gateway_type=GatewayType.PARENT_DIRECTORY
        )

        return item


    def create_drive_hub_gateway(self):

        item = self.create_gateway_item(

            name="Drive Hub",

            destination_path=None,

            gateway_type=GatewayType.DRIVE_HUB
        )

        return item


    def create_child_gateway(
        self,
        directory
    ):

        item = self.create_gateway_item(
            name=directory.name,
            destination_path=directory.absolute_path,
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        return item


    def create_gateway_item(
        self,
        name,
        destination_path,
        gateway_type
    ):

        metadata = GatewayMetadata(
            name=name,
            destination_path=destination_path,
            gateway_type=gateway_type
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=gateway_type
        )

        item = GatewayLayoutItem(
            metadata=metadata,
            visual_properties=visual_properties
        )

        return item