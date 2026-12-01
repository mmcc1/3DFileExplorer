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

from rendering.file_rendering_mode import FileRenderingMode

from rendering.batched_file_renderer import BatchedFileRenderer

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.gateway_structure_renderer import (
    GatewayStructureRenderer
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)

from rendering.gateway_signage_manager import (
    GatewaySignageManager
)

from spatial.gateway_signage_policy import (
    GatewaySignagePolicy
)

from spatial.file_metadata_policy import (
    FileMetadataPolicy
)

class EnvironmentRenderer:

    def __init__(
        self,
        parent,
        grid_spacing=1.0,
        grid_major_interval=5,
        infrastructure_properties=None,
        gateway_energy_properties=None,
        file_rendering_mode=FileRenderingMode.INDIVIDUAL,
        include_metadata_textures=None,
        gateway_structure_rendering_mode=(
            GatewayStructureRenderingMode.INDIVIDUAL
        ),
        gateway_signage_rendering_mode=(
            GatewaySignageRenderingMode.EAGER
        ),
        gateway_signage_policy=None,
        enable_dynamic_metadata=False,
        file_metadata_policy=None
    ):

        if not isinstance(
            file_rendering_mode,
            FileRenderingMode
        ):

            raise ValueError(
                "Invalid file rendering mode."
            )

        if not isinstance(
            gateway_signage_rendering_mode,
            GatewaySignageRenderingMode
        ):

            raise ValueError(
                "Invalid gateway signage rendering mode."
            )

        if gateway_signage_policy is None:

            gateway_signage_policy = (
                GatewaySignagePolicy()
            )

        if not isinstance(
            gateway_signage_policy,
            GatewaySignagePolicy
        ):

            raise TypeError(
                "Invalid gateway signage policy."
            )

        if not isinstance(
            gateway_structure_rendering_mode,
            GatewayStructureRenderingMode
        ):

            raise ValueError(
                "Invalid gateway structure rendering mode."
            )

        if include_metadata_textures is None:

            include_metadata_textures = (

                file_rendering_mode

                == FileRenderingMode.INDIVIDUAL
            )

        if not isinstance(
            include_metadata_textures,
            bool
        ):

            raise ValueError(
                "Metadata texture configuration must be boolean."
            )

        if (

            file_rendering_mode == FileRenderingMode.BATCHED

            and include_metadata_textures
        ):

            raise ValueError(
                "Batched file rendering does not support "
                "eager metadata textures."
            )

        if not isinstance(
            enable_dynamic_metadata,
            bool
        ):

            raise ValueError(
                "Enable dynamic metadata must be a boolean."
            )

        if (

            enable_dynamic_metadata

            and file_rendering_mode != FileRenderingMode.BATCHED
        ):

            raise ValueError(
                "Dynamic file metadata requires "
                "batched file rendering."
            )

        if file_metadata_policy is None:

            file_metadata_policy = (
                FileMetadataPolicy()
            )

        if not isinstance(
            file_metadata_policy,
            FileMetadataPolicy
        ):

            raise TypeError(
                "Expected a file metadata policy."
            )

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

        self.batched_file_renderer = None

        self.file_monoliths = []

        if gateway_energy_properties is None:

            gateway_energy_properties = (
                GatewayEnergyProperties()
            )

        self.gateway_energy_properties = (
            gateway_energy_properties
        )

        self.directory_gateways_node = None

        self.gateway_structure_renderer = None

        self.gateway_signage_manager = None

        self.gateway_signage_rendering_mode = (
            gateway_signage_rendering_mode
        )

        self.gateway_signage_policy = (
            gateway_signage_policy
        )

        self.directory_gateways = []

        self.gateway_structure_rendering_mode = (
            gateway_structure_rendering_mode
        )
        self.file_rendering_mode = file_rendering_mode

        self.include_metadata_textures = (
            include_metadata_textures
        )

        self.enable_dynamic_metadata = (
            enable_dynamic_metadata
        )

        self.file_metadata_policy = (
            file_metadata_policy
        )

        self._destruction_started = False


    @property
    def is_materialised(self):

        return (
            self.node is not None
            and not self.node.isEmpty()
        )

    
    @property
    def uses_batched_file_rendering(self):

        return (

            self.file_rendering_mode

            == FileRenderingMode.BATCHED
        )


    @property
    def uses_dynamic_file_metadata(self):

        return self.enable_dynamic_metadata


    @property
    def uses_batched_gateway_structure_rendering(self):

        return (

            self.gateway_structure_rendering_mode

            == GatewayStructureRenderingMode.BATCHED
        )


    @property
    def uses_dynamic_gateway_signage(self):

        return (

            self.gateway_signage_rendering_mode

            == GatewaySignageRenderingMode.DYNAMIC
        )


    def create(
        self,
        layout
    ):

        if self.is_materialised:

            raise RuntimeError(
                "An environment is already materialised."
            )

        self._destruction_started = False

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

        if self.uses_batched_file_rendering:

            self.create_batched_file_monoliths()

        else:

            self.create_individual_file_monoliths()

    
    def create_batched_file_monoliths(self):

        self.batched_file_renderer = BatchedFileRenderer(

            parent=self.node,

            city_layout=self.layout.city,

            enable_dynamic_metadata=(
                self.enable_dynamic_metadata
            ),

            file_metadata_policy=(
                self.file_metadata_policy
            )
        )


    def create_individual_file_monoliths(self):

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

        metadata = None

        if self.include_metadata_textures:

            metadata = placement.metadata

        monolith = FileMonolith(
            parent=self.file_monoliths_node,
            position=placement.position,
            dimensions=properties.dimensions,
            colour=properties.colour,
            metadata=metadata
        )

        return monolith


    @property
    def file_monolith_count(self):

        if self.uses_batched_file_rendering:

            if self.batched_file_renderer is None:

                return 0

            return (
                self.batched_file_renderer.materialised_file_count
            )

        return len(
            self.file_monoliths
        )


    @property
    def file_geometry_root(self):

        if self.uses_batched_file_rendering:

            if self.batched_file_renderer is None:

                return None

            return self.batched_file_renderer.node

        return self.file_monoliths_node


    @property
    def file_metadata_manager(self):

        if self.batched_file_renderer is None:

            return None

        return (
            self.batched_file_renderer.file_metadata_manager
        )


    @property
    def resident_file_metadata_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.resident_metadata_count
        )


    @property
    def materialised_file_metadata_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.materialised_metadata_count
        )


    @property
    def visible_file_metadata_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.visible_metadata_count
        )


    @property
    def file_metadata_geometry_node_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.metadata_geometry_node_count
        )


    @property
    def file_metadata_vertex_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.metadata_vertex_count
        )


    @property
    def file_metadata_triangle_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.metadata_triangle_count
        )


    @property
    def file_metadata_texture_count(self):

        if self.batched_file_renderer is None:

            return 0

        return (
            self.batched_file_renderer.metadata_texture_count
        )


    @property
    def file_metadata_statistics(self):

        if self.batched_file_renderer is None:

            return None

        return (
            self.batched_file_renderer.metadata_statistics
        )


    def update_file_metadata(
        self,
        camera,
        current_time
    ):

        if self._destruction_started:

            return None

        if not self.uses_dynamic_file_metadata:

            return None

        if self.batched_file_renderer is None:

            return None

        if not self.is_materialised:

            return None

        if self.node.isHidden():

            return None

        selection = (
            self.batched_file_renderer.update_file_metadata(

                camera=camera,

                current_time=current_time
            )
        )

        return selection


    def destroy_file_monoliths(self):

        if self.batched_file_renderer is not None:

            self.batched_file_renderer.destroy()

            self.batched_file_renderer = None

        self.destroy_individual_file_monoliths()


    
    def destroy_individual_file_monoliths(self):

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

        if self.uses_batched_gateway_structure_rendering:

            self.create_batched_gateway_structures()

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

        if self.uses_dynamic_gateway_signage:

            self.create_gateway_signage_manager()


    def create_gateway_signage_manager(self):

        if not self.directory_gateways:

            return

        self.gateway_signage_manager = (
            GatewaySignageManager(

                gateways=self.get_directory_gateways(),

                policy=self.gateway_signage_policy
            )
        )


    def create_batched_gateway_structures(self):

        self.gateway_structure_renderer = (
            GatewayStructureRenderer(
                parent=self.directory_gateways_node,
                gateway_district=self.layout.gateway_district
            )
        )


    def create_directory_gateway(
        self,
        placement,
        animation_phase
    ):

        include_structure = (
            not self.uses_batched_gateway_structure_rendering
        )

        include_signage = (
            not self.uses_dynamic_gateway_signage
        )

        gateway = DirectoryGateway(
            parent=self.directory_gateways_node,
            position=placement.position,
            visual_properties=placement.visual_properties,
            heading=placement.heading,
            metadata=placement.metadata,
            energy_properties=self.gateway_energy_properties,
            animation_phase=animation_phase,
            include_structure=include_structure,
            include_signage=include_signage
        )

        return gateway


    @property
    def directory_gateway_count(self):

        return len(
            self.directory_gateways
        )


    @property
    def materialised_gateway_signage_count(self):

        count = sum(

            1

            for gateway in self.directory_gateways

            if gateway.is_signage_materialised
        )

        return count


    @property
    def gateway_geometry_root(self):

        return self.directory_gateways_node


    def get_directory_gateways(self):

        return tuple(
            self.directory_gateways
        )


    def update_gateway_signage(
        self,
        camera,
        current_time
    ):
        if self._destruction_started:

            return None

        if self.gateway_signage_manager is None:

            return None

        if not self.is_materialised:

            return None

        if self.node.isHidden():

            return None

        camera_position = camera.getPos(
            self.directory_gateways_node
        )

        position = (

            camera_position.getX(),

            camera_position.getY(),

            camera_position.getZ()
        )

        selection = self.gateway_signage_manager.update(

            camera_position=position,

            current_time=current_time
        )

        return selection


    def destroy_gateway_signage_manager(self):

        if self.gateway_signage_manager is None:

            return

        try:

            self.gateway_signage_manager.destroy()

        finally:

            self.gateway_signage_manager = None


    def destroy_directory_gateways(self):

        try:

            self.destroy_gateway_signage_manager()

        finally:

            try:

                if self.gateway_structure_renderer is not None:

                    self.gateway_structure_renderer.destroy()

            finally:

                self.gateway_structure_renderer = None

                self.destroy_individual_directory_gateways()


    def destroy_individual_directory_gateways(self):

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

        self._destruction_started = True

        self.destroy_file_monoliths()

        self.destroy_directory_gateways()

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