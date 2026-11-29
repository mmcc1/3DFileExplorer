import math

from dataclasses import dataclass


@dataclass(frozen=True)
class DriveSignageVisualProperties:

    high_utilisation_threshold: float = 80.0

    critical_utilisation_threshold: float = 95.0

    normal_utilisation_colour: tuple = (
        34, 184, 207
    )

    high_utilisation_colour: tuple = (
        234, 179, 8
    )

    critical_utilisation_colour: tuple = (
        239, 68, 68
    )

    utilisation_background_colour: tuple = (
        48, 40, 61
    )


    def __post_init__(self):

        thresholds = (

            self.high_utilisation_threshold,

            self.critical_utilisation_threshold
        )

        for threshold in thresholds:

            self.validate_percentage(
                threshold
            )

        if (
            self.high_utilisation_threshold
            >= self.critical_utilisation_threshold
        ):

            raise ValueError(
                "High utilisation threshold must be "
                "below the critical threshold."
            )

        colour_names = (

            "normal_utilisation_colour",

            "high_utilisation_colour",

            "critical_utilisation_colour",

            "utilisation_background_colour"
        )

        for name in colour_names:

            colour = tuple(
                getattr(self, name)
            )

            self.validate_colour(
                colour
            )

            object.__setattr__(
                self,
                name,
                colour
            )


    @staticmethod
    def validate_percentage(
        percentage
    ):

        if type(percentage) not in (
            int,
            float
        ):

            raise ValueError(
                "Utilisation percentage must be numeric."
            )

        if not math.isfinite(percentage):

            raise ValueError(
                "Utilisation percentage must be finite."
            )

        if not 0.0 <= percentage <= 100.0:

            raise ValueError(
                "Utilisation percentage must be "
                "between zero and one hundred."
            )


    @staticmethod
    def validate_colour(
        colour
    ):

        if len(colour) != 3:

            raise ValueError(
                "Signage colour requires three RGB components."
            )

        for component in colour:

            if type(component) is not int:

                raise ValueError(
                    "RGB components must be integers."
                )

            if not 0 <= component <= 255:

                raise ValueError(
                    "RGB components must be between "
                    "zero and 255."
                )


    def get_utilisation_colour(
        self,
        percentage
    ):

        self.validate_percentage(
            percentage
        )

        if percentage >= self.critical_utilisation_threshold:

            return self.critical_utilisation_colour

        if percentage >= self.high_utilisation_threshold:

            return self.high_utilisation_colour

        return self.normal_utilisation_colour