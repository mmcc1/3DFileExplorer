from dataclasses import dataclass

from models.drive_metadata import DriveMetadata

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType


@dataclass(frozen=True)
class DriveGatewayMetadata(GatewayMetadata):

    drive_metadata: DriveMetadata


    def __post_init__(self):

        super().__post_init__()

        if not isinstance(
            self.drive_metadata,
            DriveMetadata
        ):

            raise TypeError(
                "Invalid drive metadata."
            )

        if self.gateway_type != GatewayType.DRIVE:

            raise ValueError(
                "Drive gateway metadata requires "
                "the drive gateway type."
            )

        if self.destination_path != (
            self.drive_metadata.absolute_path
        ):

            raise ValueError(
                "Gateway destination does not match "
                "the drive root path."
            )

        if self.name != self.drive_metadata.display_name:

            raise ValueError(
                "Gateway name does not match "
                "the drive display name."
            )


    @classmethod
    def from_drive(
        cls,
        drive_metadata
    ):

        if not isinstance(
            drive_metadata,
            DriveMetadata
        ):

            raise TypeError(
                "Expected drive metadata."
            )

        metadata = cls(

            name=drive_metadata.display_name,

            destination_path=drive_metadata.absolute_path,

            gateway_type=GatewayType.DRIVE,

            drive_metadata=drive_metadata
        )

        return metadata