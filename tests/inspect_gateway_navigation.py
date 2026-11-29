import argparse

from pathlib import Path

from time import perf_counter

from uuid import uuid4

from panda3d.core import WindowProperties

from base_explorer_app import BaseExplorerApp

from environment.directory_environment_manager import (
    DirectoryEnvironmentManager
)

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from inspect_environment_replacement import (
    InspectionTimings,
    TimedDirectoryEnumerator,
    TimedDirectoryEnvironmentBuilder,
    TimedEnvironmentRenderer
)

from models.gateway_type import GatewayType

from models.gateway_metadata import GatewayMetadata

from models.gateway_intersection import GatewayIntersection

from models.gateway_crossing_event import GatewayCrossingEvent

from models.gateway_crossing_direction import (
    GatewayCrossingDirection
)

from navigation.directory_transition_controller import (
    DirectoryTransitionController
)


class GatewayNavigationInspectionApp(BaseExplorerApp):

    def __init__(
        self,
        initial_directory
    ):

        self.initial_directory = initial_directory

        self.environment_manager = None

        self.transition_controller = None

        self.timings = InspectionTimings()

        self.successful_transitions = 0

        self.failed_transitions = 0

        self.rejected_transitions = 0

        self.recovery_failures = 0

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
                    self.initial_directory
                )
            )

        finally:

            self.timings.total_duration = (
                perf_counter() - start
            )

        self.synchronise_environment(
            environment
        )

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

        # The manager owns the environment and renderer.
        # These references are retained for compatibility
        # with inherited application methods.

        if environment is None:

            self.layout = None

            self.environment_renderer = None

            return

        self.layout = environment.layout

        self.environment_renderer = environment.renderer


    def create_gateway_crossing_monitor(self):

        super().create_gateway_crossing_monitor()

        self.transition_controller = (
            DirectoryTransitionController(
                environment_manager=self.environment_manager,
                camera_controller=self.navigation_controller,
                crossing_monitor=self.gateway_crossing_monitor
            )
        )


    def register_application_events(self):

        super().register_application_events()

        self.accept(
            "3",
            self.attempt_missing_directory
        )

        self.accept(
            "5",
            self.print_layout_information
        )


    def get_directory_gateways(self):

        manager = self.environment_manager

        if manager is None:

            return ()

        return manager.get_directory_gateways()


    def handle_gateway_crossing(
        self,
        event
    ):

        controller = self.transition_controller

        if controller is None:

            return None

        # A nested request must not reset the timing
        # information belonging to an active transition.

        if controller.transition_in_progress:

            result = controller.transition(
                event
            )

            self.record_transition_result(
                result
            )

            return result

        previous_environment = (
            self.environment_manager.active_environment
        )

        self.timings.reset()

        start = perf_counter()

        try:

            result = controller.transition(
                event
            )

        finally:

            self.timings.total_duration = (
                perf_counter() - start
            )

        self.record_transition_result(
            result
        )

        # Synchronise with the actual manager state,
        # including unsuccessful recovery outcomes.

        active_environment = (
            self.environment_manager.active_environment
        )

        self.synchronise_environment(
            active_environment
        )

        if active_environment is not previous_environment:

            self.update_window_title()

        self.print_transition_information(
            event=event,
            result=result,
            previous_environment=previous_environment
        )

        self.print_scene_information()

        self.print_performance_information()

        if result.successful:

            self.print_filesystem_warnings(
                active_environment.snapshot
            )

        return result


    def record_transition_result(
        self,
        result
    ):

        if result.successful:

            self.successful_transitions += 1

        elif result.rejected:

            self.rejected_transitions += 1

        else:

            self.failed_transitions += 1

        if result.recovery_failed:

            self.recovery_failures += 1


    def attempt_missing_directory(self):

        manager = self.environment_manager

        if manager is None:

            return None

        directory_path = (
            manager.active_directory_path
        )

        if directory_path is None:

            return None

        missing_path = Path(
            directory_path
        ) / f"__missing_directory_{uuid4().hex}"

        metadata = GatewayMetadata(
            name=missing_path.name,
            destination_path=str(missing_path),
            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        intersection = GatewayIntersection(
            position=(0.0, 0.0, 1.7),
            direction=GatewayCrossingDirection.FRONT_TO_BACK,
            segment_fraction=0.5
        )

        position = self.camera.getPos(
            self.render
        )

        event = GatewayCrossingEvent(
            metadata=metadata,
            intersection=intersection,
            world_position=tuple(position)
        )

        print()

        print(
            "SIMULATED MISSING DIRECTORY CROSSING"
        )

        return self.handle_gateway_crossing(
            event
        )


    def update_window_title(self):

        directory_path = (
            self.environment_manager.active_directory_path
        )

        if directory_path is None:

            title = (
                "3D File Explorer - No active directory"
            )

        else:

            title = (
                f"3D File Explorer - {directory_path}"
            )

        properties = WindowProperties()

        properties.setTitle(
            title
        )

        self.win.requestProperties(
            properties
        )


    def print_transition_information(
        self,
        event,
        result,
        previous_environment
    ):

        print()

        print("DIRECTORY TRANSITION")

        print("====================")

        print(
            f"Gateway: {event.metadata.name}"
        )

        print(
            f"Gateway type: {event.metadata.type_label}"
        )

        print(
            f"Crossing direction: "
            f"{event.intersection.direction.value}"
        )

        print(
            f"Previous directory: "
            f"{result.previous_directory_path}"
        )

        print(
            f"Destination directory: "
            f"{result.destination_directory_path}"
        )

        print(
            f"Active directory: "
            f"{result.active_directory_path}"
        )

        print(
            f"Successful: {result.successful}"
        )

        print(
            f"Rejected: {result.rejected}"
        )

        print(
            f"Recovery failed: {result.recovery_failed}"
        )

        print(
            f"Destination committed: "
            f"{result.destination_committed}"
        )

        print(
            f"Navigation mode: "
            f"{self.navigation_controller.navigation_mode.value}"
        )

        print(
            f"Gateway monitoring enabled: "
            f"{self.gateway_crossing_monitor.enabled}"
        )

        if result.arrival is not None:

            self.print_arrival_information(
                result.arrival
            )

        if previous_environment is not None:

            print(
                f"Previous environment destroyed: "
                f"{previous_environment.destroyed}"
            )

            print(
                f"Previous container removed: "
                f"{previous_environment.container.isEmpty()}"
            )

        if result.error_message is not None:

            print(
                f"Error: {result.error_message}"
            )

        for error in result.recovery_errors:

            print(
                f"Recovery error: {error}"
            )

        if result.recovery_failed:

            print()

            print(
                "Directory navigation requires recovery."
            )

            print(
                "Further directory transitions are disabled."
            )


    def print_arrival_information(
        self,
        arrival
    ):

        print()

        print("ARRIVAL")

        print("=======")

        print(
            f"Position: {arrival.position}"
        )

        print(
            f"Orientation: {arrival.orientation}"
        )

        print(
            f"Fallback arrival: {arrival.is_fallback}"
        )

        gateway = arrival.reciprocal_gateway

        if gateway is not None:

            print(
                f"Reciprocal gateway: "
                f"{gateway.metadata.name}"
            )

            print(
                f"Reciprocal gateway type: "
                f"{gateway.metadata.type_label}"
            )

            print(
                f"Reciprocal gateway destination: "
                f"{gateway.metadata.destination_path}"
            )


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

        if manager is None:

            return

        environment = manager.active_environment

        print()

        print("SCENE GRAPH")

        print("===========")

        print(
            f"Managed environment containers: "
            f"{manager.node.getNumChildren()}"
        )

        print(
            f"Pending environment replacement: "
            f"{manager.has_pending_replacement}"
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

        print()

        print("NAVIGATION STATISTICS")

        print("=====================")

        print(
            f"Successful transitions: "
            f"{self.successful_transitions}"
        )

        print(
            f"Failed transitions: "
            f"{self.failed_transitions}"
        )

        print(
            f"Rejected transitions: "
            f"{self.rejected_transitions}"
        )

        print(
            f"Recovery failures: "
            f"{self.recovery_failures}"
        )

        if self.transition_controller is not None:

            print(
                f"Recovery required: "
                f"{self.transition_controller.recovery_required}"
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
            f"Total operation: "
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
            "3",
            "5"
        ):

            self.ignore(
                event
            )

        self.transition_controller = None

        # Prevent inherited cleanup from destroying
        # the manager-owned renderer.

        self.environment_renderer = None

        try:

            super().destroy_application_resources()

        finally:

            if self.environment_manager is not None:

                try:

                    self.environment_manager.destroy()

                finally:

                    self.environment_manager = None


def print_controls():

    print()

    print("GATEWAY NAVIGATION CONTROLS")

    print("===========================")

    print("W, A, S, D - Move")

    print("Mouse - Look around")

    print("Space / Ctrl - Ascend / descend")

    print("Shift - Movement boost")

    print("F - Toggle navigation mode")

    print("R - Reset camera")

    print("B - Toggle bloom")

    print("3 - Simulate missing directory crossing")

    print("5 - Print environment diagnostics")

    print("Esc - Release mouse")

    print()

    print("Cyan gateways - Enter child directory")

    print("Amber gateways - Enter parent directory")

    print()


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Inspect gateway navigation through "
            "actual filesystem directories."
        )
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=str(Path.cwd())
    )

    arguments = parser.parse_args()

    print_controls()

    try:

        app = GatewayNavigationInspectionApp(
            initial_directory=arguments.directory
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