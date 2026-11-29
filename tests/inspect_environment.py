import random

from datetime import datetime

from direct.showbase.ShowBase import ShowBase

from panda3d.core import WindowProperties

from layout.city_layout_properties import CityLayoutProperties
from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine

from layout.gateway_layout_properties import GatewayLayoutProperties
from layout.gateway_layout_item import GatewayLayoutItem
from layout.gateway_district_planner import GatewayDistrictPlanner

from layout.environment_layout_engine import EnvironmentLayoutEngine

from models.file_metadata import FileMetadata
from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver
from spatial.gateway_visual_properties import GatewayVisualProperties

from rendering.environment_renderer import EnvironmentRenderer
from rendering.rendering_effects import RenderingEffects

from navigation.camera_controller import CameraController

from navigation.gateway_crossing_monitor import (
    GatewayCrossingMonitor
)


class EnvironmentInspectionApp(ShowBase):

    def __init__(self):

        super().__init__()

        self.configure_window()

        self.disableMouse()

        self.layout_engine = self.create_layout_engine()

        files = self.create_test_files(
            150
        )

        gateways = self.create_test_gateways(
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

        self.configure_camera()

        self.navigation_controller = CameraController(
            app=self,
            movement_speed=20.0,
            boost_multiplier=3.0,
            mouse_sensitivity=0.15,
            ground_movement_speed=4.0,
            ground_boost_multiplier=2.0,
            eye_height=1.7
        )

        self.gateway_crossing_monitor = GatewayCrossingMonitor(
            app=self,
            gateway_provider=self.get_directory_gateways,
            crossing_handler=self.handle_gateway_crossing
        )

        self.navigation_controller.set_reposition_handler(
            self.gateway_crossing_monitor.reset
        )

        self.rendering_effects = RenderingEffects(
            app=self,
            bloom_enabled=True
        )

        self.accept(
            "b",
            self.rendering_effects.toggle_bloom
        )

        self.print_layout_information()


    def configure_window(self):

        properties = WindowProperties()

        properties.setTitle(
            "Environment Inspection"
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

        city_properties = CityLayoutProperties()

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


    def create_test_files(
        self,
        count
    ):

        generator = random.Random(
            42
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

        return files


    def create_test_gateways(
        self,
        count
    ):

        items = []

        parent = self.create_gateway_item(
            name="Projects",
            destination_path=r"C:\Projects",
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
                f"C:\\Projects\\Example\\{name}"
            )

            item = self.create_gateway_item(
                name=name,
                destination_path=destination_path,
                gateway_type=GatewayType.CHILD_DIRECTORY
            )

            items.append(
                item
            )

        drive = self.create_gateway_item(
            name="D:\\",
            destination_path="D:\\",
            gateway_type=GatewayType.DRIVE
        )

        items.append(
            drive
        )

        return items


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


    def configure_camera(self):

        centre_x, centre_y, _ = (
            self.layout.bounds.centre
        )

        extent = max(
            self.layout.width,
            self.layout.depth
        )

        self.camera.setPos(
            centre_x,
            centre_y - extent * 0.8,
            extent * 0.8
        )

        self.camera.lookAt(
            centre_x,
            centre_y,
            0.0
        )


    def print_layout_information(self):

        print()

        print("ENVIRONMENT INSPECTION")

        print("======================")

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

    
    def get_directory_gateways(self):

        gateways = (
            self.environment_renderer.get_directory_gateways()
        )

        return gateways

    
    def handle_gateway_crossing(
        self,
        event
    ):

        metadata = event.metadata

        intersection = event.intersection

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
            f"World position: "
            f"({world_x:.3f}, "
            f"{world_y:.3f}, "
            f"{world_z:.3f})"
        )

        print(
            f"Segment fraction: "
            f"{intersection.segment_fraction:.3f}"
        )

        print()


if __name__ == "__main__":

    app = EnvironmentInspectionApp()

    app.run()