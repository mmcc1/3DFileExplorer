#     £DFileExplorer - An immersive 3D file exploer for Windows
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

import argparse

import logging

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

from navigation.environment_transition_controller import (
    EnvironmentTransitionController
)


class FileExplorerApp(BaseExplorerApp):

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

        environment = (
            self.environment_manager.load_environment(
                location
            )
        )

        self.synchronise_environment(
            environment
        )

        self.update_window_title()

        self.log_filesystem_warnings(
            environment.snapshot
        )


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

        # Resource ownership remains with the
        # environment manager.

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

        manager = self.environment_manager

        previous_environment = (
            manager.active_environment
        )

        result = controller.transition(
            event
        )

        if result.rejected:

            self.logger.warning(

                "Environment transition rejected: %s",

                result.error_message
            )

            return result

        active_environment = (
            manager.active_environment
        )

        # Synchronise with the actual manager state,
        # including unsuccessful recovery outcomes.

        self.synchronise_environment(
            active_environment
        )

        if active_environment is not previous_environment:

            self.update_window_title()

            if active_environment is not None:

                self.log_filesystem_warnings(
                    active_environment.snapshot
                )

        self.log_transition_result(
            result
        )

        return result


    @staticmethod
    def format_location(
        location
    ):

        if location is None:

            return "None"

        return location.display_name


    def update_window_title(self):

        location = (
            self.environment_manager.active_location
        )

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


    def log_transition_result(
        self,
        result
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

        if result.successful:

            self.logger.info(

                "Environment transition: '%s' -> '%s'",

                previous_location,

                active_location
            )

            if result.used_fallback_arrival:

                self.logger.warning(

                    "Fallback arrival used for '%s'.",

                    active_location
                )

            return

        self.logger.error(

            "Environment transition to '%s' failed: %s",

            destination_location,

            result.error_message
        )

        self.logger.info(

            "Active environment: %s",

            active_location
        )

        if result.destination_committed:

            self.logger.warning(

                "The destination environment remains active "
                "following the transition failure."
            )

        if result.recovery_failed:

            for error in result.recovery_errors:

                self.logger.error(

                    "Recovery error: %s",

                    error
                )

            self.logger.critical(

                "Environment navigation requires recovery. "

                "Further environment transitions are disabled."
            )


    def log_filesystem_warnings(
        self,
        snapshot
    ):

        for warning in snapshot.warnings:

            self.logger.warning(

                "Filesystem warning: '%s' - %s - %s",

                warning.path,

                warning.operation,

                warning.message
            )


    def print_layout_information(self):

        manager = self.environment_manager

        if manager is None:

            return

        environment = manager.active_environment

        if environment is None:

            return

        location = environment.location

        self.logger.info(

            "Active environment: %s",

            location.display_name
        )

        if location.is_directory:

            self.print_directory_information(
                environment
            )

        else:

            self.print_drive_hub_information(
                environment
            )


    def print_directory_information(
        self,
        environment
    ):

        snapshot = environment.snapshot

        self.logger.info(

            "Files: %d, directories: %d, warnings: %d",

            snapshot.file_count,

            snapshot.directory_count,

            snapshot.warning_count
        )

        super().print_layout_information()


    def print_drive_hub_information(
        self,
        environment
    ):

        snapshot = environment.snapshot

        layout = environment.layout

        self.logger.info(

            "Drives: %d, warnings: %d",

            snapshot.drive_count,

            snapshot.warning_count
        )

        print()

        print("3D FILE EXPLORER - DRIVE HUB")

        print("============================")

        print(
            f"Drive gateways: {layout.gateway_count}"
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

        print()


    def destroy_application_resources(self):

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


def main():

    parser = argparse.ArgumentParser(

        description=(

            "Navigate the filesystem as a "

            "three-dimensional environment."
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

    try:

        app = FileExplorerApp(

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

            "Unable to initialise the application: %s",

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