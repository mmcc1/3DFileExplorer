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

from pathlib import Path

from panda3d.core import CardMaker
from panda3d.core import Filename
from panda3d.core import Shader
from panda3d.core import TransparencyAttrib

from spatial.gateway_energy_properties import GatewayEnergyProperties


class GatewayEnergyField:

    _shared_shader = None


    def __init__(
        self,
        parent,
        visual_properties,
        energy_properties=None,
        animation_phase=0.0
    ):

        self.parent = parent

        self.visual_properties = visual_properties

        if energy_properties is None:

            energy_properties = GatewayEnergyProperties()

        self.energy_properties = energy_properties

        self.animation_phase = animation_phase

        self.node = None

        self.field_node = None

        self.create()


    @classmethod
    def get_shader(cls):

        if cls._shared_shader is not None:

            return cls._shared_shader

        shader_directory = (
            Path(__file__).resolve().parent
            / "shaders"
        )

        vertex_path = (
            shader_directory
            / "gateway_energy.vert"
        )

        fragment_path = (
            shader_directory
            / "gateway_energy.frag"
        )

        if not vertex_path.is_file():

            raise FileNotFoundError(
                f"Gateway vertex shader not found: {vertex_path}"
            )

        if not fragment_path.is_file():

            raise FileNotFoundError(
                f"Gateway fragment shader not found: {fragment_path}"
            )

        vertex_filename = Filename.fromOsSpecific(
            str(vertex_path)
        )

        fragment_filename = Filename.fromOsSpecific(
            str(fragment_path)
        )

        shader = Shader.load(
            Shader.SL_GLSL,
            vertex_filename,
            fragment_filename
        )

        if shader is None:

            raise RuntimeError(
                "Unable to load gateway energy shader."
            )

        cls._shared_shader = shader

        return cls._shared_shader


    def create(self):

        self.destroy()

        if not self.energy_properties.enabled:

            return

        self.node = self.parent.attachNewNode(
            "gateway_energy_field"
        )

        self.create_field_geometry()

        self.configure_rendering()

        self.apply_shader_inputs()


    def create_field_geometry(self):

        properties = self.visual_properties

        half_width = (
            properties.entrance_width / 2
        )

        card = CardMaker(
            "gateway_energy_surface"
        )

        card.setFrame(
            -half_width,
            half_width,
            0,
            properties.entrance_height
        )

        self.field_node = self.node.attachNewNode(
            card.generate()
        )


    def configure_rendering(self):

        shader = self.get_shader()

        self.field_node.setShader(
            shader
        )

        self.field_node.setLightOff()

        self.field_node.setTwoSided(
            True
        )

        self.field_node.setTransparency(
            TransparencyAttrib.M_alpha
        )

        # Retain depth testing so that opaque geometry
        # correctly obscures the energy field.

        self.field_node.setDepthTest(
            True
        )

        # Transparent surfaces should not prevent
        # subsequently rendered geometry from appearing.

        self.field_node.setDepthWrite(
            False
        )

        self.field_node.setBin(
            "transparent",
            0
        )


    def apply_shader_inputs(self):

        properties = self.energy_properties

        self.field_node.setShaderInput(
            "gateway_colour",
            *self.visual_properties.colour
        )

        self.field_node.setShaderInput(
            "field_opacity",
            properties.opacity
        )

        self.field_node.setShaderInput(
            "animation_speed",
            properties.animation_speed
        )

        self.field_node.setShaderInput(
            "scan_line_density",
            properties.scan_line_density
        )

        self.field_node.setShaderInput(
            "scan_line_intensity",
            properties.scan_line_intensity
        )

        self.field_node.setShaderInput(
            "energy_band_intensity",
            properties.energy_band_intensity
        )

        self.field_node.setShaderInput(
            "energy_band_width",
            properties.energy_band_width
        )

        self.field_node.setShaderInput(
            "edge_intensity",
            properties.edge_intensity
        )

        self.field_node.setShaderInput(
            "pulse_intensity",
            properties.pulse_intensity
        )

        self.field_node.setShaderInput(
            "chevron_intensity",
            properties.chevron_intensity
        )

        self.field_node.setShaderInput(
            "animation_phase",
            self.animation_phase
        )


    def set_energy_properties(
        self,
        energy_properties
    ):

        self.energy_properties = energy_properties

        if not energy_properties.enabled:

            self.destroy()

            return

        if self.field_node is None:

            self.create()

        else:

            self.apply_shader_inputs()


    def set_animation_phase(
        self,
        animation_phase
    ):

        self.animation_phase = animation_phase

        if self.field_node is not None:

            self.field_node.setShaderInput(
                "animation_phase",
                animation_phase
            )


    def show(self):

        if self.node is not None:

            self.node.show()


    def hide(self):

        if self.node is not None:

            self.node.hide()


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

        self.node = None

        self.field_node = None