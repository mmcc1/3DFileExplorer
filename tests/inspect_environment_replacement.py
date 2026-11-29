import argparse

from pathlib import Path

from time import perf_counter

from uuid import uuid4

from panda3d.core import WindowProperties

from base_explorer_app import BaseExplorerApp

from environment.directory_environment_manager import (
    DirectoryEnvironmentManager
)

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from rendering.environment_renderer import EnvironmentRenderer


class InspectionTimings:

    def __init__(self):

        self.reset()


    def reset(self):

        self.enumeration_duration = 0.0

        self.layout_duration = 0.0

        self.materialisation_duration = 0.0

        self.total_duration = 0.0


    @property
    def construction_duration(self):

        return (

            self.enumeration_duration

            + self.layout_duration

            + self.materialisation_duration
        )


class TimedDirectoryEnumerator(DirectoryEnumerator):

    def __init__(
        self,
        timings
    ):

        super().__init__()

        self.timings = timings


    def enumerate(
        self,
        directory_path
    ):

        start = perf_counter()

        try:

            return super().enumerate(
                directory_path
            )

        finally:

            self.timings.enumeration_duration = (
                perf_counter() - start
            )


class TimedDirectoryEnvironmentBuilder(
    DirectoryEnvironmentBuilder
):

    def __init__(
        self,
        layout_engine,
        timings
    ):

        super().__init__(
            layout_engine=layout_engine
        )

        self.timings = timings


    def build(
        self,
        snapshot
    ):

        start = perf_counter()

        try:

            return super().build(
                snapshot
            )

        finally:

            self.timings.layout_duration = (
                perf_counter() - start
            )


class TimedEnvironmentRenderer(EnvironmentRenderer):

    def __init__(
        self,
        parent,
        timings
    ):

        super().__init__(
            parent=parent
        )

        self.timings = timings


    def create(
        self,
        layout
    ):

        start = perf_counter()

        try:

            super().create(
                layout
            )

        finally:

            self.timings.materialisation_duration = (
                perf_counter() - start
            )


