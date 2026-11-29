from dataclasses import dataclass

from models.gateway_metadata import GatewayMetadata
from models.gateway_intersection import GatewayIntersection


@dataclass(frozen=True)
class GatewayCrossingEvent:

    metadata: GatewayMetadata

    intersection: GatewayIntersection

    world_position: tuple[float, float, float]