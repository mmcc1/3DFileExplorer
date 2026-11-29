import math

from dataclasses import dataclass
from layout.city_packing_policy import CityPackingPolicy


@dataclass(frozen=True)
class CityLayoutProperties:

    block_width: float = 40.0

    block_depth: float = 40.0

    block_padding: float = 2.0

    file_spacing: float = 2.0

    street_width: float = 8.0
    
    packing_policy: CityPackingPolicy = CityPackingPolicy.COMPACT


    def __post_init__(self):

        if not isinstance(
            self.packing_policy,
            CityPackingPolicy
        ):

            raise ValueError(
                "Invalid city packing policy."
            )

        properties = {

            "block_width": self.block_width,

            "block_depth": self.block_depth,

            "block_padding": self.block_padding,

            "file_spacing": self.file_spacing,

            "street_width": self.street_width
        }

        for name, value in properties.items():

            if not math.isfinite(value) or value <= 0:

                raise ValueError(
                    f"{name} must be positive and finite."
                )

        if self.block_padding * 2 >= self.block_width:

            raise ValueError(
                "Block padding leaves no usable width."
            )

        if self.block_padding * 2 >= self.block_depth:

            raise ValueError(
                "Block padding leaves no usable depth."
            )


    @property
    def usable_block_width(self):

        return (
            self.block_width
            - self.block_padding * 2
        )


    @property
    def usable_block_depth(self):

        return (
            self.block_depth
            - self.block_padding * 2
        )


    @property
    def block_pitch_x(self):

        return (
            self.block_width
            + self.street_width
        )


    @property
    def block_pitch_y(self):

        return (
            self.block_depth
            + self.street_width
        )