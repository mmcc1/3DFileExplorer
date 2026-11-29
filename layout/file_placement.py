from dataclasses import dataclass

from models.file_metadata import FileMetadata

from spatial.file_visual_properties import FileVisualProperties


@dataclass(frozen=True)
class FilePlacement:

    metadata: FileMetadata

    visual_properties: FileVisualProperties

    position: tuple[float, float, float]


    @property
    def minimum_x(self):

        return (
            self.position[0]
            - self.visual_properties.width / 2
        )


    @property
    def maximum_x(self):

        return (
            self.position[0]
            + self.visual_properties.width / 2
        )


    @property
    def minimum_y(self):

        return (
            self.position[1]
            - self.visual_properties.depth / 2
        )


    @property
    def maximum_y(self):

        return (
            self.position[1]
            + self.visual_properties.depth / 2
        )


    @property
    def footprint(self):

        return (
            self.visual_properties.footprint
        )