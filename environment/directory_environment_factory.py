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

from environment.directory_environment import (
    DirectoryEnvironment
)

from models.environment_location import EnvironmentLocation

from rendering.environment_renderer import EnvironmentRenderer


class DirectoryEnvironmentFactory:

    def __init__(
        self,
        directory_enumerator,
        environment_builder,
        renderer_factory=EnvironmentRenderer
    ):

        self.directory_enumerator = directory_enumerator

        self.environment_builder = environment_builder

        self.renderer_factory = renderer_factory

        self.logger = logging.getLogger(
            __name__
        )


    def create(
        self,
        parent,
        location
    ):

        self.validate_location(
            location
        )

        snapshot = self.directory_enumerator.enumerate(
            location.directory_path
        )

        layout = self.environment_builder.build(
            snapshot
        )

        container = None

        renderer = None

        try:

            container = parent.attachNewNode(
                "environment_container"
            )

            container.hide()

            renderer = self.renderer_factory(
                parent=container
            )

            renderer.create(
                layout
            )

            if not renderer.is_materialised:

                raise RuntimeError(
                    "Directory environment renderer was not materialised."
                )

            environment = DirectoryEnvironment(

                snapshot=snapshot,

                layout=layout,

                renderer=renderer,

                container=container
            )

        except Exception:

            self.cleanup_failed_creation(

                renderer=renderer,

                container=container
            )

            raise

        return environment


    @staticmethod
    def validate_location(
        location
    ):

        if not isinstance(
            location,
            EnvironmentLocation
        ):

            raise TypeError(
                "Expected an environment location."
            )

        if not location.is_directory:

            raise ValueError(
                "Expected a directory environment location."
            )


    def cleanup_failed_creation(
        self,
        renderer,
        container
    ):

        try:

            if renderer is not None:

                renderer.destroy()

        except Exception:

            self.logger.exception(
                "Failed to destroy partially constructed directory renderer."
            )

        finally:

            if container is not None:

                try:

                    container.removeNode()

                except Exception:

                    self.logger.exception(
                        "Failed to remove partially constructed directory container."
                    )