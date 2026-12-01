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

from environment.environment import Environment

from models.environment_location import EnvironmentLocation

from models.directory_snapshot import DirectorySnapshot

from layout.environment_layout import EnvironmentLayout

from rendering.environment_renderer import EnvironmentRenderer


class DirectoryEnvironment(Environment):

    def __init__(
        self,
        snapshot: DirectorySnapshot,
        layout: EnvironmentLayout,
        renderer: EnvironmentRenderer,
        container
    ):

        location = EnvironmentLocation.directory(
            snapshot.directory_path
        )

        super().__init__(

            location=location,

            snapshot=snapshot,

            layout=layout,

            renderer=renderer,

            container=container
        )


    @property
    def directory_path(self):

        return (
            self.snapshot.directory_path
        )