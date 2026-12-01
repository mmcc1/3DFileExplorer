import argparse

from pathlib import Path

from time import perf_counter

from panda3d.core import WindowProperties

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from rendering.environment_renderer import EnvironmentRenderer

from rendering.file_rendering_mode import FileRenderingMode

from inspect_directory_environment import (
    DirectoryEnvironmentInspectionApp
)


class BatchedDirectoryEnvironmentInspectionApp(
    DirectoryEnvironmentInspectionApp
):

    def configure_window(self):

        super().configure_window()

        properties = WindowProperties()

        properties.setTitle(
            f"3D File Explorer - Batched Rendering - "
            f"{self.snapshot.directory_path}"
        )

        self.win.requestProperties(
            properties
        )


    def create_initial_environment(self):

        builder = DirectoryEnvironmentBuilder(
            layout_engine=self.layout_engine
        )

        layout_start = perf_counter()

        self.layout = builder.build(
            self.snapshot
        )

        self.layout_duration = (

            perf_counter()

            - layout_start
        )

        materialisation_start = perf_counter()

        self.environment_renderer = EnvironmentRenderer(
            parent=self.render,
            file_rendering_mode=FileRenderingMode.BATCHED
        )

        self.environment_renderer.create(
            self.layout
        )

        self.materialisation_duration = (

            perf_counter()

            - materialisation_start
        )


    def print_materialisation_information(self):

        super().print_materialisation_information()

        renderer = (
            self.environment_renderer.batched_file_renderer
        )

        if renderer is None:

            return

        print()

        print("BATCHED FILE GEOMETRY")

        print("=====================")

        print(
            f"Logical files: "
            f"{renderer.file_count:,}"
        )

        print(
            f"Materialised files: "
            f"{renderer.materialised_file_count:,}"
        )

        print(
            f"Logical blocks: "
            f"{renderer.block_count:,}"
        )

        print(
            f"Block renderers: "
            f"{renderer.block_renderer_count:,}"
        )

        print(
            f"Visible blocks: "
            f"{renderer.visible_block_count:,}"
        )

        print(
            f"Surface vertices: "
            f"{renderer.surface_vertex_count:,}"
        )

        print(
            f"Edge vertices: "
            f"{renderer.edge_vertex_count:,}"
        )

        print(
            f"Surface triangles: "
            f"{renderer.triangle_count:,}"
        )

        print(
            f"Edge segments: "
            f"{renderer.edge_count:,}"
        )

        print(
            f"File geometry nodes: "
            f"{renderer.geometry_node_count:,}"
        )

        self.print_scene_graph_information()

        self.print_geometry_reduction()


    def print_scene_graph_information(self):

        environment_node = (
            self.environment_renderer.node
        )

        file_node = (
            self.environment_renderer.file_geometry_root
        )

        environment_nodes = environment_node.findAllMatches(
            "**"
        )

        environment_geometry_nodes = (
            environment_node.findAllMatches(
                "**/+GeomNode"
            )
        )

        file_nodes = file_node.findAllMatches(
            "**"
        )

        file_geometry_nodes = file_node.findAllMatches(
            "**/+GeomNode"
        )

        print()

        print("SCENE GRAPH")

        print("===========")

        print(
            f"Environment node paths: "
            f"{environment_nodes.getNumPaths():,}"
        )

        print(
            f"Environment geometry nodes: "
            f"{environment_geometry_nodes.getNumPaths():,}"
        )

        print(
            f"File node paths: "
            f"{file_nodes.getNumPaths():,}"
        )

        print(
            f"Actual file geometry nodes: "
            f"{file_geometry_nodes.getNumPaths():,}"
        )


    def print_geometry_reduction(self):

        renderer = (
            self.environment_renderer.batched_file_renderer
        )

        individual_geometry_nodes = (
            renderer.file_count * 4
        )

        batched_geometry_nodes = (
            renderer.geometry_node_count
        )

        eliminated_geometry_nodes = (

            individual_geometry_nodes

            - batched_geometry_nodes
        )

        reduction_percentage = 0.0

        if individual_geometry_nodes > 0:

            reduction_percentage = (

                eliminated_geometry_nodes

                / individual_geometry_nodes

                * 100.0
            )

        print()

        print("FILE GEOMETRY COMPARISON")

        print("========================")

        print(
            f"Individual geometry nodes (calculated): "
            f"{individual_geometry_nodes:,}"
        )

        print(
            f"Batched geometry nodes: "
            f"{batched_geometry_nodes:,}"
        )

        print(
            f"Eliminated geometry nodes: "
            f"{eliminated_geometry_nodes:,}"
        )

        print(
            f"Geometry node reduction: "
            f"{reduction_percentage:.2f}%"
        )

        print(
            "File metadata textures: Disabled"
        )


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Inspect an actual filesystem directory "
            "using batched 3D file geometry."
        )
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=str(Path.cwd())
    )

    arguments = parser.parse_args()

    enumerator = DirectoryEnumerator()

    enumeration_start = perf_counter()

    try:

        snapshot = enumerator.enumerate(
            arguments.directory
        )

    except (
        DirectoryEnumerationError,
        OSError,
        ValueError
    ) as exception:

        print()

        print(
            str(exception)
        )

        return 1

    enumeration_duration = (

        perf_counter()

        - enumeration_start
    )

    print()

    print(
        f"Directory: {snapshot.directory_path}"
    )

    print(
        f"Files: {snapshot.file_count:,}"
    )

    print(
        f"Directories: {snapshot.directory_count:,}"
    )

    print(
        f"Warnings: {snapshot.warning_count:,}"
    )

    print(
        f"Enumeration completed in "
        f"{enumeration_duration:.6f} seconds."
    )

    print()

    print("Constructing batched environment...")

    app = BatchedDirectoryEnvironmentInspectionApp(
        snapshot=snapshot,
        enumeration_duration=enumeration_duration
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