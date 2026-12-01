#     £DFileExplorer - An immersive 3D file explorer for Windows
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

import random

from datetime import datetime
from pathlib import PureWindowsPath

from models.file_metadata import FileMetadata
from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from layout.gateway_layout_item import GatewayLayoutItem

from spatial.gateway_visual_properties import GatewayVisualProperties


class SyntheticFilesystem:

    def __init__(
        self,
        seed=42
    ):

        self.seed = seed

        self.directory_path = PureWindowsPath(
            r"C:\Projects\Example"
        )


    def create_files(
        self,
        count
    ):

        if type(count) is not int or count < 0:

            raise ValueError(
                "File count must be a non-negative integer."
            )

        generator = random.Random(
            self.seed
        )

        timestamp = datetime.now()

        extensions = (

            "txt",

            "pdf",

            "py",

            "png",

            "mp4",

            "zip",

            "json",

            "docx",

            "xlsx"
        )

        files = []

        for index in range(count):

            extension = generator.choice(
                extensions
            )

            exponent = generator.uniform(
                0,
                12
            )

            size_bytes = int(
                10 ** exponent
            )

            metadata = FileMetadata(
                name=f"File_{index:04d}.{extension}",
                size_bytes=size_bytes,
                created_at=timestamp,
                modified_at=timestamp
            )

            files.append(
                metadata
            )

        return tuple(
            files
        )


    def create_gateways(
        self,
        count,
        include_parent=True,
        include_drive=True
    ):

        if type(count) is not int or count < 0:

            raise ValueError(
                "Directory count must be a non-negative integer."
            )

        items = []

        if include_parent:

            parent_path = self.directory_path.parent

            parent = self.create_gateway_item(
                name=parent_path.name,
                destination_path=str(parent_path),
                gateway_type=GatewayType.PARENT_DIRECTORY
            )

            items.append(
                parent
            )

        for index in range(count):

            name = (
                f"Directory_{index:04d}"
            )

            destination_path = (
                self.directory_path / name
            )

            item = self.create_gateway_item(
                name=name,
                destination_path=str(destination_path),
                gateway_type=GatewayType.CHILD_DIRECTORY
            )

            items.append(
                item
            )

        if include_drive:

            drive = self.create_gateway_item(
                name="D:\\",
                destination_path="D:\\",
                gateway_type=GatewayType.DRIVE
            )

            items.append(
                drive
            )

        return tuple(
            items
        )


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