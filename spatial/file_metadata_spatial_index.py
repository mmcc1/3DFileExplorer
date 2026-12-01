#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

from dataclasses import dataclass

from layout.city_block import CityBlock
from layout.city_layout import CityLayout
from layout.file_placement import FilePlacement
from layout.positioned_city_block import PositionedCityBlock

from spatial.file_spatial_bounds import FileSpatialBounds


FileId = tuple[int, int]


@dataclass(frozen=True)
class IndexedFile:

    file_id: FileId

    local_placement: FilePlacement

    world_placement: FilePlacement

    bounds: FileSpatialBounds


    @property
    def block_index(self):

        return self.file_id[0]


    @property
    def file_index(self):

        return self.file_id[1]


    @property
    def metadata(self):

        return self.local_placement.metadata


    @property
    def visual_properties(self):

        return self.local_placement.visual_properties


    @property
    def local_position(self):

        return self.local_placement.position


    @property
    def world_position(self):

        return self.world_placement.position


@dataclass(frozen=True)
class IndexedCityBlock:

    block_index: int

    positioned_block: PositionedCityBlock

    bounds: FileSpatialBounds

    files: tuple[IndexedFile, ...]


    @property
    def file_count(self):

        return len(
            self.files
        )


    @property
    def position(self):

        return self.positioned_block.position


    def get_file_ids(self):

        return tuple(

            indexed_file.file_id

            for indexed_file in self.files
        )


class FileMetadataSpatialIndex:

    def __init__(
        self,
        city_layout
    ):

        if not isinstance(
            city_layout,
            CityLayout
        ):

            raise TypeError(
                "Expected a city layout."
            )

        self.city_layout = city_layout

        self._blocks = {}

        self._files = {}

        self.build_index()


    @property
    def block_count(self):

        return len(
            self._blocks
        )


    @property
    def file_count(self):

        return len(
            self._files
        )


    @property
    def is_empty(self):

        return (
            self.file_count == 0
        )


    @staticmethod
    def validate_block_index(
        block_index
    ):

        if (

            isinstance(block_index, bool)

            or not isinstance(block_index, int)

            or block_index < 0
        ):

            raise ValueError(
                "Block index must be a non-negative integer."
            )


    @staticmethod
    def validate_file_index(
        file_index
    ):

        if (

            isinstance(file_index, bool)

            or not isinstance(file_index, int)

            or file_index < 0
        ):

            raise ValueError(
                "File index must be a non-negative integer."
            )


    @classmethod
    def validate_file_id(
        cls,
        file_id
    ):

        if (

            not isinstance(file_id, tuple)

            or len(file_id) != 2
        ):

            raise ValueError(
                "File identifier must contain a block "
                "index and a file index."
            )

        block_index, file_index = file_id

        cls.validate_block_index(
            block_index
        )

        cls.validate_file_index(
            file_index
        )


    @staticmethod
    def validate_query(
        position,
        radius
    ):

        position = FileSpatialBounds.normalise_position(
            position
        )

        FileSpatialBounds.validate_finite_number(

            radius,

            "Query radius"
        )

        if radius < 0:

            raise ValueError(
                "Query radius must not be negative."
            )

        return (

            position,

            float(radius)
        )


    def build_index(self):

        blocks = {}

        files = {}

        registered_block_ids = set()

        for positioned_block in self.city_layout.blocks:

            if not isinstance(

                positioned_block,

                PositionedCityBlock
            ):

                raise TypeError(
                    "Expected a positioned city block."
                )

            if not isinstance(

                positioned_block.block,

                CityBlock
            ):

                raise TypeError(
                    "Expected a city block."
                )

            block_index = (
                positioned_block.block_index
            )

            self.validate_block_index(
                block_index
            )

            if block_index in registered_block_ids:

                raise ValueError(
                    f"Duplicate block index: {block_index}."
                )

            registered_block_ids.add(
                block_index
            )

            FileSpatialBounds.normalise_position(
                positioned_block.position
            )

            if positioned_block.file_count == 0:

                continue

            indexed_block = self.create_indexed_block(
                positioned_block
            )

            blocks[block_index] = indexed_block

            for indexed_file in indexed_block.files:

                files[indexed_file.file_id] = (
                    indexed_file
                )

        # Publish the completed index only after all
        # blocks and files have been validated.

        self._blocks = blocks

        self._files = files


    def create_indexed_block(
        self,
        positioned_block
    ):

        block_index = (
            positioned_block.block_index
        )

        local_placements = (
            positioned_block.block.files
        )

        for placement in local_placements:

            if not isinstance(
                placement,
                FilePlacement
            ):

                raise TypeError(
                    "Expected a file placement."
                )

            FileSpatialBounds.normalise_position(
                placement.position
            )

        world_placements = (
            positioned_block.get_world_file_placements()
        )

        if len(local_placements) != len(world_placements):

            raise ValueError(
                "Local and world placement counts do not agree."
            )

        indexed_files = []

        for file_index, placements in enumerate(

            zip(

                local_placements,

                world_placements,

                strict=True
            )
        ):

            local_placement, world_placement = (
                placements
            )

            file_id = (

                block_index,

                file_index
            )

            bounds = FileSpatialBounds.from_placement(
                world_placement
            )

            indexed_file = IndexedFile(

                file_id=file_id,

                local_placement=local_placement,

                world_placement=world_placement,

                bounds=bounds
            )

            indexed_files.append(
                indexed_file
            )

        block_bounds = FileSpatialBounds.combine(

            indexed_file.bounds

            for indexed_file in indexed_files
        )

        indexed_block = IndexedCityBlock(

            block_index=block_index,

            positioned_block=positioned_block,

            bounds=block_bounds,

            files=tuple(indexed_files)
        )

        return indexed_block


    def get_block_ids(self):

        return tuple(
            self._blocks.keys()
        )


    def get_file_ids(self):

        return tuple(
            self._files.keys()
        )


    def get_blocks(self):

        return tuple(
            self._blocks.values()
        )


    def get_files(self):

        return tuple(
            self._files.values()
        )


    def get_block(
        self,
        block_index
    ):

        self.validate_block_index(
            block_index
        )

        return self._blocks.get(
            block_index
        )


    def get_file(
        self,
        file_id
    ):

        self.validate_file_id(
            file_id
        )

        return self._files.get(
            file_id
        )


    def get_candidate_blocks(
        self,
        position,
        radius
    ):

        position, radius = self.validate_query(

            position,

            radius
        )

        return self.find_candidate_blocks(

            position=position,

            radius=radius
        )


    def find_candidate_blocks(
        self,
        position,
        radius
    ):

        candidates = []

        for indexed_block in self._blocks.values():

            if indexed_block.bounds.intersects_sphere(

                position=position,

                radius=radius
            ):

                candidates.append(
                    indexed_block
                )

        return tuple(
            candidates
        )


    def get_candidate_files(
        self,
        position,
        radius
    ):

        position, radius = self.validate_query(

            position,

            radius
        )

        candidate_blocks = self.find_candidate_blocks(

            position=position,

            radius=radius
        )

        candidates = []

        for indexed_block in candidate_blocks:

            for indexed_file in indexed_block.files:

                if indexed_file.bounds.intersects_sphere(

                    position=position,

                    radius=radius
                ):

                    candidates.append(
                        indexed_file
                    )

        return tuple(
            candidates
        )