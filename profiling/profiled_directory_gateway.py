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

from rendering.directory_gateway import DirectoryGateway

from profiling.gateway_profiling_configuration import (
    GatewayProfilingConfiguration
)

from profiling.gateway_component_timings import (
    GatewayComponentTimings
)


class ProfiledDirectoryGateway(DirectoryGateway):

    def __init__(
        self,
        parent,
        position,
        visual_properties,
        heading=0.0,
        metadata=None,
        energy_properties=None,
        animation_phase=0.0,
        profiling_configuration=None,
        component_timings=None,
        defer_signage=False
    ):

        if profiling_configuration is None:

            profiling_configuration = (
                GatewayProfilingConfiguration()
            )

        if not isinstance(
            profiling_configuration,
            GatewayProfilingConfiguration
        ):

            raise TypeError(
                "Expected a gateway profiling configuration."
            )

        if component_timings is None:

            component_timings = (
                GatewayComponentTimings()
            )

        if not isinstance(
            component_timings,
            GatewayComponentTimings
        ):

            raise TypeError(
                "Expected gateway component timings."
            )

        if not isinstance(defer_signage, bool):

            raise ValueError(
                "defer_signage must be boolean."
            )

        self.defer_signage = defer_signage

        self.profiling_configuration = (
            profiling_configuration
        )

        self.component_timings = (
            component_timings
        )

        super().__init__(
            parent=parent,
            position=position,
            visual_properties=visual_properties,
            heading=heading,
            metadata=metadata,
            energy_properties=energy_properties,
            animation_phase=animation_phase,
            include_structure=(
                self.profiling_configuration.include_structure
            ),
            include_signage=(
                self.profiling_configuration.include_signage

                and not self.defer_signage
            )
        )


    def create_pillars(self):

        self.component_timings.measure(

            "Pillars",

            super().create_pillars
        )


    def create_header(self):

        self.component_timings.measure(

            "Header",

            super().create_header
        )


    def create_signage(self):

        if not self.profiling_configuration.include_signage:

            return

        if self.metadata is None:

            return

        if self.defer_signage:

            return super().create_signage()

        self.component_timings.measure(

            "Signage",

            super().create_signage
        )


    def create_energy_field(self):

        if not self.profiling_configuration.include_energy:

            return

        self.component_timings.measure(

            "Energy field",

            super().create_energy_field
        )