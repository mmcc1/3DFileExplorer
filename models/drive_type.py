from enum import Enum


class DriveType(Enum):

    UNKNOWN = "unknown"

    NO_ROOT_DIRECTORY = "no_root_directory"

    REMOVABLE = "removable"

    FIXED = "fixed"

    NETWORK = "network"

    OPTICAL = "optical"

    RAM_DISK = "ram_disk"


    @property
    def type_label(self):

        labels = {
            DriveType.UNKNOWN: "UNKNOWN",
            DriveType.NO_ROOT_DIRECTORY: "NO ROOT DIRECTORY",
            DriveType.REMOVABLE: "REMOVABLE",
            DriveType.FIXED: "FIXED",
            DriveType.NETWORK: "NETWORK",
            DriveType.OPTICAL: "OPTICAL",
            DriveType.RAM_DISK: "RAM DISK"
        }

        return labels[self]