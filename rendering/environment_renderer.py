#     £DFileExplorer - An immersive 3D file exploer for Windows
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

from rendering.ground_grid import GroundGrid
from rendering.city_infrastructure import CityInfrastructure

from rendering.gateway_infrastructure import GatewayInfrastructure

from rendering.navigation_plaza import NavigationPlaza

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)

from rendering.file_monolith import FileMonolith

from rendering.directory_gateway import DirectoryGateway

from spatial.gateway_energy_properties import (
    GatewayEnergyProperties
)

class EnvironmentRenderer:

    def __init__(
        self,
        parent,
        grid_spacing=1.0,
        grid_major_interval=5,
        infrastructure_properties=None,
        gateway_energy_properties=None
    ):

        if grid_spacing <= 0:

            raise ValueError(
                "Grid spacing must be positive."
            )

        if grid_major_interval < 1:

            raise ValueError(
                "Grid major interval must be at least one."
            )

        self.parent = parent

        self.grid_spacing = grid_spacing

        self.grid_major_interval = grid_major_interval

        self.layout = None

        self.node = None

        self.ground_grid = None

        if infrastructure_properties is None:

            infrastructure_properties = (
                InfrastructureVisualProperties()
            )

        self.infrastructure_properties = (
            infrastructure_properties
        )

        self.city_infrastructure = None

        self.gateway_infrastructure = None

        self.navigation_plaza = None

        self.file_monoliths_node = None

        self.file_monoliths = []

        if gateway_energy_properties is None:

            gateway_energy_properties = (
                GatewayEnergyProperties()
            )

        self.gateway_energy_properties = (
            gateway_energy_properties
        )

        self.directory_gateways_node = None

        self.directory_gateways = []


    @property
    def is_materialised(self):

        return (
            self.node is not None
            and not self.node.isEmpty()
        )


    def create(
        self,
        layout
    ):

        if self.is_materialised:

            raise RuntimeError(
                "An environment is already materialised."
            )

        self.layout = layout

        try:

            self.node = self.parent.attachNewNode(
                "directory_environment"
            )

            self.create_ground_grid()

            self.create_city_infrastructure()

            self.create_gateway_infrastructure()

            self.create_navigation_plaza()

            self.create_file_monoliths()

            self.create_directory_gateways()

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


    def create_city_infrastructure(self):

        self.city_infrastructure = CityInfrastructure(
            parent=self.node,
            city_layout=self.layout.city,
            visual_properties=self.infrastructure_properties
        )


    def create_gateway_infrastructure(self):

        district = self.layout.gateway_district

        if district is None:

            return

        self.gateway_infrastructure = GatewayInfrastructure(
            parent=self.node,
            district=district,
            visual_properties=self.infrastructure_properties
        )


    def create_navigation_plaza(self):

        self.navigation_plaza = NavigationPlaza(
            parent=self.node,
            position=self.layout.navigation_origin,
            visual_properties=self.infrastructure_properties
        )

    
    def create_file_monoliths(self):

        self.file_monoliths_node = self.node.attachNewNode(
            "file_monoliths"
        )

        for block in self.layout.city.blocks:

            placements = block.get_world_file_placements()

            for placement in placements:

                monolith = self.create_file_monolith(
                    placement
                )

                self.file_monoliths.append(
                    monolith
                )


    def create_file_monolith(
        self,
        placement
    ):

        properties = placement.visual_properties

        monolith = FileMonolith(
            parent=self.file_monoliths_node,
            position=placement.position,
            dimensions=properties.dimensions,
            colour=properties.colour,
            metadata=placement.metadata
        )

        return monolith


    @property
    def file_monolith_count(self):

        return len(
            self.file_monoliths
        )


    def destroy_file_monoliths(self):

        for monolith in self.file_monoliths:

            monolith.destroy()

        self.file_monoliths.clear()

        if self.file_monoliths_node is not None:

            self.file_monoliths_node.removeNode()

        self.file_monoliths_node = None

    
    def create_directory_gateways(self):

        self.directory_gateways_node = (
            self.node.attachNewNode(
                "directory_gateways"
            )
        )

        district = self.layout.gateway_district

        if district is None:

            return

        for index, placement in enumerate(
            district.placements
        ):

            animation_phase = (
                index * 1.5
            )

            gateway = self.create_directory_gateway(
                placement=placement,
                animation_phase=animation_phase
            )

            self.directory_gateways.append(
                gateway
            )


    def create_directory_gateway(
        self,
        placement,
        animation_phase
    ):

        gateway = DirectoryGateway(
            parent=self.directory_gateways_node,
            position=placement.position,
            visual_properties=placement.visual_properties,
            heading=placement.heading,
            metadata=placement.metadata,
            energy_properties=self.gateway_energy_properties,
            animation_phase=animation_phase
        )

        return gateway


    @property
    def directory_gateway_count(self):

        return len(
            self.directory_gateways
        )


    def get_directory_gateways(self):

        return tuple(
            self.directory_gateways
        )


    def destroy_directory_gateways(self):

        for gateway in self.directory_gateways:

            gateway.destroy()

        self.directory_gateways.clear()

        if self.directory_gateways_node is not None:

            self.directory_gateways_node.removeNode()

        self.directory_gateways_node = None


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        self.destroy_directory_gateways()

        self.destroy_file_monoliths()

        components = (

            self.navigation_plaza,

            self.gateway_infrastructure,

            self.city_infrastructure
        )

        for component in components:

            if component is not None:

                component.destroy()

        self.navigation_plaza = None

        self.gateway_infrastructure = None

        self.city_infrastructure = None

        if self.ground_grid is not None:

            self.ground_grid.destroy()

        self.ground_grid = None

        if self.node is not None:

            self.node.removeNode()

        self.node = None

        self.layout = None