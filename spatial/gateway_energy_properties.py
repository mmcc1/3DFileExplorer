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

import math

from dataclasses import dataclass


@dataclass(frozen=True)
class GatewayEnergyProperties:

    enabled: bool = True

    opacity: float = 0.25

    animation_speed: float = 1.0

    scan_line_density: float = 32.0

    scan_line_intensity: float = 0.25

    energy_band_intensity: float = 0.65

    energy_band_width: float = 0.035

    edge_intensity: float = 0.4

    pulse_intensity: float = 0.15

    chevron_intensity: float = 0.65


    def __post_init__(self):

        unit_interval_properties = {

            "opacity": self.opacity,

            "scan_line_intensity": self.scan_line_intensity,

            "energy_band_intensity": self.energy_band_intensity,

            "edge_intensity": self.edge_intensity,

            "pulse_intensity": self.pulse_intensity,

            "chevron_intensity": self.chevron_intensity
        }

        for name, value in unit_interval_properties.items():

            if not math.isfinite(value) or not 0 <= value <= 1:

                raise ValueError(
                    f"{name} must be between 0 and 1."
                )

        if (
            not math.isfinite(self.animation_speed)
            or self.animation_speed < 0
        ):

            raise ValueError(
                "Animation speed cannot be negative or non-finite."
            )

        if (
            not math.isfinite(self.scan_line_density)
            or self.scan_line_density <= 0
        ):

            raise ValueError(
                "Scan line density must be positive and finite."
            )

        if (
            not math.isfinite(self.energy_band_width)
            or not 0 < self.energy_band_width <= 0.5
        ):

            raise ValueError(
                "Energy band width must be greater than 0 "
                "and no greater than 0.5."
            )