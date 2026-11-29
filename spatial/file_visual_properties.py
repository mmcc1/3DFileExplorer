from dataclasses import dataclass


@dataclass(frozen=True)
class FileVisualProperties:

    width: float

    depth: float

    height: float

    colour: tuple[float, float, float, float]


    @property
    def dimensions(self):

        return (
            self.width,
            self.depth,
            self.height
        )


    @property
    def footprint(self):

        return (
            self.width * self.depth
        )


    @property
    def volume(self):

        return (
            self.width
            * self.depth
            * self.height
        )