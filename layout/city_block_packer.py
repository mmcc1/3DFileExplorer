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
import math

from layout.city_block import CityBlock

from layout.file_placement import FilePlacement

from layout.city_packing_policy import CityPackingPolicy


class CityBlockPacker:

    def __init__(
        self,
        layout_properties,
        file_visual_resolver
    ):

        self.layout_properties = layout_properties

        self.file_visual_resolver = file_visual_resolver

    def pack(
        self,
        files
    ):

        ordered_files = self.order_files(
            files
        )

        if not ordered_files:

            return ()

        resolved_files = self.resolve_files(
            ordered_files
        )

        policy = self.layout_properties.packing_policy

        if policy == CityPackingPolicy.BALANCED:

            return self.pack_balanced(
                resolved_files
            )

        return self.pack_resolved_files(
            resolved_files
        )


    def pack_resolved_files(
        self,
        resolved_files
    ):

        if not resolved_files:

            return ()

        properties = self.layout_properties

        minimum_x = (
            -properties.block_width / 2
            + properties.block_padding
        )

        maximum_x = (
            properties.block_width / 2
            - properties.block_padding
        )

        minimum_y = (
            -properties.block_depth / 2
            + properties.block_padding
        )

        maximum_y = (
            properties.block_depth / 2
            - properties.block_padding
        )

        cursor_x = minimum_x

        cursor_y = minimum_y

        shelf_depth = 0.0

        block_index = 0

        blocks = []

        placements = []

        for metadata, visual_properties in resolved_files:

            width = visual_properties.width

            depth = visual_properties.depth

            # Start a new shelf when the file cannot
            # fit within the remaining horizontal space.

            if cursor_x + width > maximum_x:

                cursor_x = minimum_x

                cursor_y += (
                    shelf_depth
                    + properties.file_spacing
                )

                shelf_depth = 0.0

            # Finish the current block when the file
            # cannot fit within the remaining depth.

            if cursor_y + depth > maximum_y:

                block = self.create_block(
                    block_index,
                    placements
                )

                blocks.append(
                    block
                )

                block_index += 1

                placements = []

                cursor_x = minimum_x

                cursor_y = minimum_y

                shelf_depth = 0.0

            placement = self.create_placement(
                metadata=metadata,
                visual_properties=visual_properties,
                cursor_x=cursor_x,
                cursor_y=cursor_y
            )

            placements.append(
                placement
            )

            cursor_x += (
                width
                + properties.file_spacing
            )

            shelf_depth = max(
                shelf_depth,
                depth
            )

        if placements:

            block = self.create_block(
                block_index,
                placements
            )

            blocks.append(
                block
            )

        return tuple(
            blocks
        )


    def pack_balanced(
        self,
        resolved_files
    ):

        groups = self.distribute_files(
            resolved_files
        )

        packed_groups = []

        for group in groups:

            blocks = self.pack_resolved_files(
                group
            )

            packed_groups.append(
                blocks
            )

        blocks = self.interleave_blocks(
            packed_groups
        )

        return blocks


    def distribute_files(
        self,
        resolved_files
    ):

        group_count = min(
            4,
            len(resolved_files)
        )

        if group_count == 0:

            return ()

        groups = [

            []

            for _ in range(group_count)
        ]

        occupied_areas = [

            0.0

            for _ in range(group_count)
        ]

        # Allocate larger footprints first to reduce
        # the likelihood of unbalanced groups.

        ordered_files = sorted(
            resolved_files,
            key=lambda item: (
                -item[1].footprint,
                item[0].name.casefold(),
                item[0].name
            )
        )

        for metadata, visual_properties in ordered_files:

            group_index = min(
                range(group_count),
                key=lambda index: (
                    occupied_areas[index],
                    len(groups[index]),
                    index
                )
            )

            groups[group_index].append(
                (
                    metadata,
                    visual_properties
                )
            )

            occupied_areas[group_index] += (
                visual_properties.footprint
            )

        # Restore alphabetical ordering before
        # applying the existing shelf-packing algorithm.

        for group in groups:

            group.sort(
                key=lambda item: (
                    item[0].name.casefold(),
                    item[0].name
                )
            )

        return tuple(
            tuple(group)
            for group in groups
        )


    def interleave_blocks(
        self,
        packed_groups
    ):

        maximum_block_count = max(
            (
                len(group)
                for group in packed_groups
            ),
            default=0
        )

        blocks = []

        block_index = 0

        for group_block_index in range(
            maximum_block_count
        ):

            for group in packed_groups:

                if group_block_index >= len(group):

                    continue

                original_block = group[
                    group_block_index
                ]

                block = self.create_block(
                    block_index=block_index,
                    placements=original_block.files
                )

                blocks.append(
                    block
                )

                block_index += 1

        return tuple(
            blocks
        )


    def order_files(
        self,
        files
    ):

        ordered_files = sorted(
            files,
            key=lambda metadata: (
                metadata.name.casefold(),
                metadata.name
            )
        )

        return ordered_files


    def resolve_files(
        self,
        files
    ):

        resolved_files = []

        for metadata in files:

            visual_properties = (
                self.file_visual_resolver.resolve(
                    metadata
                )
            )

            self.validate_file_dimensions(
                metadata,
                visual_properties
            )

            resolved_files.append(
                (
                    metadata,
                    visual_properties
                )
            )

        return resolved_files


    def validate_file_dimensions(
        self,
        metadata,
        visual_properties
    ):

        dimensions = (
            visual_properties.width,
            visual_properties.depth,
            visual_properties.height
        )

        for dimension in dimensions:

            if not math.isfinite(dimension) or dimension <= 0:

                raise ValueError(
                    f"Invalid file dimensions: {metadata.name}"
                )

        properties = self.layout_properties

        if visual_properties.width > properties.usable_block_width:

            raise ValueError(
                f"File exceeds usable block width: "
                f"{metadata.name}"
            )

        if visual_properties.depth > properties.usable_block_depth:

            raise ValueError(
                f"File exceeds usable block depth: "
                f"{metadata.name}"
            )


    def create_placement(
        self,
        metadata,
        visual_properties,
        cursor_x,
        cursor_y
    ):

        centre_x = (
            cursor_x
            + visual_properties.width / 2
        )

        centre_y = (
            cursor_y
            + visual_properties.depth / 2
        )

        placement = FilePlacement(
            metadata=metadata,
            visual_properties=visual_properties,
            position=(
                centre_x,
                centre_y,
                0.0
            )
        )

        return placement


    def create_block(
        self,
        block_index,
        placements
    ):

        properties = self.layout_properties

        block = CityBlock(
            block_index=block_index,
            width=properties.block_width,
            depth=properties.block_depth,
            files=tuple(placements)
        )

        return block