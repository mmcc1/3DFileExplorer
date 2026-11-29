from dataclasses import dataclass

from models.gateway_metadata import GatewayMetadata

from spatial.gateway_visual_properties import GatewayVisualProperties


@dataclass(frozen=True)
class GatewayLayoutItem:

    metadata: GatewayMetadata

    visual_properties: GatewayVisualProperties