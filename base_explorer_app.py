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

from direct.showbase.ShowBase import ShowBase

from panda3d.core import WindowProperties

from filesystem.synthetic_filesystem import SyntheticFilesystem

from layout.city_layout_properties import CityLayoutProperties
from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine

from layout.gateway_layout_properties import GatewayLayoutProperties
from layout.gateway_district_planner import GatewayDistrictPlanner

from layout.environment_layout_engine import EnvironmentLayoutEngine

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver

from rendering.environment_renderer import EnvironmentRenderer
from rendering.rendering_effects import RenderingEffects

from navigation.camera_controller import CameraController
from navigation.gateway_crossing_monitor import GatewayCrossingMonitor
from navigation.environment_overview_resolver import EnvironmentOverviewResolver
from layout.city_packing_policy import CityPackingPolicy



class BaseExplorerApp(ShowBase):

    def __init__(self):

        self.layout_engine = None

        self.layout = None

        self.environment_renderer = None

        self.navigation_controller = None

        self.gateway_crossing_monitor = None

        self.rendering_effects = None

        self.application_destroyed = False

        super().__init__()

        try:

            self.configure_window()

            self.disableMouse()

            self.layout_engine = (
                self.create_layout_engine()
            )

            self.create_initial_environment()

            self.configure_camera()

            self.create_navigation_controller()

            self.create_gateway_crossing_monitor()

            self.create_rendering_effects()

            self.register_application_events()

            self.print_layout_information()

        except Exception:

            self.destroy()

            raise


    def configure_window(self):

        properties = WindowProperties()

        properties.setTitle(
            "3D File Explorer"
        )

        properties.setSize(
            1280,
            720
        )

        self.win.requestProperties(
            properties
        )

        self.setBackgroundColor(
            0.01,
            0.01,
            0.02,
            1.0
        )

        self.setFrameRateMeter(
            True
        )


    def create_layout_engine(self):

        city_properties = CityLayoutProperties(
            packing_policy=CityPackingPolicy.BALANCED
        )

        visual_resolver = FileVisualResolver(
            size_scaler=FileSizeScaler(),
            type_palette=FileTypePalette()
        )

        block_packer = CityBlockPacker(
            layout_properties=city_properties,
            file_visual_resolver=visual_resolver
        )

        city_engine = CityLayoutEngine(
            layout_properties=city_properties,
            block_packer=block_packer
        )

        district_planner = GatewayDistrictPlanner(
            layout_properties=GatewayLayoutProperties()
        )

        engine = EnvironmentLayoutEngine(
            city_layout_engine=city_engine,
            gateway_district_planner=district_planner
        )

        return engine


    def create_initial_environment(self):

        filesystem = SyntheticFilesystem()

        files = filesystem.create_files(
            150
        )

        gateways = filesystem.create_gateways(
            18
        )

        self.layout = self.layout_engine.create_layout(
            files=files,
            gateway_items=gateways
        )

        self.environment_renderer = EnvironmentRenderer(
            parent=self.render
        )

        self.environment_renderer.create(
            self.layout
        )


    def configure_camera(self):

        resolver = EnvironmentOverviewResolver()

        pose = resolver.resolve(
            self.layout
        )

        self.camera.setPos(
            *pose.position
        )

        self.camera.setHpr(
            *pose.orientation
        )


    def create_navigation_controller(self):

        self.navigation_controller = CameraController(
            app=self,
            movement_speed=20.0,
            boost_multiplier=3.0,
            mouse_sensitivity=0.15,
            ground_movement_speed=4.0,
            ground_boost_multiplier=2.0,
            eye_height=1.7
        )


    def create_gateway_crossing_monitor(self):

        self.gateway_crossing_monitor = GatewayCrossingMonitor(
            app=self,
            gateway_provider=self.get_directory_gateways,
            crossing_handler=self.handle_gateway_crossing
        )

        self.navigation_controller.set_reposition_handler(
            self.gateway_crossing_monitor.reset
        )


    def create_rendering_effects(self):

        self.rendering_effects = RenderingEffects(
            app=self,
            bloom_enabled=True,
            bloom_intensity=1.5,
            bloom_min_trigger=0.3,
            bloom_max_trigger=0.8,
            bloom_desaturation=0.0,
            bloom_size="medium"
        )


    def register_application_events(self):

        self.accept(
            "b",
            self.rendering_effects.toggle_bloom
        )


    def get_directory_gateways(self):

        renderer = self.environment_renderer

        if renderer is None:

            return ()

        if not renderer.is_materialised:

            return ()

        gateways = renderer.get_directory_gateways()

        return gateways


    def handle_gateway_crossing(
        self,
        event
    ):

        metadata = event.metadata

        intersection = event.intersection

        local_x, local_y, local_z = (
            intersection.position
        )

        world_x, world_y, world_z = (
            event.world_position
        )

        print()

        print("GATEWAY CROSSING")

        print("================")

        print(
            f"Name: {metadata.name}"
        )

        print(
            f"Type: {metadata.type_label}"
        )

        print(
            f"Destination: {metadata.destination_path}"
        )

        print(
            f"Direction: {intersection.direction.value}"
        )

        print(
            f"Local intersection: "
            f"({local_x:.3f}, "
            f"{local_y:.3f}, "
            f"{local_z:.3f})"
        )

        print(
            f"World intersection: "
            f"({world_x:.3f}, "
            f"{world_y:.3f}, "
            f"{world_z:.3f})"
        )

        print(
            f"Segment fraction: "
            f"{intersection.segment_fraction:.3f}"
        )

        print()


    def print_layout_information(self):

        print()

        print("3D FILE EXPLORER")

        print("================")

        print(
            f"Files: {self.layout.file_count}"
        )

        print(
            f"Blocks: {self.layout.block_count}"
        )

        print(
            f"Streets: {self.layout.city.street_count}"
        )

        print(
            f"Gateways: {self.layout.gateway_count}"
        )

        print(
            f"Width: {self.layout.width:.2f}"
        )

        print(
            f"Depth: {self.layout.depth:.2f}"
        )

        print(
            f"Environment centre: "
            f"{self.layout.bounds.centre}"
        )

        print(
            f"Navigation origin: "
            f"{self.layout.navigation_origin}"
        )

        print()


    def destroy(self):

        if self.application_destroyed:

            return

        self.application_destroyed = True

        try:

            self.destroy_application_resources()

        finally:

            super().destroy()


    def destroy_application_resources(self):

        self.ignore(
            "b"
        )

        if self.navigation_controller is not None:

            self.navigation_controller.set_reposition_handler(
                None
            )

        if self.gateway_crossing_monitor is not None:

            self.gateway_crossing_monitor.destroy()

            self.gateway_crossing_monitor = None

        if self.navigation_controller is not None:

            self.navigation_controller.destroy()

            self.navigation_controller = None

        if self.rendering_effects is not None:

            self.rendering_effects.destroy()

            self.rendering_effects = None

        if self.environment_renderer is not None:

            self.environment_renderer.destroy()

            self.environment_renderer = None

        self.layout = None

        self.layout_engine = None