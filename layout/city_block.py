from dataclasses import dataclass

from layout.file_placement import FilePlacement


@dataclass(frozen=True)
class CityBlock:

    block_index: int

    width: float

    depth: float

    files: tuple[FilePlacement, ...]


    @property
    def file_count(self):

        return len(
            self.files
        )


    @property
    def area(self):

        return (
            self.width
            * self.depth
        )


    @property
    def occupied_area(self):

        area = sum(
            placement.footprint
            for placement in self.files
        )

        return area


    @property
    def occupancy(self):

        return (
            self.occupied_area
            / self.area
        )