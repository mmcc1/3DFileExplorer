import argparse

from pathlib import Path

from time import perf_counter

from panda3d.core import WindowProperties

from base_explorer_app import BaseExplorerApp

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from models.directory_snapshot import DirectorySnapshot

from rendering.environment_renderer import EnvironmentRenderer


class DirectoryEnvironmentInspectionApp(BaseExplorerApp):

    def __init__(
        self,
        snapshot,
        enumeration_duration
    ):

        if not isinstance(
            snapshot,
            DirectorySnapshot
        ):

            raise TypeError(
                "Expected a directory snapshot."
            )

        self.snapshot = snapshot

        self.enumeration_duration = (
            enumeration_duration
        )

        self.layout_duration = 0.0

        self.materialisation_duration = 0.0

        super().__init__()


    def configure_window(self):

        super().configure_window()

        properties = WindowProperties()

        properties.setTitle(
            f"3D File Explorer - "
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
            parent=self.render
        )

        self.environment_renderer.create(
            self.layout
        )

        self.materialisation_duration = (

            perf_counter()

            - materialisation_start
        )


    def print_layout_information(self):

        print()

        print("FILESYSTEM ENVIRONMENT INSPECTION")

        print("=================================")

        print(
            f"Directory: "
            f"{self.snapshot.directory_path}"
        )

        print(
            f"Parent: "
            f"{self.snapshot.parent_path}"
        )

        print(
            f"Root directory: "
            f"{self.snapshot.is_root}"
        )

        print(
            f"Enumerated at: "
            f"{self.snapshot.enumerated_at}"
        )

        print()

        print("FILESYSTEM")

        print("==========")

        print(
            f"Files: "
            f"{self.snapshot.file_count}"
        )

        print(
            f"Directories: "
            f"{self.snapshot.directory_count}"
        )

        print(
            f"Total entries: "
            f"{self.snapshot.entry_count}"
        )

        print(
            f"Total logical file size: "
            f"{self.snapshot.total_file_size_bytes:,} bytes"
        )

        print(
            f"Warnings: "
            f"{self.snapshot.warning_count}"
        )

        super().print_layout_information()

        self.print_materialisation_information()

        self.print_performance_information()

        self.print_filesystem_warnings()


    def print_materialisation_information(self):

        print()

        print("MATERIALISATION")

        print("===============")

        print(
            f"File monoliths: "
            f"{self.environment_renderer.file_monolith_count}"
        )

        print(
            f"Directory gateways: "
            f"{self.environment_renderer.directory_gateway_count}"
        )


    def print_performance_information(self):

        total_duration = (

            self.enumeration_duration

            + self.layout_duration

            + self.materialisation_duration
        )

        print()

        print("PERFORMANCE")

        print("===========")

        print(
            f"Enumeration: "
            f"{self.enumeration_duration:.6f} seconds"
        )

        print(
            f"Layout construction: "
            f"{self.layout_duration:.6f} seconds"
        )

        print(
            f"Materialisation: "
            f"{self.materialisation_duration:.6f} seconds"
        )

        print(
            f"Total environment construction: "
            f"{total_duration:.6f} seconds"
        )


    def print_filesystem_warnings(self):

        if not self.snapshot.has_warnings:

            return

        print()

        print("FILESYSTEM WARNINGS")

        print("===================")

        for warning in self.snapshot.warnings:

            print(
                f"Path: {warning.path}"
            )

            print(
                f"Operation: {warning.operation}"
            )

            print(
                f"Message: {warning.message}"
            )

            print(
                f"Error number: "
                f"{warning.error_number}"
            )

            print(
                f"Windows error: "
                f"{warning.windows_error}"
            )

            print()


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Inspect an actual filesystem directory "
            "as a 3D environment."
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
        f"Files: {snapshot.file_count}"
    )

    print(
        f"Directories: {snapshot.directory_count}"
    )

    print(
        f"Warnings: {snapshot.warning_count}"
    )

    print(
        f"Enumeration completed in "
        f"{enumeration_duration:.6f} seconds."
    )

    print()

    print("Constructing environment...")

    app = DirectoryEnvironmentInspectionApp(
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