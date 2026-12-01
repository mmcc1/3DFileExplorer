import argparse
import gc
import math

from datetime import datetime
from time import perf_counter

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import WindowProperties
from panda3d.core import ClockObject
from panda3d.core import TextNode

from base_explorer_app import BaseExplorerApp

from inspect_environment_performance import (
    ProcessMemoryMonitor
)

from layout.file_placement import FilePlacement

from models.file_metadata import FileMetadata

from rendering.batched_file_monoliths import (
    BatchedFileMonoliths
)

from rendering.file_metadata_surface import (
    FileMetadataSurface
)

from rendering.ground_grid import GroundGrid
from rendering.rendering_effects import RenderingEffects

from spatial.file_visual_properties import (
    FileVisualProperties
)


class FileMetadataSurfaceInspectionApp(
    BaseExplorerApp
):

    DEFAULT_SURFACE_OFFSET = 0.005

    MINIMUM_SURFACE_OFFSET = 0.0001

    MAXIMUM_SURFACE_OFFSET = 0.05

    OFFSET_MULTIPLIER = 2.0

    MAXIMUM_SAFE_FILES = 100


    FILE_DEFINITIONS = (

        (
            "application.py",
            (0.0, 0.85, 1.0, 1.0)
        ),

        (
            "Annual Financial Report.pdf",
            (1.0, 0.2, 0.2, 1.0)
        ),

        (
            "database_backup.sql",
            (0.8, 0.3, 1.0, 1.0)
        ),

        (
            "landscape.jpg",
            (0.2, 1.0, 0.4, 1.0)
        ),

        (
            "configuration.json",
            (1.0, 0.75, 0.1, 1.0)
        ),

        (
            "documentation.txt",
            (0.8, 0.8, 0.8, 1.0)
        ),

        (
            "An exceptionally long filename intended "
            "to exercise the metadata text fitting "
            "and truncation behaviour.docx",
            (0.2, 0.5, 1.0, 1.0)
        ),

        (
            "Résumé – décembre 2026.pdf",
            (1.0, 0.3, 0.3, 1.0)
        ),

        (
            "München – Projektübersicht.xlsx",
            (0.1, 1.0, 0.5, 1.0)
        ),

        (
            "README",
            (0.7, 0.7, 0.7, 1.0)
        ),

        (
            "archive.zip",
            (1.0, 0.5, 0.0, 1.0)
        ),

        (
            "video_recording.mp4",
            (1.0, 0.1, 0.8, 1.0)
        )
    )


    def __init__(
        self,
        arguments
    ):

        self.arguments = arguments

        self.inspection_node = None

        self.ground_grid = None

        self.file_batch = None

        self.metadata_node = None

        self.placements = ()

        self.metadata_surfaces = []

        self.surface_offset = (
            arguments.surface_offset
        )

        self.status_text = None

        self.status_task_name = (
            "file_metadata_surface_inspection_status"
        )

        self.last_status_update = None

        self.construction_duration = 0.0

        self.metadata_creation_duration = 0.0

        self.metadata_destruction_duration = 0.0

        self.destruction_duration = 0.0

        self.memory_monitor = ProcessMemoryMonitor()

        self.memory_before_construction = None

        self.memory_after_construction = None

        super().__init__()

        try:

            self.create_status_display()

            self.taskMgr.add(

                self.update_status_display,

                self.status_task_name,

                sort=50
            )

        except Exception:

            self.destroy()

            raise


    def configure_window(self):

        super().configure_window()

        properties = WindowProperties()

        properties.setTitle(
            "3D File Explorer - "
            "File Metadata Surface Inspection"
        )

        self.win.requestProperties(
            properties
        )


    def create_initial_environment(self):

        self.memory_before_construction = (
            self.memory_monitor.capture()
        )

        started = perf_counter()

        self.inspection_node = self.render.attachNewNode(
            "file_metadata_surface_inspection"
        )

        try:

            self.placements = (
                self.create_file_placements()
            )

            self.create_ground_grid()

            self.create_file_batch()

            self.metadata_node = (
                self.inspection_node.attachNewNode(
                    "inspection_metadata_surfaces"
                )
            )

            if not self.arguments.no_metadata:

                self.materialise_metadata()

        except Exception:

            self.destroy_inspection_environment()

            raise

        self.construction_duration = (

            perf_counter()

            - started
        )

        self.memory_after_construction = (
            self.memory_monitor.capture()
        )


    def create_file_placements(self):

        placements = []

        columns = 6

        rows = math.ceil(

            self.arguments.files

            / columns
        )

        spacing = 9.0

        for index in range(
            self.arguments.files
        ):

            column = (
                index % columns
            )

            row = (
                index // columns
            )

            definition_index = (

                index

                % len(self.FILE_DEFINITIONS)
            )

            name, colour = self.FILE_DEFINITIONS[
                definition_index
            ]

            width = (

                1.5

                + (index % 5) * 0.6
            )

            depth = width

            height = (
                width * 2.0
            )

            size_bytes = (

                1024

                * (index + 1) ** 3
            )

            metadata = FileMetadata(

                name=name,

                size_bytes=size_bytes,

                created_at=datetime(
                    2025, 6, 15, 10, 30
                ),

                modified_at=datetime(
                    2026, 12, 1, 9, 45
                )
            )

            visual_properties = FileVisualProperties(

                width=width,

                depth=depth,

                height=height,

                colour=colour
            )

            x = (

                column

                - (columns - 1) / 2.0

            ) * spacing

            y = (

                row

                - (rows - 1) / 2.0

            ) * spacing

            placement = FilePlacement(

                metadata=metadata,

                visual_properties=visual_properties,

                position=(x, y, 0.0)
            )

            placements.append(
                placement
            )

        return tuple(
            placements
        )


    def create_ground_grid(self):

        rows = math.ceil(

            self.arguments.files

            / 6
        )

        width = 80.0

        depth = max(

            60.0,

            rows * 9.0 + 30.0
        )

        self.ground_grid = GroundGrid(

            parent=self.inspection_node,

            width=width,

            depth=depth,

            spacing=1.0,

            major_interval=5
        )


    def create_file_batch(self):

        self.file_batch = BatchedFileMonoliths(

            parent=self.inspection_node,

            placements=self.placements,

            surface_brightness=0.08,

            edge_thickness=2.0
        )


    def configure_camera(self):

        self.camera.setPos(

            -5.0,

            -32.0,

            12.0
        )

        self.camera.lookAt(

            0.0,

            0.0,

            3.0
        )


    def create_gateway_crossing_monitor(self):

        self.gateway_crossing_monitor = None


    def create_rendering_effects(self):

        self.rendering_effects = RenderingEffects(

            app=self,

            bloom_enabled=not self.arguments.no_bloom,

            bloom_intensity=1.5,

            bloom_min_trigger=0.3,

            bloom_max_trigger=0.8,

            bloom_desaturation=0.0,

            bloom_size="medium"
        )


    def register_application_events(self):

        super().register_application_events()

        self.accept(
            "1",
            self.materialise_metadata
        )

        self.accept(
            "2",
            self.destroy_metadata
        )

        self.accept(
            "3",
            self.hide_metadata
        )

        self.accept(
            "4",
            self.show_metadata
        )

        self.accept(
            "5",
            self.decrease_surface_offset
        )

        self.accept(
            "6",
            self.increase_surface_offset
        )

        self.accept(
            "7",
            self.reset_surface_offset
        )

        self.accept(
            "8",
            self.print_runtime_information
        )


    @property
    def materialised_metadata_count(self):

        count = sum(

            1

            for surface in self.metadata_surfaces

            if surface.is_materialised
        )

        return count


    @property
    def visible_metadata_count(self):

        count = sum(

            1

            for surface in self.metadata_surfaces

            if surface.is_visible
        )

        return count


    @property
    def metadata_geometry_count(self):

        count = sum(

            surface.geometry_node_count

            for surface in self.metadata_surfaces
        )

        return count


    @property
    def metadata_texture_count(self):

        count = sum(

            surface.texture_count

            for surface in self.metadata_surfaces
        )

        return count


    @property
    def metadata_vertex_count(self):

        count = sum(

            surface.vertex_count

            for surface in self.metadata_surfaces
        )

        return count


    @property
    def metadata_triangle_count(self):

        count = sum(

            surface.triangle_count

            for surface in self.metadata_surfaces
        )

        return count


    def materialise_metadata(self):

        if (

            self.materialised_metadata_count

            == len(self.placements)
        ):

            self.show_metadata()

            return

        if (

            len(self.placements) > self.MAXIMUM_SAFE_FILES

            and not self.arguments.allow_large
        ):

            print(
                "Metadata materialisation refused. "
                "Use --allow-large for more than 100 files."
            )

            return

        self.destroy_metadata()

        started = perf_counter()

        try:

            for placement in self.placements:

                surface = FileMetadataSurface(

                    parent=self.metadata_node,

                    placement=placement,

                    surface_brightness=0.08,

                    text_brightness=0.7,

                    surface_offset=self.surface_offset
                )

                self.metadata_surfaces.append(
                    surface
                )

        except Exception:

            self.destroy_metadata()

            raise

        self.metadata_creation_duration = (

            perf_counter()

            - started
        )

        print()

        print(
            f"Materialised metadata surfaces: "
            f"{self.materialised_metadata_count:,}"
        )

        print(
            f"Metadata creation duration: "
            f"{self.metadata_creation_duration:.6f} seconds"
        )

        self.refresh_status_display()


    def destroy_metadata(self):

        started = perf_counter()

        first_error = None

        remaining_surfaces = []

        for surface in self.metadata_surfaces:

            try:

                surface.destroy()

            except Exception as error:

                remaining_surfaces.append(
                    surface
                )

                if first_error is None:

                    first_error = error

        self.metadata_surfaces = (
            remaining_surfaces
        )

        self.metadata_destruction_duration = (

            perf_counter()

            - started
        )

        self.refresh_status_display()

        if first_error is not None:

            raise first_error


    def hide_metadata(self):

        for surface in self.metadata_surfaces:

            surface.hide()

        self.refresh_status_display()


    def show_metadata(self):

        for surface in self.metadata_surfaces:

            surface.show()

        self.refresh_status_display()


    def decrease_surface_offset(self):

        offset = max(

            self.MINIMUM_SURFACE_OFFSET,

            self.surface_offset / self.OFFSET_MULTIPLIER
        )

        self.set_surface_offset(
            offset
        )


    def increase_surface_offset(self):

        offset = min(

            self.MAXIMUM_SURFACE_OFFSET,

            self.surface_offset * self.OFFSET_MULTIPLIER
        )

        self.set_surface_offset(
            offset
        )


    def reset_surface_offset(self):

        self.set_surface_offset(
            self.DEFAULT_SURFACE_OFFSET
        )


    def set_surface_offset(
        self,
        offset
    ):

        if offset == self.surface_offset:

            return

        was_materialised = (
            self.materialised_metadata_count > 0
        )

        was_visible = (
            self.visible_metadata_count > 0
        )

        if was_materialised:

            self.destroy_metadata()

        self.surface_offset = offset

        if was_materialised:

            self.materialise_metadata()

            if not was_visible:

                self.hide_metadata()

        print()

        print(
            f"Metadata surface offset: "
            f"{self.surface_offset:.6f}"
        )

        self.refresh_status_display()


    def create_status_display(self):

        self.status_text = OnscreenText(

            parent=self.aspect2d,

            text="",

            pos=(-1.25, 0.90),

            scale=0.045,

            fg=(0.3, 0.9, 1.0, 1.0),

            shadow=(0.0, 0.0, 0.0, 1.0),

            align=TextNode.ALeft,

            mayChange=True
        )

        self.refresh_status_display()


    def update_status_display(
        self,
        task
    ):

        if self.application_destroyed:

            return task.done

        current_time = perf_counter()

        if self.last_status_update is not None:

            elapsed = (

                current_time

                - self.last_status_update
            )

            if elapsed < 0.25:

                return task.cont

        self.last_status_update = current_time

        self.refresh_status_display()

        return task.cont


    def refresh_status_display(self):

        if self.status_text is None:

            return

        clock = ClockObject.getGlobalClock()

        fps = clock.getAverageFrameRate()

        text = (

            f"Files: {len(self.placements):,}\n"

            f"Metadata resident: "
            f"{self.materialised_metadata_count:,}\n"

            f"Metadata visible: "
            f"{self.visible_metadata_count:,}\n"

            f"Metadata textures: "
            f"{self.metadata_texture_count:,}\n"

            f"Surface offset: "
            f"{self.surface_offset:.6f}\n"

            f"FPS: {fps:.1f}"
        )

        self.status_text.setText(
            text
        )


    def print_layout_information(self):

        print()

        print("FILE METADATA SURFACE INSPECTION")

        print("================================")

        print()

        print("CONTROLS")

        print("--------")

        print("1 - Materialise all metadata surfaces")

        print("2 - Destroy all metadata surfaces")

        print("3 - Hide metadata surfaces")

        print("4 - Show metadata surfaces")

        print("5 - Decrease surface offset")

        print("6 - Increase surface offset")

        print("7 - Reset surface offset")

        print("8 - Print runtime information")

        print("B - Toggle bloom")

        print()

        print(
            f"Environment construction: "
            f"{self.construction_duration:.6f} seconds"
        )

        self.print_geometry_information()

        self.memory_monitor.print_snapshot(

            "MEMORY BEFORE CONSTRUCTION",

            self.memory_before_construction
        )

        self.memory_monitor.print_snapshot(

            "MEMORY AFTER CONSTRUCTION",

            self.memory_after_construction
        )


    def print_geometry_information(self):

        batch = self.file_batch

        materialised_count = (
            self.materialised_metadata_count
        )

        actual_batch_geometry_count = (
            batch.node.findAllMatches(
                "**/+GeomNode"
            ).getNumPaths()
        )

        actual_metadata_geometry_count = (
            self.metadata_node.findAllMatches(
                "**/+GeomNode"
            ).getNumPaths()
        )

        expected_metadata_geometry_count = (
            materialised_count * 2
        )

        expected_metadata_texture_count = (
            materialised_count * 2
        )

        expected_metadata_vertex_count = (
            materialised_count * 20
        )

        expected_metadata_triangle_count = (
            materialised_count * 10
        )

        print()

        print("GEOMETRY INFORMATION")

        print("====================")

        print(
            f"Batched files: "
            f"{batch.file_count:,}"
        )

        print(
            f"Batched surface vertices: "
            f"{batch.surface_vertex_count:,}"
        )

        print(
            f"Batched edge vertices: "
            f"{batch.edge_vertex_count:,}"
        )

        print(
            f"Batched triangles: "
            f"{batch.triangle_count:,}"
        )

        print(
            f"Batched edges: "
            f"{batch.edge_count:,}"
        )

        print(
            f"Batched geometry nodes: "
            f"{actual_batch_geometry_count:,}"
        )

        print(
            f"Batched geometry unchanged: "
            f"{actual_batch_geometry_count == 2}"
        )

        print()

        print(
            f"Metadata geometry nodes: "
            f"{actual_metadata_geometry_count:,}"
        )

        print(
            f"Metadata geometry count agrees: "
            f"{actual_metadata_geometry_count == expected_metadata_geometry_count}"
        )

        print(
            f"Metadata component geometry count agrees: "
            f"{self.metadata_geometry_count == actual_metadata_geometry_count}"
        )

        print(
            f"Metadata textures: "
            f"{self.metadata_texture_count:,}"
        )

        print(
            f"Metadata texture count agrees: "
            f"{self.metadata_texture_count == expected_metadata_texture_count}"
        )

        print(
            f"Metadata vertices: "
            f"{self.metadata_vertex_count:,}"
        )

        print(
            f"Metadata vertex count agrees: "
            f"{self.metadata_vertex_count == expected_metadata_vertex_count}"
        )

        print(
            f"Metadata triangles: "
            f"{self.metadata_triangle_count:,}"
        )

        print(
            f"Metadata triangle count agrees: "
            f"{self.metadata_triangle_count == expected_metadata_triangle_count}"
        )


    def print_runtime_information(self):

        print()

        print("FILE METADATA RUNTIME INFORMATION")

        print("=================================")

        print(
            f"Logical files: "
            f"{len(self.placements):,}"
        )

        print(
            f"Materialised metadata surfaces: "
            f"{self.materialised_metadata_count:,}"
        )

        print(
            f"Visible metadata surfaces: "
            f"{self.visible_metadata_count:,}"
        )

        print(
            f"Surface offset: "
            f"{self.surface_offset:.6f}"
        )

        print(
            f"Metadata creation duration: "
            f"{self.metadata_creation_duration:.6f} seconds"
        )

        print(
            f"Metadata destruction duration: "
            f"{self.metadata_destruction_duration:.6f} seconds"
        )

        position = self.camera.getPos(
            self.inspection_node
        )

        print(
            f"Camera position: "
            f"({position[0]:.2f}, "
            f"{position[1]:.2f}, "
            f"{position[2]:.2f})"
        )

        clock = ClockObject.getGlobalClock()

        print(
            f"Average FPS: "
            f"{clock.getAverageFrameRate():.2f}"
        )

        self.print_geometry_information()

        snapshot = self.memory_monitor.capture()

        self.memory_monitor.print_snapshot(

            "CURRENT PROCESS MEMORY",

            snapshot
        )


    def destroy_application_resources(self):

        self.taskMgr.remove(
            self.status_task_name
        )

        for event in (

            "1",

            "2",

            "3",

            "4",

            "5",

            "6",

            "7",

            "8"
        ):

            self.ignore(
                event
            )

        started = perf_counter()

        try:

            if self.status_text is not None:

                self.status_text.destroy()

                self.status_text = None

            self.destroy_inspection_environment()

        finally:

            super().destroy_application_resources()

            self.destruction_duration = (

                perf_counter()

                - started
            )

            gc.collect()

            print()

            print("INSPECTION ENVIRONMENT CLEANUP")

            print("==============================")

            print(
                f"Destruction duration: "
                f"{self.destruction_duration:.6f} seconds"
            )

            snapshot = self.memory_monitor.capture()

            self.memory_monitor.print_snapshot(

                "MEMORY AFTER INSPECTION CLEANUP",

                snapshot
            )


    def destroy_inspection_environment(self):

        first_error = None

        surfaces = tuple(
            self.metadata_surfaces
        )

        batch = self.file_batch

        operations = [

            self.destroy_metadata
        ]

        if batch is not None:

            operations.append(
                batch.destroy
            )

        if self.ground_grid is not None:

            operations.append(
                self.ground_grid.destroy
            )

        for operation in operations:

            try:

                operation()

            except Exception as error:

                if first_error is None:

                    first_error = error

        metadata_released = all(

            not surface.is_materialised

            and surface.node is None

            and surface.vertical_texture is None

            and surface.top_texture is None

            for surface in surfaces
        )

        batch_released = (

            batch is None

            or (

                not batch.is_materialised

                and batch.node is None

                and batch.surface_node is None

                and batch.edge_node is None
            )
        )

        if self.inspection_node is not None:

            self.inspection_node.removeNode()

        self.inspection_node = None

        self.metadata_node = None

        self.ground_grid = None

        self.file_batch = None

        self.metadata_surfaces.clear()

        self.placements = ()

        print()

        print(
            f"Metadata resources released: "
            f"{metadata_released}"
        )

        print(
            f"Batched file resources released: "
            f"{batch_released}"
        )

        if first_error is not None:

            raise first_error


