from dataclasses import dataclass

from models.gateway_crossing_direction import GatewayCrossingDirection


@dataclass(frozen=True)
class GatewayIntersection:

    position: tuple[float, float, float]

    direction: GatewayCrossingDirection

    segment_fraction: float