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

from rendering.file_monolith import FileMonolith
from rendering.gateway_signage import GatewaySignage
from rendering.gateway_energy_field import GatewayEnergyField

from spatial.gateway_energy_properties import GatewayEnergyProperties


class DirectoryGateway:

    def __init__(
        self,
        parent,
        position,
        visual_properties,
        heading=0.0,
        metadata=None,
        energy_properties=None,
        animation_phase=0.0,
        include_structure=True,
        include_signage=True
    ):

        if not isinstance(
            include_structure,
            bool
        ):

            raise ValueError(
                "Include structure must be a boolean."
            )

        if not isinstance(
            include_signage,
            bool
        ):

            raise ValueError(
                "Include signage must be a boolean."
            )

        self.include_structure = include_structure

        self.include_signage = include_signage

        self.parent = parent

        self.position = position

        self.visual_properties = visual_properties

        self.heading = heading

        if metadata is not None:

            if metadata.gateway_type != visual_properties.gateway_type:

                raise ValueError(
                    "Gateway metadata and visual types do not match."
                )

        self.metadata = metadata

        self.signage = None

        if energy_properties is None:

            energy_properties = GatewayEnergyProperties()

        self.energy_properties = energy_properties

        self.animation_phase = animation_phase

        self.energy_field = None

        self.node = None

        self.left_pillar = None

        self.right_pillar = None

        self.header = None

        self.create()


    @property
    def is_materialised(self):

        return (
            self.node is not None
            and not self.node.isEmpty()
        )


    @property
    def has_signage_metadata(self):

        return self.metadata is not None


    @property
    def is_signage_materialised(self):

        return (
            self.signage is not None
            and self.signage.is_materialised
        )


    @property
    def is_signage_visible(self):

        return (
            self.is_signage_materialised
            and self.signage.is_visible
        )


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "directory_gateway"
        )

        try:

            self.node.setPos(
                *self.position
            )

            self.node.setH(
                self.heading
            )

            if self.include_structure:

                self.create_pillars()

                self.create_header()

            if self.include_signage:

                self.create_signage()

            self.create_energy_field()

        except Exception:

            self.destroy()

            raise


    def create_pillars(self):

        properties = self.visual_properties

        self.left_pillar = self.create_frame_component(
            position=(
                -properties.pillar_offset,
                0,
                0
            ),
            dimensions=properties.pillar_dimensions
        )

        self.right_pillar = self.create_frame_component(
            position=(
                properties.pillar_offset,
                0,
                0
            ),
            dimensions=properties.pillar_dimensions
        )


    def create_header(self):

        properties = self.visual_properties

        self.header = self.create_frame_component(
            position=(
                0,
                0,
                properties.entrance_height
            ),
            dimensions=properties.header_dimensions
        )

    
    def create_signage(self):

        if not self.has_signage_metadata:

            return

        if not self.is_materialised:

            raise RuntimeError(
                "Cannot create signage for an "
                "unmaterialised gateway."
            )

        if self.is_signage_materialised:

            return

        self.destroy_signage()

        self.signage = GatewaySignage(
            parent=self.node,
            metadata=self.metadata,
            visual_properties=self.visual_properties
        )


    def destroy_signage(self):

        if self.signage is None:

            return

        self.signage.destroy()

        self.signage = None


    def show_signage(self):

        if self.is_signage_materialised:

            self.signage.show()


    def hide_signage(self):

        if self.is_signage_materialised:

            self.signage.hide()

    
    def create_energy_field(self):

        self.energy_field = GatewayEnergyField(
            parent=self.node,
            visual_properties=self.visual_properties,
            energy_properties=self.energy_properties,
            animation_phase=self.animation_phase
        )


    def set_energy_properties(
        self,
        energy_properties
    ):

        self.energy_properties = energy_properties

        if self.energy_field is not None:

            self.energy_field.set_energy_properties(
                energy_properties
            )


    def create_frame_component(
        self,
        position,
        dimensions
    ):

        properties = self.visual_properties

        component = FileMonolith(
            parent=self.node,
            position=position,
            dimensions=dimensions,
            colour=properties.colour,
            surface_brightness=properties.surface_brightness,
            edge_thickness=properties.edge_thickness
        )

        return component


    def set_position(
        self,
        position
    ):

        self.position = position

        if self.node is not None:

            self.node.setPos(
                *position
            )


    def set_heading(
        self,
        heading
    ):

        self.heading = heading

        if self.node is not None:

            self.node.setH(
                heading
            )


    def destroy(self):

        if self.energy_field is not None:

            self.energy_field.destroy()

        self.energy_field = None

        self.destroy_signage()

        components = (
            self.left_pillar,
            self.right_pillar,
            self.header
        )

        for component in components:

            if component is not None:

                component.destroy()

        if self.node is not None:

            self.node.removeNode()

        self.left_pillar = None

        self.right_pillar = None

        self.header = None

        self.node = None