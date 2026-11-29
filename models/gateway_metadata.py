from dataclasses import dataclass

from models.gateway_type import GatewayType

from models.environment_location import EnvironmentLocation


@dataclass(frozen=True)
class GatewayMetadata:

    name: str

    destination_path: str | None

    gateway_type: GatewayType


    def __post_init__(self):

        if not isinstance(
            self.name,
            str
        ) or not self.name.strip():

            raise ValueError(
                "Gateway name cannot be empty."
            )

        if not isinstance(
            self.gateway_type,
            GatewayType
        ):

            raise ValueError(
                "Invalid gateway type."
            )

        if self.gateway_type == GatewayType.DRIVE_HUB:

            if self.destination_path is not None:

                raise ValueError(
                    "A drive hub gateway cannot have a destination path."
                )

        else:

            if not isinstance(
                self.destination_path,
                str
            ) or not self.destination_path.strip():

                raise ValueError(
                    "Gateway destination cannot be empty."
                )


    @property
    def destination_location(self):

        if self.gateway_type == GatewayType.DRIVE_HUB:

            location = EnvironmentLocation.drive_hub()

        else:

            location = EnvironmentLocation.directory(
                self.destination_path
            )

        return location


    @property
    def type_label(self):

        labels = {

            GatewayType.CHILD_DIRECTORY: "CHILD DIRECTORY",

            GatewayType.PARENT_DIRECTORY: "PARENT DIRECTORY",

            GatewayType.DRIVE: "DRIVE",

            GatewayType.DRIVE_HUB: "DRIVE HUB"
        }

        return labels[self.gateway_type]