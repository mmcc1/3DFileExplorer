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

from models.environment_location import EnvironmentLocation


class Environment:

    def __init__(
        self,
        location: EnvironmentLocation,
        snapshot,
        layout,
        renderer,
        container
    ):

        if not isinstance(
            location,
            EnvironmentLocation
        ):

            raise TypeError(
                "Expected an environment location."
            )

        self._location = location

        self.snapshot = snapshot

        self.layout = layout

        self.renderer = renderer

        self.container = container

        self.destroyed = False

        self._destruction_started = False

        self._renderer_destroyed = False


    @property
    def location(self):

        return self._location


    @property
    def destruction_started(self):

        return self._destruction_started


    @property
    def is_materialised(self):

        if self.destruction_started:

            return False

        if self.destroyed:

            return False

        return (
            self.renderer.is_materialised
        )


    @property
    def is_visible(self):

        if not self.is_materialised:

            return False

        return not (
            self.container.isHidden()
        )


    def show(self):

        if not self.is_materialised:

            raise RuntimeError(
                "Cannot show an unmaterialised environment."
            )

        self.container.show()


    def hide(self):

        if self.destroyed:

            return

        self.container.hide()


    def get_directory_gateways(self):

        if not self.is_materialised:

            return ()

        gateways = (
            self.renderer.get_directory_gateways()
        )

        return gateways


    def destroy(self):

        if self.destroyed:

            return

        self._destruction_started = True

        # Hide the environment before releasing any of its
        # resources. A partially destroyed environment must
        # never become visible again.

        if not self.container.isEmpty():

            self.container.hide()

        # Retain ownership of the renderer and container
        # if renderer destruction fails.

        if not self._renderer_destroyed:

            self.renderer.destroy()

            self._renderer_destroyed = True

        # If container removal fails, subsequent attempts
        # only need to complete container removal.

        if not self.container.isEmpty():

            self.container.removeNode()

        self.destroyed = True