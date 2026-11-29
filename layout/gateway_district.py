from dataclasses import dataclass

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_placement import GatewayPlacement

from models.gateway_type import GatewayType


@dataclass(frozen=True)
class GatewayDistrict:

    placements: tuple[GatewayPlacement, ...]

    bounds: EnvironmentBounds

    corridor_bounds: EnvironmentBounds

    connecting_street_bounds: EnvironmentBounds

    row_count: int


    @property
    def gateway_count(self):

        return len(
            self.placements
        )


    @property
    def parent_gateway(self):

        for placement in self.placements:

            if placement.gateway_type == GatewayType.PARENT_DIRECTORY:

                return placement

        return None

    @property
    def drive_hub_gateway(self):

        for placement in self.placements:

            if placement.gateway_type == GatewayType.DRIVE_HUB:

                return placement

        return None


    @property
    def return_gateway(self):

        return_gateway_types = (

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE_HUB
        )

        for placement in self.placements:

            if placement.gateway_type in return_gateway_types:

                return placement

        return None


    @property
    def has_return_gateway(self):

        return self.return_gateway is not None


    @property
    def child_gateways(self):

        placements = tuple(

            placement

            for placement in self.placements

            if placement.gateway_type == GatewayType.CHILD_DIRECTORY
        )

        return placements


    @property
    def drive_gateways(self):

        placements = tuple(

            placement

            for placement in self.placements

            if placement.gateway_type == GatewayType.DRIVE
        )

        return placements


    @property
    def width(self):

        return self.bounds.width


    @property
    def depth(self):

        return self.bounds.depth