class EnvironmentReplacementInspectionApp(
    BaseExplorerApp
):

    def __init__(
        self,
        first_directory,
        second_directory
    ):

        self.first_directory = first_directory

        self.second_directory = second_directory

        self.environment_manager = None

        self.timings = InspectionTimings()

        self.transition_in_progress = False

        self.successful_loads = 0

        self.failed_loads = 0

        super().__init__()


    def create_initial_environment(self):

        enumerator = TimedDirectoryEnumerator(
            timings=self.timings
        )

        builder = TimedDirectoryEnvironmentBuilder(
            layout_engine=self.layout_engine,
            timings=self.timings
        )

        self.environment_manager = (
            DirectoryEnvironmentManager(
                parent=self.render,
                directory_enumerator=enumerator,
                environment_builder=builder,
                renderer_factory=self.create_renderer
            )
        )

        start = perf_counter()

        try:

            environment = (
                self.environment_manager.load_directory(
                    self.first_directory
                )
            )

        finally:

            self.timings.total_duration = (
                perf_counter() - start
            )

        self.synchronise_environment(
            environment
        )

        self.successful_loads += 1

        self.update_window_title()


    def create_renderer(
        self,
        parent
    ):

        renderer = TimedEnvironmentRenderer(
            parent=parent,
            timings=self.timings
        )

        return renderer


    def synchronise_environment(
        self,
        environment
    ):

        # These references are retained for compatibility
        # with the inherited application methods.
        # Resource ownership remains with the manager.

        self.layout = environment.layout

        self.environment_renderer = environment.renderer


    def register_application_events(self):

        super().register_application_events()

        self.accept(
            "1",
            self.load_first_directory
        )

        self.accept(
            "2",
            self.load_second_directory
        )

        self.accept(
            "3",
            self.load_missing_directory
        )

        self.accept(
            "4",
            self.reload_active_directory
        )

        self.accept(
            "5",
            self.print_layout_information
        )


    def load_first_directory(self):

        return self.load_directory(
            self.first_directory
        )


    def load_second_directory(self):

        return self.load_directory(
            self.second_directory
        )


    def load_missing_directory(self):

        directory_path = (
            self.environment_manager.active_directory_path
        )

        if directory_path is None:

            return False

        missing_path = Path(
            directory_path
        ) / f"__missing_directory_{uuid4().hex}"

        return self.load_directory(
            str(missing_path)
        )


    def reload_active_directory(self):

        return self.replace_environment(
            operation=self.environment_manager.reload_directory,
            description="Reload active directory"
        )


    def load_directory(
        self,
        directory_path
    ):

        def operation():

            return self.environment_manager.load_directory(
                directory_path
            )

        return self.replace_environment(
            operation=operation,
            description=f"Load directory: {directory_path}"
        )


    def replace_environment(
        self,
        operation,
        description
    ):

        if self.transition_in_progress:

            return False

        self.transition_in_progress = True

        previous = (
            self.environment_manager.active_environment
        )

        monitor = self.gateway_crossing_monitor

        self.timings.reset()

        print()

        print("ENVIRONMENT REPLACEMENT")

        print("=======================")

        print(
            description
        )

        try:

            monitor.disable()

            start = perf_counter()

            try:

                environment = operation()

            except Exception as exception:

                self.timings.total_duration = (
                    perf_counter() - start
                )

                self.failed_loads += 1

                self.print_replacement_failure(
                    exception=exception,
                    previous=previous
                )

                return False

            self.timings.total_duration = (
                perf_counter() - start
            )

            self.synchronise_environment(
                environment
            )

            self.successful_loads += 1

            self.reposition_camera()

            self.update_window_title()

            self.print_replacement_success(
                previous
            )

            self.print_layout_information()

            return True

        finally:

            try:

                monitor.enable()

            finally:

                self.transition_in_progress = False


    def reposition_camera(self):

        self.configure_camera()

        controller = self.navigation_controller

        position = self.camera.getPos(
            self.render
        )

        orientation = self.camera.getHpr(
            self.render
        )

        controller.set_reset_position(
            position=position,
            orientation=orientation
        )

        controller.reset_camera()


    def update_window_title(self):

        directory_path = (
            self.environment_manager.active_directory_path
        )

        properties = WindowProperties()

        properties.setTitle(
            f"3D File Explorer - "
            f"{directory_path}"
        )

        self.win.requestProperties(
            properties
        )


    def get_directory_gateways(self):

        manager = self.environment_manager

        if manager is None:

            return ()

        return manager.get_directory_gateways()


    def print_replacement_success(
        self,
        previous
    ):

        print()

        print("ENVIRONMENT REPLACEMENT SUCCEEDED")

        if previous is not None:

            print(
                f"Previous directory: "
                f"{previous.directory_path}"
            )

            print(
                f"Previous environment destroyed: "
                f"{previous.destroyed}"
            )

            print(
                f"Previous container removed: "
                f"{previous.container.isEmpty()}"
            )

        print(
            f"Active directory: "
            f"{self.environment_manager.active_directory_path}"
        )


    def print_replacement_failure(
        self,
        exception,
        previous
    ):

        active = (
            self.environment_manager.active_environment
        )

        print()

        print("ENVIRONMENT REPLACEMENT FAILED")

        print("==============================")

        print(
            f"Exception type: "
            f"{type(exception).__name__}"
        )

        print(
            f"Message: {exception}"
        )

        print(
            f"Previous environment preserved: "
            f"{active is previous}"
        )

        if active is not None:

            print(
                f"Active directory: "
                f"{active.directory_path}"
            )

            print(
                f"Active environment visible: "
                f"{active.is_visible}"
            )

        self.print_scene_information()

        self.print_performance_information()


    def print_layout_information(self):

        manager = self.environment_manager

        if manager is None:

            return

        environment = manager.active_environment

        if environment is None:

            return

        snapshot = environment.snapshot

        print()

        print("DIRECTORY ENVIRONMENT")

        print("=====================")

        print(
            f"Directory: {snapshot.directory_path}"
        )

        print(
            f"Parent: {snapshot.parent_path}"
        )

        print(
            f"Enumerated at: {snapshot.enumerated_at}"
        )

        print(
            f"Filesystem files: {snapshot.file_count}"
        )

        print(
            f"Filesystem directories: "
            f"{snapshot.directory_count}"
        )

        print(
            f"Filesystem warnings: "
            f"{snapshot.warning_count}"
        )

        super().print_layout_information()

        self.print_scene_information()

        self.print_performance_information()

        self.print_filesystem_warnings(
            snapshot
        )


    def print_scene_information(self):

        manager = self.environment_manager

        environment = manager.active_environment

        print()

        print("SCENE GRAPH")

        print("===========")

        print(
            f"Managed environment containers: "
            f"{manager.node.getNumChildren()}"
        )

        if environment is not None:

            renderer = environment.renderer

            print(
                f"Environment materialised: "
                f"{environment.is_materialised}"
            )

            print(
                f"Environment visible: "
                f"{environment.is_visible}"
            )

            print(
                f"File monoliths: "
                f"{renderer.file_monolith_count}"
            )

            print(
                f"Directory gateways: "
                f"{renderer.directory_gateway_count}"
            )

            print(
                f"Active gateway provider count: "
                f"{len(self.get_directory_gateways())}"
            )

        print(
            f"Successful loads: "
            f"{self.successful_loads}"
        )

        print(
            f"Failed loads: "
            f"{self.failed_loads}"
        )


    def print_performance_information(self):

        timings = self.timings

        print()

        print("PERFORMANCE")

        print("===========")

        print(
            f"Enumeration: "
            f"{timings.enumeration_duration:.6f} seconds"
        )

        print(
            f"Layout construction: "
            f"{timings.layout_duration:.6f} seconds"
        )

        print(
            f"Materialisation: "
            f"{timings.materialisation_duration:.6f} seconds"
        )

        print(
            f"Environment construction: "
            f"{timings.construction_duration:.6f} seconds"
        )

        print(
            f"Total manager operation: "
            f"{timings.total_duration:.6f} seconds"
        )


    def print_filesystem_warnings(
        self,
        snapshot
    ):

        if not snapshot.has_warnings:

            return

        print()

        print("FILESYSTEM WARNINGS")

        print("===================")

        for warning in snapshot.warnings:

            print(
                f"Path: {warning.path}"
            )

            print(
                f"Operation: {warning.operation}"
            )

            print(
                f"Message: {warning.message}"
            )

            print()


    def destroy_application_resources(self):

        for event in (
            "1",
            "2",
            "3",
            "4",
            "5"
        ):

            self.ignore(
                event
            )

        # Prevent the inherited application cleanup
        # from destroying the manager-owned renderer.

        self.environment_renderer = None

        try:

            super().destroy_application_resources()

        finally:

            if self.environment_manager is not None:

                self.environment_manager.destroy()

                self.environment_manager = None


def print_controls():

    print()

    print("ENVIRONMENT REPLACEMENT CONTROLS")

    print("================================")

    print("1 - Load first directory")

    print("2 - Load second directory")

    print("3 - Attempt to load a missing directory")

    print("4 - Reload active directory")

    print("5 - Print environment diagnostics")

    print("R - Reset camera")

    print("F - Toggle navigation mode")

    print("B - Toggle bloom")

    print()


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Inspect replacement of actual "
            "filesystem environments."
        )
    )

    parser.add_argument(
        "first_directory"
    )

    parser.add_argument(
        "second_directory"
    )

    arguments = parser.parse_args()

    print_controls()

    try:

        app = EnvironmentReplacementInspectionApp(
            first_directory=arguments.first_directory,
            second_directory=arguments.second_directory
        )

    except (
        DirectoryEnumerationError,
        ValueError
    ) as exception:

        print(
            str(exception)
        )

        return 1

    try:

        app.run()

    finally:

        app.destroy()

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )