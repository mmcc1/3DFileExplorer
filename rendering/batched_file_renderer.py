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

from layout.city_layout import CityLayout

from rendering.city_block_renderer import CityBlockRenderer

from spatial.file_metadata_policy import FileMetadataPolicy


class BatchedFileRenderer:

    def __init__(
        self,
        parent,
        city_layout,
        surface_brightness=0.08,
        edge_thickness=2.0,
        enable_dynamic_metadata=False,
        file_metadata_policy=None
    ):

        if not isinstance(
            city_layout,
            CityLayout
        ):

            raise TypeError(
                "Expected a city layout."
            )

        if (

            not math.isfinite(surface_brightness)

            or not 0.0 <= surface_brightness <= 1.0
        ):

            raise ValueError(
                "Surface brightness must be between zero and one."
            )

        if (

            not math.isfinite(edge_thickness)

            or edge_thickness <= 0
        ):

            raise ValueError(
                "Edge thickness must be positive and finite."
            )

        if not isinstance(
            enable_dynamic_metadata,
            bool
        ):

            raise ValueError(
                "Enable dynamic metadata must be a boolean."
            )

        if file_metadata_policy is None:

            file_metadata_policy = FileMetadataPolicy()

        if not isinstance(
            file_metadata_policy,
            FileMetadataPolicy
        ):

            raise TypeError(
                "Expected a file metadata policy."
            )

        self.parent = parent

        self.city_layout = city_layout

        self.surface_brightness = surface_brightness

        self.edge_thickness = edge_thickness

        self.enable_dynamic_metadata = (
            enable_dynamic_metadata
        )

        self.file_metadata_policy = (
            file_metadata_policy
        )

        self.file_metadata_manager = None

        self._destruction_started = False

        self.node = None

        self._block_renderers = {}

        self.validate_block_indices()

        self.create()


    def validate_block_indices(self):

        indices = set()

        for block in self.city_layout.blocks:

            block_index = block.block_index

            if block_index in indices:

                raise ValueError(
                    f"Duplicate city block index: {block_index}"
                )

            indices.add(
                block_index
            )


    @property
    def is_materialised(self):

        return (

            self.node is not None

            and not self.node.isEmpty()

            and self.block_renderer_count == self.block_count

            and all(

                renderer.is_materialised

                for renderer in self._block_renderers.values()
            )
        )


    @property
    def is_visible(self):

        return (

            self.is_materialised

            and not self.node.isHidden()
        )


    @property
    def block_count(self):

        return self.city_layout.block_count


    @property
    def file_count(self):

        return self.city_layout.file_count


    @property
    def block_renderer_count(self):

        return len(
            self._block_renderers
        )


    @property
    def materialised_file_count(self):

        count = sum(

            renderer.file_count

            for renderer in self._block_renderers.values()

            if renderer.is_materialised
        )

        return count


    @property
    def visible_block_count(self):

        count = sum(

            1

            for renderer in self._block_renderers.values()

            if renderer.is_visible
        )

        return count


    @property
    def surface_vertex_count(self):

        count = sum(

            renderer.surface_vertex_count

            for renderer in self._block_renderers.values()
        )

        return count


    @property
    def edge_vertex_count(self):

        count = sum(

            renderer.edge_vertex_count

            for renderer in self._block_renderers.values()
        )

        return count


    @property
    def triangle_count(self):

        count = sum(

            renderer.triangle_count

            for renderer in self._block_renderers.values()
        )

        return count


    @property
    def edge_count(self):

        count = sum(

            renderer.edge_count

            for renderer in self._block_renderers.values()
        )

        return count


    @property
    def geometry_node_count(self):

        count = sum(

            renderer.geometry_node_count

            for renderer in self._block_renderers.values()
        )

        return count


    @property
    def uses_dynamic_file_metadata(self):

        return self.enable_dynamic_metadata


    @property
    def resident_metadata_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.resident_metadata_count
        )


    @property
    def materialised_metadata_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.materialised_metadata_count
        )


    @property
    def visible_metadata_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.visible_metadata_count
        )


    @property
    def metadata_geometry_node_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.geometry_node_count
        )


    @property
    def metadata_vertex_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.vertex_count
        )


    @property
    def metadata_triangle_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.triangle_count
        )


    @property
    def metadata_texture_count(self):

        if self.file_metadata_manager is None:

            return 0

        return (
            self.file_metadata_manager.texture_count
        )


    @property
    def metadata_statistics(self):

        if self.file_metadata_manager is None:

            return None

        return (
            self.file_metadata_manager.statistics
        )


    @property
    def total_geometry_node_count(self):

        return (

            self.geometry_node_count

            + self.metadata_geometry_node_count
        )


    def get_block_renderers(self):

        return tuple(
            self._block_renderers.values()
        )


    def get_block_renderer(
        self,
        block_index
    ):

        return self._block_renderers.get(
            block_index
        )


    def create(self):

        self.destroy()

        self._destruction_started = False

        self.node = self.parent.attachNewNode(
            "batched_file_renderer"
        )

        try:

            self.create_block_renderers()

            if self.uses_dynamic_file_metadata:

                self.create_file_metadata_manager()

        except Exception:

            self.destroy()

            raise


    def create_block_renderers(self):

        for positioned_block in self.city_layout.blocks:

            renderer = self.create_block_renderer(
                positioned_block
            )

            self._block_renderers[
                positioned_block.block_index
            ] = renderer


    def create_block_renderer(
        self,
        positioned_block
    ):

        renderer = CityBlockRenderer(
            parent=self.node,
            positioned_block=positioned_block,
            surface_brightness=self.surface_brightness,
            edge_thickness=self.edge_thickness
        )

        return renderer


    def create_file_metadata_manager(self):

        if not self.uses_dynamic_file_metadata:

            return

        if self._destruction_started:

            raise RuntimeError(
                "Cannot create a metadata manager "
                "during renderer destruction."
            )

        if self.file_metadata_manager is not None:

            return

        # Deferred import avoids the circular dependency
        # introduced by manager-side renderer validation.

        from rendering.file_metadata_manager import (
            FileMetadataManager
        )

        self.file_metadata_manager = FileMetadataManager(

            file_renderer=self,

            policy=self.file_metadata_policy
        )


    def update_file_metadata(
        self,
        camera,
        current_time
    ):

        if self._destruction_started:

            return None

        if self.file_metadata_manager is None:

            return None

        if not self.is_visible:

            return None

        # The spatial index contains positions relative
        # to the batched file renderer's coordinate system.

        camera_position = camera.getPos(
            self.node
        )

        position = (

            camera_position.getX(),

            camera_position.getY(),

            camera_position.getZ()
        )

        selection = self.file_metadata_manager.update(

            camera_position=position,

            current_time=current_time
        )

        return selection


    def show(self):

        if self.is_materialised:

            self.node.show()


    def hide(self):

        if self.is_materialised:

            self.node.hide()


    def destroy_file_metadata_manager(self):

        if self.file_metadata_manager is None:

            return

        self.file_metadata_manager.destroy()

        self.file_metadata_manager = None


    def destroy(self):

        self._destruction_started = True

        # Metadata surfaces must be released before
        # destroying their owning city block nodes.

        self.destroy_file_metadata_manager()

        first_error = None

        try:

            for renderer in self._block_renderers.values():

                try:

                    renderer.destroy()

                except Exception as error:

                    # Continue releasing the remaining blocks
                    # even if an individual block fails.

                    if first_error is None:

                        first_error = error

        finally:

            self._block_renderers.clear()

            if self.node is not None:

                self.node.removeNode()

            self.node = None

        if first_error is not None:

            raise first_error