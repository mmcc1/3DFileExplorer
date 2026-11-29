import math


class FileSizeScaler:

    def __init__(
        self,
        minimum_width=1.5,
        maximum_width=10.0,
        growth_factor=0.75,
        reference_size_bytes=1024,
        height_ratio=2.0
    ):

        if minimum_width <= 0:

            raise ValueError(
                "Minimum width must be positive."
            )

        if maximum_width < minimum_width:

            raise ValueError(
                "Maximum width cannot be less than minimum width."
            )

        if growth_factor <= 0:

            raise ValueError(
                "Growth factor must be positive."
            )

        if reference_size_bytes <= 0:

            raise ValueError(
                "Reference file size must be positive."
            )

        if height_ratio <= 0:

            raise ValueError(
                "Height ratio must be positive."
            )

        self.minimum_width = minimum_width

        self.maximum_width = maximum_width

        self.growth_factor = growth_factor

        self.reference_size_bytes = reference_size_bytes

        self.height_ratio = height_ratio


    def calculate_width(
        self,
        size_bytes
    ):

        if size_bytes < 0:

            raise ValueError(
                "File size cannot be negative."
            )

        normalised_size = (
            size_bytes / self.reference_size_bytes
        )

        logarithmic_size = math.log10(
            1 + normalised_size
        )

        width = (
            self.minimum_width
            + logarithmic_size * self.growth_factor
        )

        width = min(
            width,
            self.maximum_width
        )

        return width


    def calculate_dimensions(
        self,
        size_bytes
    ):

        width = self.calculate_width(
            size_bytes
        )

        depth = width

        height = (
            width * self.height_ratio
        )

        return (
            width,
            depth,
            height
        )