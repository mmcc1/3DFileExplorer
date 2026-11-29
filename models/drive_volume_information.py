from dataclasses import dataclass


@dataclass(frozen=True)
class DriveVolumeInformation:

    volume_label: str

    filesystem_name: str

    serial_number: int

    maximum_component_length: int

    filesystem_flags: int


    def __post_init__(self):

        if not isinstance(
            self.volume_label,
            str
        ):

            raise ValueError(
                "Invalid volume label."
            )

        if not isinstance(
            self.filesystem_name,
            str
        ) or not self.filesystem_name.strip():

            raise ValueError(
                "Invalid filesystem name."
            )

        properties = {

            "serial_number": self.serial_number,

            "maximum_component_length": (
                self.maximum_component_length
            ),

            "filesystem_flags": self.filesystem_flags
        }

        for name, value in properties.items():

            if type(value) is not int:

                raise ValueError(
                    f"Invalid {name}."
                )

            if not 0 <= value <= 0xFFFFFFFF:

                raise ValueError(
                    f"{name} is outside the DWORD range."
                )


    @property
    def has_volume_label(self):

        return bool(
            self.volume_label.strip()
        )


    @property
    def formatted_serial_number(self):

        serial_number = (
            f"{self.serial_number:08X}"
        )

        return (
            f"{serial_number[:4]}-"
            f"{serial_number[4:]}"
        )