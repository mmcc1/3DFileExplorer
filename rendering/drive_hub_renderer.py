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

import math

from dataclasses import replace

from layout.drive_hub_layout import DriveHubLayout

from rendering.ground_grid import GroundGrid

from rendering.drive_hub_infrastructure import (
    DriveHubInfrastructure
)

from rendering.drive_hub_visual_properties import (
    DriveHubVisualProperties
)

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)

from rendering.navigation_plaza import NavigationPlaza

from rendering.directory_gateway import DirectoryGateway

from spatial.gateway_energy_properties import (
    GatewayEnergyProperties
)


class DriveHubRenderer:

    def __init__(
        self,
        parent,
        grid_spacing=1.0,
        grid_major_interval=5,
        infrastructure_properties=None,
        gateway_energy_properties=None,
        hub_visual_properties=None
    ):

        if not math.isfinite(
            grid_spacing
        ) or grid_spacing <= 0:

            raise ValueError(
                "Grid spacing must be positive and finite."
            )

        if (
            type(grid_major_interval) is not int
            or grid_major_interval < 1
        ):

            raise ValueError(
                "Grid major interval must be "
                "a positive integer."
            )

        if infrastructure_properties is None:

            infrastructure_properties = (
                InfrastructureVisualProperties()
            )

        if gateway_energy_properties is None:

            gateway_energy_properties = (
                GatewayEnergyProperties()
            )

        if hub_visual_properties is None:

            hub_visual_properties = (
                DriveHubVisualProperties()
            )

        if not isinstance(
            infrastructure_properties,
            InfrastructureVisualProperties
        ):

            raise TypeError(
                "Invalid infrastructure visual properties."
            )

        if not isinstance(
            gateway_energy_properties,
            GatewayEnergyProperties
        ):

            raise TypeError(
                "Invalid gateway energy properties."
            )

        if not isinstance(
            hub_visual_properties,
            DriveHubVisualProperties
        ):

            raise TypeError(
                "Invalid drive hub visual properties."
            )

        self.parent = parent

        self.grid_spacing = grid_spacing

        self.grid_major_interval = grid_major_interval

        self.infrastructure_properties = (
            infrastructure_properties
        )

        self.gateway_energy_properties = (
            gateway_energy_properties
        )

        self.hub_visual_properties = (
            hub_visual_properties
        )

        self.layout = None

        self.node = None

        self.ground_grid = None

        self.drive_hub_infrastructure = None

        self.navigation_plaza = None

        self.drive_gateways_node = None

        self.drive_gateways = []


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()
        )


    @property
    def file_monolith_count(self):

        return 0


    @property
    def drive_gateway_count(self):

        return len(
            self.drive_gateways
        )


    @property
    def directory_gateway_count(self):

        return self.drive_gateway_count


    def create(
        self,
        layout
    ):

        if self.is_materialised:

            raise RuntimeError(
                "An environment is already materialised."
            )

        if not isinstance(
            layout,
            DriveHubLayout
        ):

            raise TypeError(
                "Expected a drive hub layout."
            )

        self.layout = layout

        try:

            self.node = self.parent.attachNewNode(
                "drive_hub_environment"
            )

            self.create_ground_grid()

            self.create_drive_hub_infrastructure()

            self.create_navigation_plaza()

            self.create_drive_gateways()

        except Exception:

            self.destroy()

            raise


    def create_ground_grid(self):

        bounds = self.layout.bounds

        self.ground_grid = GroundGrid(

            parent=self.node,

            width=bounds.width,

            depth=bounds.depth,

            spacing=self.grid_spacing,

            major_interval=self.grid_major_interval,

            position=bounds.centre
        )


    def create_drive_hub_infrastructure(self):

        self.drive_hub_infrastructure = (
            DriveHubInfrastructure(

                parent=self.node,

                layout=self.layout,

                visual_properties=self.hub_visual_properties,

                infrastructure_properties=(
                    self.infrastructure_properties
                )
            )
        )


    def create_plaza_visual_properties(self):

        # Preserve shared infrastructure settings while
        # applying the hub's plaza dimensions and colours.

        properties = replace(

            self.infrastructure_properties,

            plaza_radius=self.layout.plaza_radius,

            plaza_surface_colour=(
                self.hub_visual_properties.plaza_surface_colour
            ),

            plaza_colour=(
                self.hub_visual_properties.plaza_colour
            )
        )

        return properties


    def create_navigation_plaza(self):

        properties = (
            self.create_plaza_visual_properties()
        )

        self.navigation_plaza = NavigationPlaza(

            parent=self.node,

            position=self.layout.navigation_origin,

            visual_properties=properties
        )


    def create_drive_gateways(self):

        self.drive_gateways_node = (
            self.node.attachNewNode(
                "drive_gateways"
            )
        )

        for index, placement in enumerate(
            self.layout.placements
        ):

            animation_phase = (

                index

                * 1.5
            )

            gateway = self.create_drive_gateway(

                placement=placement,

                animation_phase=animation_phase
            )

            self.drive_gateways.append(
                gateway
            )


    def create_drive_gateway(
        self,
        placement,
        animation_phase
    ):

        gateway = DirectoryGateway(

            parent=self.drive_gateways_node,

            position=placement.position,

            visual_properties=placement.visual_properties,

            heading=placement.heading,

            metadata=placement.metadata,

            energy_properties=self.gateway_energy_properties,

            animation_phase=animation_phase
        )

        return gateway


    def get_drive_gateways(self):

        return tuple(
            self.drive_gateways
        )


    def get_directory_gateways(self):

        # Maintain compatibility with the existing
        # gateway crossing monitor and renderer interface.

        return self.get_drive_gateways()


    def destroy_drive_gateways(self):

        for gateway in self.drive_gateways:

            gateway.destroy()

        self.drive_gateways.clear()

        if self.drive_gateways_node is not None:

            self.drive_gateways_node.removeNode()

        self.drive_gateways_node = None


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        self.destroy_drive_gateways()

        components = (

            self.navigation_plaza,

            self.drive_hub_infrastructure,

            self.ground_grid
        )

        for component in components:

            if component is not None:

                component.destroy()

        self.navigation_plaza = None

        self.drive_hub_infrastructure = None

        self.ground_grid = None

        if self.node is not None:

            self.node.removeNode()

        self.node = None

        self.layout = None