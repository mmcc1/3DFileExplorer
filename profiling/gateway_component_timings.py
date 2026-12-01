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

from time import perf_counter


@dataclass
class ComponentTiming:

    operation_count: int = 0

    total_duration: float = 0.0

    minimum_duration: float = 0.0

    maximum_duration: float = 0.0


    def record(
        self,
        duration
    ):

        if self.operation_count == 0:

            self.minimum_duration = duration

            self.maximum_duration = duration

        else:

            self.minimum_duration = min(
                self.minimum_duration,
                duration
            )

            self.maximum_duration = max(
                self.maximum_duration,
                duration
            )

        self.operation_count += 1

        self.total_duration += duration


    @property
    def average_duration(self):

        if self.operation_count == 0:

            return 0.0

        return (

            self.total_duration

            / self.operation_count
        )


class GatewayComponentTimings:

    COMPONENT_NAMES = (

        "Pillars",

        "Header",

        "Signage",

        "Energy field",

        "Batched structures"
    )


    def __init__(self):

        self.timings = {}

        self.reset()


    def reset(self):

        self.timings.clear()

        for name in self.COMPONENT_NAMES:

            self.timings[name] = ComponentTiming()


    def measure(
        self,
        name,
        operation
    ):

        if name not in self.timings:

            raise ValueError(
                f"Unknown gateway component: {name}"
            )

        start = perf_counter()

        try:

            return operation()

        finally:

            duration = (

                perf_counter()

                - start
            )

            self.timings[name].record(
                duration
            )


    def get_timing(
        self,
        name
    ):

        return self.timings[name]


    @property
    def total_duration(self):

        return sum(

            timing.total_duration

            for timing in self.timings.values()
        )


    def print_statistics(self):

        print()

        print("GATEWAY COMPONENT CONSTRUCTION")

        print("==============================")

        for name in self.COMPONENT_NAMES:

            timing = self.get_timing(
                name
            )

            print()

            print(name)

            print("-" * len(name))

            print(
                f"Construction operations: "
                f"{timing.operation_count:,}"
            )

            print(
                f"Total duration: "
                f"{timing.total_duration:.6f} seconds"
            )

            print(
                f"Average duration: "
                f"{timing.average_duration * 1000:.3f} ms"
            )

            print(
                f"Minimum duration: "
                f"{timing.minimum_duration * 1000:.3f} ms"
            )

            print(
                f"Maximum duration: "
                f"{timing.maximum_duration * 1000:.3f} ms"
            )

        print()

        print(
            f"Total measured component duration: "
            f"{self.total_duration:.6f} seconds"
        )