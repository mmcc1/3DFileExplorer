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

from layout.positioned_city_block import PositionedCityBlock

from rendering.batched_file_monoliths import BatchedFileMonoliths


class CityBlockRenderer:

    def __init__(
        self,
        parent,
        positioned_block,
        surface_brightness=0.08,
        edge_thickness=2.0
    ):

        if not isinstance(
            positioned_block,
            PositionedCityBlock
        ):

            raise TypeError(
                "Expected a positioned city block."
            )

        if len(positioned_block.position) != 3:

            raise ValueError(
                "Block position must contain three coordinates."
            )

        if not all(

            math.isfinite(coordinate)

            for coordinate in positioned_block.position
        ):

            raise ValueError(
                "Block position coordinates must be finite."
            )

        self.parent = parent

        self.positioned_block = positioned_block

        self.surface_brightness = surface_brightness

        self.edge_thickness = edge_thickness

        self.node = None

        self.file_batch = None

        self.create()


    @property
    def block(self):

        return self.positioned_block.block


    @property
    def block_index(self):

        return self.positioned_block.block_index


    @property
    def grid_x(self):

        return self.positioned_block.grid_x


    @property
    def grid_y(self):

        return self.positioned_block.grid_y


    @property
    def position(self):

        return self.positioned_block.position


    @property
    def bounds(self):

        return self.positioned_block.bounds


    @property
    def file_count(self):

        return self.positioned_block.file_count


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()

            and self.file_batch is not None

            and self.file_batch.is_materialised
        )


    @property
    def is_visible(self):

        return (

            self.is_materialised

            and not self.node.isHidden()

            and not self.file_batch.node.isHidden()
        )


    @property
    def surface_vertex_count(self):

        if self.file_batch is None:

            return 0

        return self.file_batch.surface_vertex_count


    @property
    def edge_vertex_count(self):

        if self.file_batch is None:

            return 0

        return self.file_batch.edge_vertex_count


    @property
    def triangle_count(self):

        if self.file_batch is None:

            return 0

        return self.file_batch.triangle_count


    @property
    def edge_count(self):

        if self.file_batch is None:

            return 0

        return self.file_batch.edge_count


    @property
    def geometry_node_count(self):

        if self.file_batch is None:

            return 0

        return self.file_batch.geometry_node_count


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            f"city_block_{self.block_index}"
        )

        try:

            self.node.setPos(
                *self.position
            )

            self.create_file_batch()

        except Exception:

            self.destroy()

            raise


    def create_file_batch(self):

        # File placements remain relative to the block.
        # The block node supplies the environment translation.

        self.file_batch = BatchedFileMonoliths(
            parent=self.node,
            placements=self.block.files,
            surface_brightness=self.surface_brightness,
            edge_thickness=self.edge_thickness
        )


    def show(self):

        if self.is_materialised:

            self.node.show()

            self.file_batch.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        try:

            if self.file_batch is not None:

                self.file_batch.destroy()

        finally:

            self.file_batch = None

            if self.node is not None:

                self.node.removeNode()

            self.node = None