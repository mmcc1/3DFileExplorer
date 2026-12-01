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

import logging

from filesystem.directory_enumerator import DirectoryEnumerator

from environment.environment_manager import EnvironmentManager

from environment.directory_environment_factory import (
    DirectoryEnvironmentFactory
)

from models.environment_type import EnvironmentType

from models.environment_location import EnvironmentLocation

from rendering.environment_renderer import EnvironmentRenderer


class DirectoryEnvironmentManager(EnvironmentManager):

    def __init__(
        self,
        parent,
        directory_enumerator,
        environment_builder,
        renderer_factory=EnvironmentRenderer
    ):

        self.directory_enumerator = (
            directory_enumerator
        )

        self.environment_builder = (
            environment_builder
        )

        self.renderer_factory = renderer_factory

        self.directory_factory = DirectoryEnvironmentFactory(

            directory_enumerator=directory_enumerator,

            environment_builder=environment_builder,

            renderer_factory=renderer_factory
        )

        super().__init__(

            parent=parent,

            factories={

                EnvironmentType.DIRECTORY: self.directory_factory
            }
        )

        self.logger = logging.getLogger(
            __name__
        )

        self.directory_factory.logger = self.logger

        self.node.setName(
            "directory_environments"
        )


    @property
    def active_directory_path(self):

        location = self.active_location

        if location is None:

            return None

        return location.directory_path


    def create_directory_location(
        self,
        directory_path
    ):

        # Use the same lexical path normalisation as
        # directory enumeration without accessing the filesystem.

        enumerator = DirectoryEnumerator()

        path = enumerator.normalise_path(
            directory_path
        )

        location = EnvironmentLocation.directory(
            str(path)
        )

        return location


    def load_directory(
        self,
        directory_path
    ):

        self.ensure_available()

        self.ensure_no_pending_replacement()

        location = self.create_directory_location(
            directory_path
        )

        environment = self.load_environment(
            location
        )

        return environment


    def prepare_directory(
        self,
        directory_path
    ):

        self.ensure_available()

        self.ensure_no_pending_replacement()

        location = self.create_directory_location(
            directory_path
        )

        environment = self.prepare_environment(
            location
        )

        return environment


    def reload_directory(self):

        environment = self.reload_environment()

        return environment


    def create_environment(
        self,
        directory_path
    ):

        self.ensure_available()

        # The inherited manager supplies an EnvironmentLocation.
        # Existing callers may still supply a directory path.

        if isinstance(
            directory_path,
            EnvironmentLocation
        ):

            location = directory_path

        else:

            location = self.create_directory_location(
                directory_path
            )

        environment = super().create_environment(
            location
        )

        return environment