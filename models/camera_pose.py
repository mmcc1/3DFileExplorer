from dataclasses import dataclass


@dataclass(frozen=True)
class CameraPose:

    position: tuple[float, float, float]

    orientation: tuple[float, float, float]