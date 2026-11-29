from pathlib import Path

from spatial.file_visual_properties import FileVisualProperties


class FileVisualResolver:

    def __init__(
        self,
        size_scaler,
        type_palette
    ):

        self.size_scaler = size_scaler

        self.type_palette = type_palette


    def resolve(
        self,
        metadata
    ):

        width, depth, height = (
            self.size_scaler.calculate_dimensions(
                metadata.size_bytes
            )
        )

        extension = Path(
            metadata.name
        ).suffix

        colour = self.type_palette.get_colour(
            extension
        )

        visual_properties = FileVisualProperties(
            width=width,
            depth=depth,
            height=height,
            colour=colour
        )

        return visual_properties