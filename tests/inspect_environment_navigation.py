import argparse

import logging

from pathlib import Path

from time import perf_counter

from uuid import uuid4

from panda3d.core import WindowProperties

from base_explorer_app import BaseExplorerApp

from environment.environment_manager import EnvironmentManager

from environment.directory_environment_factory import (
    DirectoryEnvironmentFactory
)

from environment.drive_hub_environment_factory import (
    DriveHubEnvironmentFactory
)

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from filesystem.drive_enumerator import DriveEnumerator

from filesystem.drive_information_provider import (
    DriveInformationProvider
)

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from layout.drive_hub_layout_engine import DriveHubLayoutEngine

from models.environment_location import EnvironmentLocation

from models.environment_type import EnvironmentType

from models.gateway_type import GatewayType

from models.gateway_metadata import GatewayMetadata

from models.gateway_intersection import GatewayIntersection

from models.gateway_crossing_event import GatewayCrossingEvent

from models.gateway_crossing_direction import (
    GatewayCrossingDirection
)

from navigation.environment_transition_controller import (
    EnvironmentTransitionController
)


class EnvironmentNavigationInspectionApp(BaseExplorerApp):

    def __init__(
        self,
        initial_directory=None,
        include_drive_details=True
    ):

        self.initial_directory = initial_directory

        self.include_drive_details = include_drive_details

        self.environment_manager = None

        self.transition_controller = None

        self.drive_hub_layout_engine = None

        self.operation_duration = 0.0

        self.successful_transitions = 0

        self.failed_transitions = 0

        self.rejected_transitions = 0

        self.recovery_failures = 0

        self.logger = logging.getLogger(
            __name__
        )

        super().__init__()


    def create_initial_environment(self):

        self.drive_hub_layout_engine = (
            DriveHubLayoutEngine()
        )

        directory_factory = self.create_directory_factory()

        drive_hub_factory = self.create_drive_hub_factory()

        factories = {

            EnvironmentType.DIRECTORY:
                directory_factory,

            EnvironmentType.DRIVE_HUB:
                drive_hub_factory
        }

        self.environment_manager = EnvironmentManager(

            parent=self.render,

            factories=factories
        )

        location = self.create_initial_location()

        start = perf_counter()

        try:

            environment = (
                self.environment_manager.load_environment(
                    location
                )
            )

        finally:

            self.operation_duration = (
                perf_counter() - start
            )

        self.synchronise_environment(
            environment
        )

        self.update_window_title()


    def create_directory_factory(self):

        enumerator = DirectoryEnumerator()

        builder = DirectoryEnvironmentBuilder(

            layout_engine=self.layout_engine
        )

        factory = DirectoryEnvironmentFactory(

            directory_enumerator=enumerator,

            environment_builder=builder
        )

        return factory


    def create_drive_hub_factory(self):

        enumerator = DriveEnumerator()

        information_provider = None

        if self.include_drive_details:

            information_provider = DriveInformationProvider(

                drive_api=enumerator.drive_api
            )

        builder = DriveHubEnvironmentBuilder(

            layout_engine=self.drive_hub_layout_engine
        )

        factory = DriveHubEnvironmentFactory(

            drive_enumerator=enumerator,

            environment_builder=builder,

            drive_information_provider=information_provider
        )

        return factory


    def create_initial_location(self):

        if self.initial_directory is None:

            return EnvironmentLocation.drive_hub()

        enumerator = DirectoryEnumerator()

        directory_path = enumerator.normalise_path(
            self.initial_directory
        )

        location = EnvironmentLocation.directory(
            str(directory_path)
        )

        return location


    def synchronise_environment(
        self,
        environment
    ):

        # The manager retains ownership of the
        # environment and its renderer.

        if environment is None:

            self.layout = None

            self.environment_renderer = None

            return

        self.layout = environment.layout

        self.environment_renderer = environment.renderer


    def create_gateway_crossing_monitor(self):

        super().create_gateway_crossing_monitor()

        self.transition_controller = (
            EnvironmentTransitionController(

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

        # A nested request must not overwrite the
        # timing information for an active transition.

        if controller.transition_in_progress:

            result = controller.transition(
                event
            )

            self.record_transition_result(
                result
            )

            return result

        manager = self.environment_manager

        previous_environment = manager.active_environment

        start = perf_counter()

        try:

            result = controller.transition(
                event
            )

        finally:

            self.operation_duration = (
                perf_counter() - start
            )

        self.record_transition_result(
            result
        )

        active_environment = manager.active_environment

        # Synchronise with the actual manager state,
        # including unsuccessful recovery outcomes.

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

        if active_environment is not previous_environment:

            if active_environment is not None:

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

        location = manager.active_location

        if location is None:

            return None

        if not location.is_directory:

            print()

            print(
                "Missing directory simulation requires "
                "an active directory environment."
            )

            return None

        missing_path = (

            Path(location.directory_path)

            / f"__missing_directory_{uuid4().hex}"
        )

        metadata = GatewayMetadata(

            name=missing_path.name,

            destination_path=str(missing_path),

            gateway_type=GatewayType.CHILD_DIRECTORY
        )

        intersection = GatewayIntersection(

            position=(
                0.0,
                0.0,
                self.navigation_controller.eye_height
            ),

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


    @staticmethod
    def format_location(
        location
    ):

        if location is None:

            return "None"

        return location.display_name


    def update_window_title(self):

        location = self.environment_manager.active_location

        if location is None:

            title = (
                "3D File Explorer - No active environment"
            )

        else:

            title = (
                f"3D File Explorer - "
                f"{location.display_name}"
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

        previous_location = self.format_location(
            result.previous_location
        )

        destination_location = self.format_location(
            result.destination_location
        )

        active_location = self.format_location(
            result.active_location
        )

        print()

        print("ENVIRONMENT TRANSITION")

        print("======================")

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
            f"Previous environment: {previous_location}"
        )

        print(
            f"Destination environment: {destination_location}"
        )

        print(
            f"Active environment: {active_location}"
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
                "Environment navigation requires recovery."
            )

            print(
                "Further environment transitions are disabled."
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

        if gateway is None:

            return

        destination = self.format_location(
            gateway.metadata.destination_location
        )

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
            f"{destination}"
        )

        print(
            f"Reciprocal gateway position: "
            f"{gateway.position}"
        )

        print(
            f"Reciprocal gateway heading: "
            f"{gateway.heading:.3f}"
        )

        print(
            f"Oriented reserved plot: "
            f"{gateway.has_reserved_plot}"
        )


    def print_layout_information(self):

        manager = self.environment_manager

        if manager is None:

            return

        environment = manager.active_environment

        if environment is None:

            return

        location = environment.location

        snapshot = environment.snapshot

        print()

        print("ENVIRONMENT NAVIGATION INSPECTION")

        print("=================================")

        print(
            f"Active environment: "
            f"{location.display_name}"
        )

        print(
            f"Environment type: "
            f"{location.environment_type.value}"
        )

        print(
            f"Enumerated at: "
            f"{snapshot.enumerated_at}"
        )

        print(
            f"Filesystem warnings: "
            f"{snapshot.warning_count}"
        )

        if location.is_directory:

            self.print_directory_information(
                environment
            )

        else:

            self.print_drive_hub_information(
                environment
            )

        self.print_scene_information()

        self.print_performance_information()

        self.print_filesystem_warnings(
            snapshot
        )


    def print_directory_information(
        self,
        environment
    ):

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
            f"Filesystem files: {snapshot.file_count}"
        )

        print(
            f"Filesystem directories: "
            f"{snapshot.directory_count}"
        )

        super().print_layout_information()


    def print_drive_hub_information(
        self,
        environment
    ):

        snapshot = environment.snapshot

        layout = environment.layout

        print()

        print("DRIVE HUB ENVIRONMENT")

        print("=====================")

        print(
            f"Drives: {snapshot.drive_count}"
        )

        print(
            f"Drive gateways: {layout.gateway_count}"
        )

        print(
            f"Detailed drive information enabled: "
            f"{self.include_drive_details}"
        )

        print(
            f"Empty hub: {layout.is_empty}"
        )

        print(
            f"Plaza radius: {layout.plaza_radius:.2f}"
        )

        print(
            f"Gateway ring radius: {layout.ring_radius:.2f}"
        )

        print(
            f"Width: {layout.width:.2f}"
        )

        print(
            f"Depth: {layout.depth:.2f}"
        )

        print(
            f"Environment centre: "
            f"{layout.bounds.centre}"
        )

        print(
            f"Navigation origin: "
            f"{layout.navigation_origin}"
        )

        self.print_drive_gateway_information(
            layout
        )


    def print_drive_gateway_information(
        self,
        layout
    ):

        if layout.is_empty:

            return

        print()

        print("DRIVE GATEWAYS")

        print("==============")

        for placement in layout.placements:

            metadata = placement.metadata

            drive = metadata.drive_metadata

            print()

            print(
                f"Drive: {drive.display_name}"
            )

            print(
                f"Root path: {drive.absolute_path}"
            )

            print(
                f"Type: {drive.type_label}"
            )

            print(
                f"Position: {placement.position}"
            )

            print(
                f"Heading: {placement.heading:.3f}"
            )

            print(
                f"Volume information available: "
                f"{drive.has_volume_information}"
            )

            print(
                f"Storage information available: "
                f"{drive.has_storage_information}"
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

        print(
            f"Replacement in progress: "
            f"{manager.replacement_in_progress}"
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
                f"Gateways: "
                f"{renderer.directory_gateway_count}"
            )

            print(
                f"Active gateway provider count: "
                f"{len(self.get_directory_gateways())}"
            )

        self.print_navigation_statistics()


    def print_navigation_statistics(self):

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

        if self.navigation_controller is not None:

            print(
                f"Navigation mode: "
                f"{self.navigation_controller.navigation_mode.value}"
            )

        if self.gateway_crossing_monitor is not None:

            print(
                f"Gateway monitoring enabled: "
                f"{self.gateway_crossing_monitor.enabled}"
            )


    def print_performance_information(self):

        print()

        print("PERFORMANCE")

        print("===========")

        print(
            f"Last environment operation: "
            f"{self.operation_duration:.6f} seconds"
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
        # the manager-owned environment renderer.

        self.environment_renderer = None

        try:

            super().destroy_application_resources()

        finally:

            self.drive_hub_layout_engine = None

            if self.environment_manager is not None:

                try:

                    self.environment_manager.destroy()

                finally:

                    self.environment_manager = None


def print_controls():

    print()

    print("ENVIRONMENT NAVIGATION CONTROLS")

    print("===============================")

    print("W, A, S, D - Move")

    print("Mouse - Look around")

    print("Left mouse button - Capture mouse")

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

    print("Purple gateways - Enter drive or return to drive hub")

    print()


def main():

    parser = argparse.ArgumentParser(

        description=(

            "Inspect interactive navigation between "

            "the Windows drive hub and filesystem "

            "directory environments."
        )
    )

    parser.add_argument(

        "directory",

        nargs="?",

        default=None,

        help=(

            "Initial directory to explore. "

            "Defaults to the drive hub."
        )
    )

    parser.add_argument(

        "--no-details",

        action="store_true",

        help=(

            "Enumerate drives without retrieving "

            "detailed volume and storage information."
        )
    )

    arguments = parser.parse_args()

    logging.basicConfig(

        level=logging.INFO,

        format=(

            "%(asctime)s "

            "%(levelname)s "

            "%(name)s - "

            "%(message)s"
        )
    )

    logger = logging.getLogger(
        __name__
    )

    print_controls()

    try:

        app = EnvironmentNavigationInspectionApp(

            initial_directory=arguments.directory,

            include_drive_details=not arguments.no_details
        )

    except (

        DirectoryEnumerationError,

        DriveEnumerationError,

        OSError,

        ValueError
    ) as exception:

        logger.error(

            "Unable to initialise the inspection application: %s",

            exception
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