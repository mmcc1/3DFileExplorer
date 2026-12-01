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

from environment.drive_hub_environment import (
    DriveHubEnvironment
)

from models.environment_location import EnvironmentLocation

from rendering.drive_hub_renderer import DriveHubRenderer


class DriveHubEnvironmentFactory:

    def __init__(
        self,
        drive_enumerator,
        environment_builder,
        drive_information_provider=None,
        renderer_factory=DriveHubRenderer
    ):

        self.drive_enumerator = drive_enumerator

        self.environment_builder = environment_builder

        self.drive_information_provider = (
            drive_information_provider
        )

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

        snapshot = self.drive_enumerator.enumerate()

        if self.drive_information_provider is not None:

            snapshot = (
                self.drive_information_provider.enrich_snapshot(
                    snapshot
                )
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
                    "Drive hub environment renderer was not materialised."
                )

            environment = DriveHubEnvironment(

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

        if not location.is_drive_hub:

            raise ValueError(
                "Expected a drive hub environment location."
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
                "Failed to destroy partially constructed drive hub renderer."
            )

        finally:

            if container is not None:

                try:

                    container.removeNode()

                except Exception:

                    self.logger.exception(
                        "Failed to remove partially constructed drive hub container."
                    )