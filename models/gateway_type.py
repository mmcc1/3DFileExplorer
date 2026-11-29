from enum import Enum


class GatewayType(Enum):

    CHILD_DIRECTORY = "child_directory"

    PARENT_DIRECTORY = "parent_directory"

    DRIVE = "drive"

    DRIVE_HUB = "drive_hub"