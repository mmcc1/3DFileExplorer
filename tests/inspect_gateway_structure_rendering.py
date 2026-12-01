from panda3d.core import WindowProperties

from base_explorer_app import BaseExplorerApp

from layout.environment_bounds import EnvironmentBounds
from layout.gateway_district import GatewayDistrict
from layout.gateway_placement import GatewayPlacement

from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.ground_grid import GroundGrid

from rendering.gateway_structure_renderer import (
    GatewayStructureRenderer
)

from profiling.profiled_directory_gateway import (
    ProfiledDirectoryGateway
)

from profiling.gateway_profiling_configuration import (
    GatewayProfilingConfiguration
)

from profiling.gateway_component_timings import (
    GatewayComponentTimings
)


class GatewayStructureInspectionApp(BaseExplorerApp):

    def __init__(self):

        self.inspection_node = None

        self.ground_grid = None

        self.gateway_district = None

        self.individual_gateway_node = None

        self.individual_gateways = []

        self.gateway_structure_renderer = None

        self.rendering_mode = None

        self.selected_batch_index = None

        self.gateway_configuration = (
            GatewayProfilingConfiguration.from_mode(
                "structure-only"
            )
        )

        self.gateway_component_timings = (
            GatewayComponentTimings()
        )

        super().__init__()


    def configure_window(self):

        super().configure_window()

        self.update_window_title()


    def update_window_title(self):

        mode = self.rendering_mode

        if mode is None:

            mode = "Initialising"

        title = (
            "3D File Explorer - "
            "Gateway Structure Inspection - "
            f"{mode}"
        )

        properties = WindowProperties()

        properties.setTitle(
            title
        )

        self.win.requestProperties(
            properties
        )


    def create_initial_environment(self):

        self.inspection_node = self.render.attachNewNode(
            "gateway_structure_inspection"
        )

        self.gateway_district = (
            self.create_gateway_district()
        )

        self.create_ground_grid()

        self.create_individual_gateways()

        self.create_batched_gateways()

        self.show_individual_gateways()


    def create_ground_grid(self):

        self.ground_grid = GroundGrid(
            parent=self.inspection_node,
            width=100.0,
            depth=140.0,
            spacing=1.0,
            major_interval=5
        )


    def create_gateway_district(self):

        placements = []

        row_definitions = (
            self.create_row_definitions()
        )

        for row_index, definitions in enumerate(
            row_definitions
        ):

            y = 48.0 - row_index * 16.0

            for column_index, definition in enumerate(
                definitions
            ):

                x = -30.0 + column_index * 20.0

                placement = self.create_placement(
                    row_index=row_index,
                    column_index=column_index,
                    position=(x, y, 0.0),
                    definition=definition
                )

                placements.append(
                    placement
                )

        bounds = EnvironmentBounds(
            minimum_x=-50.0,
            maximum_x=50.0,
            minimum_y=-70.0,
            maximum_y=70.0
        )

        district = GatewayDistrict(
            placements=tuple(placements),
            bounds=bounds,
            corridor_bounds=bounds,
            connecting_street_bounds=bounds,
            row_count=len(row_definitions)
        )

        return district


    def create_row_definitions(self):

        rows = (

            # Gateway types.

            (
                {
                    "gateway_type":
                        GatewayType.CHILD_DIRECTORY
                },
                {
                    "gateway_type":
                        GatewayType.PARENT_DIRECTORY
                },
                {
                    "gateway_type":
                        GatewayType.DRIVE
                },
                {
                    "gateway_type":
                        GatewayType.DRIVE_HUB
                }
            ),

            # Cardinal headings.

            (
                {"heading": 0.0},
                {"heading": 90.0},
                {"heading": 180.0},
                {"heading": 270.0}
            ),

            # Non-cardinal headings.

            (
                {"heading": 15.0},
                {"heading": 35.0},
                {"heading": 55.0},
                {"heading": 75.0}
            ),

            # Structural dimensions.

            (
                {
                    "width": 4.0,
                    "height": 4.5,
                    "depth": 0.5,
                    "pillar_width": 0.4,
                    "header_height": 0.8
                },
                {
                    "width": 6.0,
                    "height": 6.5,
                    "depth": 0.8,
                    "pillar_width": 0.6,
                    "header_height": 1.3
                },
                {
                    "width": 8.0,
                    "height": 8.5,
                    "depth": 1.2,
                    "pillar_width": 0.9,
                    "header_height": 1.6
                },
                {
                    "width": 10.0,
                    "height": 10.5,
                    "depth": 1.6,
                    "pillar_width": 1.2,
                    "header_height": 2.0
                }
            ),

            # Surface brightness.

            (
                {"surface_brightness": 0.04},
                {"surface_brightness": 0.08},
                {"surface_brightness": 0.20},
                {"surface_brightness": 0.40}
            ),

            # Edge thickness.

            (
                {"edge_thickness": 1.0},
                {"edge_thickness": 2.0},
                {"edge_thickness": 3.0},
                {"edge_thickness": 4.0}
            ),

            # Combined variations.

            (
                {
                    "gateway_type":
                        GatewayType.PARENT_DIRECTORY,
                    "heading": -30.0,
                    "width": 5.0,
                    "height": 5.5,
                    "surface_brightness": 0.12,
                    "edge_thickness": 1.0
                },
                {
                    "gateway_type":
                        GatewayType.CHILD_DIRECTORY,
                    "heading": 25.0,
                    "width": 7.0,
                    "height": 7.5,
                    "surface_brightness": 0.20,
                    "edge_thickness": 2.0
                },
                {
                    "gateway_type":
                        GatewayType.DRIVE,
                    "heading": 50.0,
                    "width": 8.0,
                    "height": 8.5,
                    "depth": 1.2,
                    "surface_brightness": 0.30,
                    "edge_thickness": 3.0
                },
                {
                    "gateway_type":
                        GatewayType.DRIVE_HUB,
                    "heading": 125.0,
                    "width": 9.0,
                    "height": 9.5,
                    "depth": 1.5,
                    "surface_brightness": 0.40,
                    "edge_thickness": 4.0
                }
            )
        )

        return rows


    def create_placement(
        self,
        row_index,
        column_index,
        position,
        definition
    ):

        properties = dict(
            definition
        )

        heading = properties.pop(
            "heading",
            0.0
        )

        gateway_type = properties.pop(
            "gateway_type",
            GatewayType.CHILD_DIRECTORY
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=gateway_type,
            **properties
        )

        metadata = self.create_gateway_metadata(
            row_index=row_index,
            column_index=column_index,
            gateway_type=gateway_type
        )

        x, y, _ = position

        reserved_bounds = EnvironmentBounds(
            minimum_x=x - 7.0,
            maximum_x=x + 7.0,
            minimum_y=y - 7.0,
            maximum_y=y + 7.0
        )

        placement = GatewayPlacement(
            metadata=metadata,
            visual_properties=visual_properties,
            position=position,
            heading=heading,
            reserved_bounds=reserved_bounds
        )

        return placement


    def create_gateway_metadata(
        self,
        row_index,
        column_index,
        gateway_type
    ):

        name = (
            f"Gateway_{row_index + 1}_"
            f"{column_index + 1}"
        )

        if gateway_type == GatewayType.DRIVE_HUB:

            destination_path = None

        elif gateway_type == GatewayType.DRIVE:

            destination_path = "D:\\"

        elif gateway_type == GatewayType.PARENT_DIRECTORY:

            destination_path = "C:\\Inspection"

        else:

            destination_path = (
                f"C:\\Inspection\\{name}"
            )

        metadata = GatewayMetadata(
            name=name,
            destination_path=destination_path,
            gateway_type=gateway_type
        )

        return metadata


    def create_individual_gateways(self):

        self.individual_gateway_node = (
            self.inspection_node.attachNewNode(
                "individual_gateway_structures"
            )
        )

        self.individual_gateway_node.hide()

        for placement in self.gateway_district.placements:

            gateway = ProfiledDirectoryGateway(
                parent=self.individual_gateway_node,
                position=placement.position,
                visual_properties=placement.visual_properties,
                heading=placement.heading,
                metadata=placement.metadata,
                profiling_configuration=(
                    self.gateway_configuration
                ),
                component_timings=(
                    self.gateway_component_timings
                )
            )

            self.individual_gateways.append(
                gateway
            )


    def create_batched_gateways(self):

        self.gateway_structure_renderer = (
            GatewayStructureRenderer(
                parent=self.inspection_node,
                gateway_district=self.gateway_district
            )
        )

        self.gateway_structure_renderer.hide()


    def configure_camera(self):

        self.camera.setPos(
            0.0,
            -110.0,
            85.0
        )

        self.camera.lookAt(
            0.0,
            0.0,
            0.0
        )


    def create_gateway_crossing_monitor(self):

        # The inspection environment contains synthetic
        # gateways with no navigable filesystem destinations.

        self.gateway_crossing_monitor = None


    def register_application_events(self):

        super().register_application_events()

        self.accept(
            "1",
            self.show_individual_gateways
        )

        self.accept(
            "2",
            self.show_batched_gateways
        )

        self.accept(
            "3",
            self.toggle_rendering_mode
        )

        self.accept(
            "4",
            self.cycle_visible_batch
        )

        self.accept(
            "5",
            self.restore_batch_visibility
        )

        self.accept(
            "6",
            self.print_rendering_information
        )


    def show_individual_gateways(self):

        self.gateway_structure_renderer.hide()

        self.individual_gateway_node.show()

        self.rendering_mode = "Individual"

        self.update_window_title()

        print(
            "Rendering mode: Individual"
        )


    def show_batched_gateways(self):

        self.individual_gateway_node.hide()

        self.gateway_structure_renderer.show()

        self.rendering_mode = "Batched"

        self.update_window_title()

        print(
            "Rendering mode: Batched"
        )


    def toggle_rendering_mode(self):

        if self.rendering_mode == "Individual":

            self.show_batched_gateways()

        else:

            self.show_individual_gateways()


    def cycle_visible_batch(self):

        renderer = self.gateway_structure_renderer

        batch_keys = renderer.get_batch_keys()

        if not batch_keys:

            return

        if self.selected_batch_index is None:

            self.selected_batch_index = 0

        else:

            self.selected_batch_index = (

                self.selected_batch_index + 1

            ) % len(batch_keys)

        selected_key = batch_keys[
            self.selected_batch_index
        ]

        for batch_key in batch_keys:

            batch = renderer.get_batch(
                batch_key
            )

            if batch_key == selected_key:

                batch.show()

            else:

                batch.hide()

        self.show_batched_gateways()

        selected_batch = renderer.get_batch(
            selected_key
        )

        print()

        print(
            f"Selected batch: "
            f"{self.selected_batch_index + 1}"
            f"/{len(batch_keys)}"
        )

        print(
            f"Row position: {selected_key[0]:.2f}"
        )

        print(
            f"Edge thickness: {selected_key[1]:.2f}"
        )

        print(
            f"Gateways: {selected_batch.gateway_count}"
        )


    def restore_batch_visibility(self):

        renderer = self.gateway_structure_renderer

        for batch in renderer.get_batches():

            batch.show()

        self.selected_batch_index = None

        self.show_batched_gateways()

        print(
            "All gateway batches restored."
        )


    def print_layout_information(self):

        print()

        print("GATEWAY STRUCTURE INSPECTION")

        print("============================")

        print()

        print("CONTROLS")

        print("--------")

        print("1 - Individual gateway structures")

        print("2 - Batched gateway structures")

        print("3 - Toggle rendering mode")

        print("4 - Cycle individual batches")

        print("5 - Restore all batches")

        print("6 - Print rendering statistics")

        print("B - Toggle bloom")

        print()

        print("INSPECTION ROWS")

        print("---------------")

        print("1 - Gateway types")

        print("2 - Cardinal headings")

        print("3 - Non-cardinal headings")

        print("4 - Structural dimensions")

        print("5 - Surface brightness")

        print("6 - Edge thickness")

        print("7 - Combined variations")

        self.print_rendering_information()


    def print_rendering_information(self):

        renderer = self.gateway_structure_renderer

        individual_geometry = (
            self.individual_gateway_node.findAllMatches(
                "**/+GeomNode"
            )
        )

        batched_geometry = (
            renderer.node.findAllMatches(
                "**/+GeomNode"
            )
        )

        individual_count = (
            individual_geometry.getNumPaths()
        )

        batched_count = (
            batched_geometry.getNumPaths()
        )

        eliminated_count = (

            individual_count

            - batched_count
        )

        reduction_percentage = 0.0

        if individual_count > 0:

            reduction_percentage = (

                eliminated_count

                / individual_count

                * 100.0
            )

        print()

        print("GATEWAY RENDERING INFORMATION")

        print("=============================")

        print(
            f"Rendering mode: {self.rendering_mode}"
        )

        print(
            f"Logical gateways: "
            f"{self.gateway_district.gateway_count}"
        )

        print(
            f"Individual gateways: "
            f"{len(self.individual_gateways)}"
        )

        print(
            f"Materialised batched gateways: "
            f"{renderer.materialised_gateway_count}"
        )

        print(
            f"Spatial batches: "
            f"{renderer.batch_count}"
        )

        print(
            f"Visible batches: "
            f"{renderer.visible_batch_count}"
        )

        print(
            f"Visible batched gateways: "
            f"{renderer.visible_gateway_count}"
        )

        print()

        print(
            f"Individual geometry nodes: "
            f"{individual_count}"
        )

        print(
            f"Batched geometry nodes: "
            f"{batched_count}"
        )

        print(
            f"Reported batched geometry nodes: "
            f"{renderer.geometry_node_count}"
        )

        print(
            f"Geometry counts agree: "
            f"{batched_count == renderer.geometry_node_count}"
        )

        print(
            f"Eliminated geometry nodes: "
            f"{eliminated_count}"
        )

        print(
            f"Geometry node reduction: "
            f"{reduction_percentage:.2f}%"
        )

        print()

        print(
            f"Batched surface vertices: "
            f"{renderer.surface_vertex_count}"
        )

        print(
            f"Batched edge vertices: "
            f"{renderer.edge_vertex_count}"
        )

        print(
            f"Batched surface triangles: "
            f"{renderer.triangle_count}"
        )

        print(
            f"Batched edge segments: "
            f"{renderer.edge_count}"
        )

        print()


    def destroy_application_resources(self):

        for event in (
            "1",
            "2",
            "3",
            "4",
            "5",
            "6"
        ):

            self.ignore(
                event
            )

        try:

            super().destroy_application_resources()

        finally:

            self.destroy_inspection_environment()


    def destroy_inspection_environment(self):

        try:

            if self.gateway_structure_renderer is not None:

                self.gateway_structure_renderer.destroy()

        finally:

            self.gateway_structure_renderer = None

            try:

                self.destroy_individual_gateways()

            finally:

                try:

                    if self.ground_grid is not None:

                        self.ground_grid.destroy()

                finally:

                    self.ground_grid = None

                    if self.inspection_node is not None:

                        self.inspection_node.removeNode()

                    self.inspection_node = None

                    self.gateway_district = None

                    self.selected_batch_index = None

                    self.rendering_mode = None


    def destroy_individual_gateways(self):

        first_error = None

        try:

            for gateway in self.individual_gateways:

                try:

                    gateway.destroy()

                except Exception as error:

                    if first_error is None:

                        first_error = error

        finally:

            self.individual_gateways.clear()

            if self.individual_gateway_node is not None:

                self.individual_gateway_node.removeNode()

            self.individual_gateway_node = None

        if first_error is not None:

            raise first_error


def main():

    app = GatewayStructureInspectionApp()

    try:

        app.run()

    finally:

        app.destroy()

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )