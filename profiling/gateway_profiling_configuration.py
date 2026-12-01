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


@dataclass(frozen=True)
class GatewayProfilingConfiguration:

    include_structure: bool = True

    include_signage: bool = True

    include_energy: bool = True


    def __post_init__(self):

        properties = {

            "include_structure": self.include_structure,

            "include_signage": self.include_signage,

            "include_energy": self.include_energy
        }

        for name, value in properties.items():

            if not isinstance(value, bool):

                raise ValueError(
                    f"{name} must be boolean."
                )


    @classmethod
    def from_mode(
        cls,
        mode
    ):

        configurations = {

            "baseline": cls(
                include_structure=True,
                include_signage=True,
                include_energy=True
            ),

            "no-signage": cls(
                include_structure=True,
                include_signage=False,
                include_energy=True
            ),

            "no-energy": cls(
                include_structure=True,
                include_signage=True,
                include_energy=False
            ),

            "structure-only": cls(
                include_structure=True,
                include_signage=False,
                include_energy=False
            ),

            "logical-only": cls(
                include_structure=False,
                include_signage=False,
                include_energy=False
            )
        }

        if mode not in configurations:

            raise ValueError(
                f"Unknown gateway profiling mode: {mode}"
            )

        return configurations[mode]


    @classmethod
    def available_modes(cls):

        return (

            "baseline",

            "no-signage",

            "no-energy",

            "structure-only",

            "logical-only"
        )