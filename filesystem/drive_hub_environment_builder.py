from models.drive_snapshot import DriveSnapshot

from models.drive_metadata import DriveMetadata

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.gateway_type import GatewayType

from layout.gateway_layout_item import GatewayLayoutItem

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DriveHubEnvironmentBuilder:

    def __init__(
        self,
        layout_engine
    ):

        self.layout_engine = layout_engine


    def build(
        self,
        snapshot
    ):

        if not isinstance(
            snapshot,
            DriveSnapshot
        ):

            raise TypeError(
                "Expected a drive snapshot."
            )

        gateway_items = self.create_gateway_items(
            snapshot
        )

        layout = self.layout_engine.create_layout(
            gateway_items=gateway_items
        )

        return layout


    def create_gateway_items(
        self,
        snapshot
    ):

        items = []

        for drive in snapshot.drives:

            item = self.create_drive_gateway(
                drive
            )

            items.append(
                item
            )

        return tuple(
            items
        )


    def create_drive_gateway(
        self,
        drive
    ):

        if not isinstance(
            drive,
            DriveMetadata
        ):

            raise TypeError(
                "Expected drive metadata."
            )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        visual_properties = GatewayVisualProperties(
            gateway_type=GatewayType.DRIVE
        )

        item = GatewayLayoutItem(

            metadata=metadata,

            visual_properties=visual_properties
        )

        return item