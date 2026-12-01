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

from panda3d.core import CardMaker

from rendering.gateway_metadata_texture import GatewayMetadataTexture

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from rendering.drive_gateway_metadata_texture import (
    DriveGatewayMetadataTexture
)


class GatewaySignage:

    def __init__(
        self,
        parent,
        metadata,
        visual_properties,
        surface_offset=0.005,
        margin=0.08
    ):

        if surface_offset <= 0:

            raise ValueError(
                "Surface offset must be positive."
            )

        if margin < 0:

            raise ValueError(
                "Signage margin cannot be negative."
            )

        if margin * 2 >= min(
            visual_properties.width,
            visual_properties.depth,
            visual_properties.header_height
        ):

            raise ValueError(
                "Signage margin is too large."
            )

        self.parent = parent

        self.metadata = metadata

        self.visual_properties = visual_properties

        self.surface_offset = surface_offset

        self.margin = margin

        self.node = None

        self.header_texture = None

        self.top_texture = None

        self.create()


    @property
    def is_materialised(self):

        return (
            self.node is not None
            and not self.node.isEmpty()
            and self.header_texture is not None
            and self.top_texture is not None
        )


    @property
    def is_visible(self):

        return (
            self.is_materialised
            and not self.node.isHidden()
        )


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "gateway_signage"
        )

        try:

            texture_generator = (
                self.create_texture_generator()
            )

            self.header_texture = (
                texture_generator.create_header_texture()
            )

            self.top_texture = (
                texture_generator.create_top_texture()
            )

            self.create_front_panel()

            self.create_rear_panel()

            self.create_top_panel()

        except Exception:

            self.destroy()

            raise


    def create_texture_generator(self):

        if isinstance(
            self.metadata,
            DriveGatewayMetadata
        ):

            texture_generator = (
                DriveGatewayMetadataTexture(

                    metadata=self.metadata,

                    visual_properties=self.visual_properties
                )
            )

        else:

            texture_generator = GatewayMetadataTexture(

                metadata=self.metadata,

                visual_properties=self.visual_properties
            )

        return texture_generator


    def create_panel(
        self,
        name,
        width,
        height,
        position,
        orientation,
        texture
    ):

        half_width = width / 2

        half_height = height / 2

        card = CardMaker(
            name
        )

        card.setFrame(
            -half_width,
            half_width,
            -half_height,
            half_height
        )

        panel = self.node.attachNewNode(
            card.generate()
        )

        panel.setPos(
            *position
        )

        panel.setHpr(
            *orientation
        )

        panel.setTexture(
            texture
        )

        panel.setLightOff()

        panel.setColor(
            1.0,
            1.0,
            1.0,
            1.0
        )

        return panel


    def create_front_panel(self):

        properties = self.visual_properties

        width = (
            properties.width - self.margin * 2
        )

        height = (
            properties.header_height - self.margin * 2
        )

        centre_z = (
            properties.entrance_height
            + properties.header_height / 2
        )

        position = (
            0,
            -properties.depth / 2 - self.surface_offset,
            centre_z
        )

        self.create_panel(
            name="gateway_front_signage",
            width=width,
            height=height,
            position=position,
            orientation=(0, 0, 0),
            texture=self.header_texture
        )


    def create_rear_panel(self):

        properties = self.visual_properties

        width = (
            properties.width - self.margin * 2
        )

        height = (
            properties.header_height - self.margin * 2
        )

        centre_z = (
            properties.entrance_height
            + properties.header_height / 2
        )

        position = (
            0,
            properties.depth / 2 + self.surface_offset,
            centre_z
        )

        self.create_panel(
            name="gateway_rear_signage",
            width=width,
            height=height,
            position=position,
            orientation=(180, 0, 0),
            texture=self.header_texture
        )


    def create_top_panel(self):

        properties = self.visual_properties

        width = (
            properties.width - self.margin * 2
        )

        height = (
            properties.depth - self.margin * 2
        )

        position = (
            0,
            0,
            properties.height + self.surface_offset
        )

        self.create_panel(
            name="gateway_top_signage",
            width=width,
            height=height,
            position=position,
            orientation=(0, -90, 0),
            texture=self.top_texture
        )


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None

        self.header_texture = None

        self.top_texture = None