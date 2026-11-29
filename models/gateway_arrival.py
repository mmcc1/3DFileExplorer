from dataclasses import dataclass

from layout.gateway_placement import GatewayPlacement


@dataclass(frozen=True)
class GatewayArrival:

    position: tuple[float, float, float]

    orientation: tuple[float, float, float]

    reciprocal_gateway: GatewayPlacement | None = None


    @property
    def is_fallback(self):

        return (
            self.reciprocal_gateway is None
        )


    @property
    def has_reciprocal_gateway(self):

        return (
            self.reciprocal_gateway is not None
        )