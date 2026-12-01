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

from dataclasses import dataclass

from models.environment_location import EnvironmentLocation

from models.gateway_arrival import GatewayArrival


@dataclass(frozen=True)
class EnvironmentTransitionResult:

    successful: bool

    previous_location: EnvironmentLocation | None = None

    destination_location: EnvironmentLocation | None = None

    active_location: EnvironmentLocation | None = None

    arrival: GatewayArrival | None = None

    rejected: bool = False

    recovery_failed: bool = False

    destination_committed: bool = False

    error_message: str | None = None

    recovery_errors: tuple[str, ...] = ()


    @property
    def failed(self):

        return (
            not self.successful
            and not self.rejected
        )


    @property
    def used_fallback_arrival(self):

        if self.arrival is None:

            return False

        return self.arrival.is_fallback