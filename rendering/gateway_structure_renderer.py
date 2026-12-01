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

from layout.gateway_district import GatewayDistrict
from layout.gateway_placement import GatewayPlacement

from rendering.batched_gateway_structures import BatchedGatewayStructures


class GatewayStructureRenderer:

    def __init__(
        self,
        parent,
        gateway_district
    ):

        if not isinstance(
            gateway_district,
            GatewayDistrict
        ):

            raise TypeError(
                "Expected a gateway district."
            )

        self.parent = parent

        self.gateway_district = gateway_district

        self.node = None

        self._batches = {}

        self._batch_groups = self.create_batch_groups()

        self.create()


    def create_batch_groups(self):

        groups = {}

        for placement in self.gateway_district.placements:

            self.validate_placement(
                placement
            )

            batch_key = self.get_batch_key(
                placement
            )

            if batch_key not in groups:

                groups[batch_key] = []

            groups[batch_key].append(
                placement
            )

        groups = {

            key: tuple(placements)

            for key, placements in groups.items()
        }

        return groups


    def validate_placement(
        self,
        placement
    ):

        if not isinstance(
            placement,
            GatewayPlacement
        ):

            raise TypeError(
                "Expected a gateway placement."
            )

        if len(placement.position) != 3:

            raise ValueError(
                "Gateway position must contain three coordinates."
            )

        if not all(

            math.isfinite(coordinate)

            for coordinate in placement.position
        ):

            raise ValueError(
                "Gateway position coordinates must be finite."
            )

        if not math.isfinite(
            placement.heading
        ):

            raise ValueError(
                "Gateway heading must be finite."
            )

        edge_thickness = (
            placement.visual_properties.edge_thickness
        )

        if (

            not math.isfinite(edge_thickness)

            or edge_thickness <= 0
        ):

            raise ValueError(
                "Edge thickness must be positive and finite."
            )


    def get_batch_key(
        self,
        placement
    ):

        row_position = placement.position[1]

        edge_thickness = (
            placement.visual_properties.edge_thickness
        )

        key = (

            row_position,

            edge_thickness
        )

        return key


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()

            and self.batch_renderer_count == self.batch_count

            and all(

                batch.is_materialised

                for batch in self._batches.values()
            )
        )


    @property
    def is_visible(self):

        return (

            self.is_materialised

            and not self.node.isHidden()
        )


    @property
    def gateway_count(self):

        return self.gateway_district.gateway_count


    @property
    def batch_count(self):

        return len(
            self._batch_groups
        )


    @property
    def batch_renderer_count(self):

        return len(
            self._batches
        )


    @property
    def materialised_gateway_count(self):

        count = sum(

            batch.gateway_count

            for batch in self._batches.values()

            if batch.is_materialised
        )

        return count


    @property
    def visible_batch_count(self):

        count = sum(

            1

            for batch in self._batches.values()

            if self.is_batch_visible(batch)
        )

        return count


    @property
    def visible_gateway_count(self):

        count = sum(

            batch.gateway_count

            for batch in self._batches.values()

            if self.is_batch_visible(batch)
        )

        return count


    def is_batch_visible(
        self,
        batch
    ):

        return (

            batch.is_materialised

            and not batch.node.isHidden()
        )


    @property
    def surface_vertex_count(self):

        count = sum(

            batch.surface_vertex_count

            for batch in self._batches.values()
        )

        return count


    @property
    def edge_vertex_count(self):

        count = sum(

            batch.edge_vertex_count

            for batch in self._batches.values()
        )

        return count


    @property
    def triangle_count(self):

        count = sum(

            batch.triangle_count

            for batch in self._batches.values()
        )

        return count


    @property
    def edge_count(self):

        count = sum(

            batch.edge_count

            for batch in self._batches.values()
        )

        return count


    @property
    def geometry_node_count(self):

        count = sum(

            batch.geometry_node_count

            for batch in self._batches.values()
        )

        return count


    def get_batch_keys(self):

        return tuple(
            self._batch_groups.keys()
        )


    def get_batches(self):

        return tuple(
            self._batches.values()
        )


    def get_batch(
        self,
        batch_key
    ):

        return self._batches.get(
            batch_key
        )


    def get_batch_placements(
        self,
        batch_key
    ):

        return self._batch_groups.get(
            batch_key,
            ()
        )


    def create(self):

        self.destroy()

        self.node = self.parent.attachNewNode(
            "gateway_structure_renderer"
        )

        try:

            self.create_batches()

        except Exception:

            self.destroy()

            raise


    def create_batches(self):

        for batch_key, placements in self._batch_groups.items():

            batch = self.create_batch(
                placements
            )

            self._batches[batch_key] = batch


    def create_batch(
        self,
        placements
    ):

        # Gateway placements already contain environment-relative
        # positions and headings. The batch applies these directly.

        batch = BatchedGatewayStructures(
            parent=self.node,
            placements=placements
        )

        return batch


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy(self):

        first_error = None

        try:

            for batch in self._batches.values():

                try:

                    batch.destroy()

                except Exception as error:

                    # Continue releasing the remaining batches
                    # even if an individual batch fails.

                    if first_error is None:

                        first_error = error

        finally:

            self._batches.clear()

            if self.node is not None:

                self.node.removeNode()

            self.node = None

        if first_error is not None:

            raise first_error