def parse_arguments():

    parser = argparse.ArgumentParser(

        description=(
            "Inspect independently materialised "
            "file metadata surfaces over batched geometry."
        )
    )

    parser.add_argument(

        "--files",

        type=int,

        default=24
    )

    parser.add_argument(

        "--surface-offset",

        type=float,

        default=(
            FileMetadataSurfaceInspectionApp.DEFAULT_SURFACE_OFFSET
        )
    )

    parser.add_argument(

        "--no-metadata",

        action="store_true"
    )

    parser.add_argument(

        "--no-bloom",

        action="store_true"
    )

    parser.add_argument(

        "--allow-large",

        action="store_true"
    )

    arguments = parser.parse_args()

    if arguments.files <= 0:

        parser.error(
            "File count must be positive."
        )

    if (

        not math.isfinite(arguments.surface_offset)

        or arguments.surface_offset
        < FileMetadataSurfaceInspectionApp.MINIMUM_SURFACE_OFFSET

        or arguments.surface_offset
        > FileMetadataSurfaceInspectionApp.MAXIMUM_SURFACE_OFFSET
    ):

        parser.error(
            "Surface offset must be finite and "
            "between 0.0001 and 0.05."
        )

    if (

        arguments.files
        > FileMetadataSurfaceInspectionApp.MAXIMUM_SAFE_FILES

        and not arguments.no_metadata

        and not arguments.allow_large
    ):

        parser.error(
            "Metadata materialisation with more than "
            "100 files requires --allow-large."
        )

    return arguments


def main():

    arguments = parse_arguments()

    app = FileMetadataSurfaceInspectionApp(
        arguments=arguments
    )

    try:

        app.run()

    finally:

        app.destroy()

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )