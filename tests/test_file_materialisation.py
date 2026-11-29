import unittest

from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

from panda3d.core import NodePath

from layout.city_layout_properties import CityLayoutProperties
from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine

from models.file_metadata import FileMetadata

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver

from rendering.environment_renderer import EnvironmentRenderer


class FileMaterialisationTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.renderer = EnvironmentRenderer(
            parent=self.root
        )

        self.timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )

        self.layout_properties = CityLayoutProperties()

        self.visual_resolver = FileVisualResolver(
            size_scaler=FileSizeScaler(),
            type_palette=FileTypePalette()
        )

        self.block_packer = CityBlockPacker(
            layout_properties=self.layout_properties,
            file_visual_resolver=self.visual_resolver
        )

        self.city_engine = CityLayoutEngine(
            layout_properties=self.layout_properties,
            block_packer=self.block_packer
        )


    def tearDown(self):

        self.renderer.destroy()

        self.root.removeNode()


    def create_file(
        self,
        name,
        size_bytes
    ):

        metadata = FileMetadata(
            name=name,
            size_bytes=size_bytes,
            created_at=self.timestamp,
            modified_at=self.timestamp
        )

        return metadata


    def create_test_files(self):

        files = (

            self.create_file(
                "README.txt",
                1024
            ),

            self.create_file(
                "application.py",
                18432
            ),

            self.create_file(
                "report.pdf",
                26004685
            ),

            self.create_file(
                "image.png",
                8388608
            ),

            self.create_file(
                "archive.zip",
                53687091200
            )
        )

        return files


    def create_layout(
        self,
        files
    ):

        city = self.city_engine.create_layout(
            files
        )

        layout = SimpleNamespace(
            city=city,
            bounds=city.bounds,
            gateway_district=None,
            navigation_origin=city.navigation_origin
        )

        return layout


    def materialise_test_files(self):

        files = self.create_test_files()

        layout = self.create_layout(
            files
        )

        self.renderer.create(
            layout
        )

        return layout


    def test_empty_environment(self):

        layout = self.create_layout(
            ()
        )

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            0
        )

        self.assertIsNotNone(
            self.renderer.file_monoliths_node
        )

        self.assertEqual(
            self.renderer.file_monoliths_node.getNumChildren(),
            0
        )


    def test_single_file(self):

        metadata = self.create_file(
            "example.txt",
            1024
        )

        layout = self.create_layout(
            (metadata,)
        )

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            1
        )


    def test_multiple_files(self):

        layout = self.materialise_test_files()

        self.assertEqual(
            self.renderer.file_monolith_count,
            layout.city.file_count
        )

        self.assertEqual(
            self.renderer.file_monoliths_node.getNumChildren(),
            layout.city.file_count
        )


    def test_file_metadata_preserved(self):

        files = self.create_test_files()

        layout = self.create_layout(
            files
        )

        self.renderer.create(
            layout
        )

        expected_metadata = {

            metadata.name: metadata

            for metadata in files
        }

        for monolith in self.renderer.file_monoliths:

            metadata = monolith.metadata

            self.assertEqual(
                metadata,
                expected_metadata[metadata.name]
            )


    def test_file_dimensions(self):

        self.materialise_test_files()

        for monolith in self.renderer.file_monoliths:

            properties = self.visual_resolver.resolve(
                monolith.metadata
            )

            self.assertEqual(
                monolith.dimensions,
                properties.dimensions
            )


    def test_file_colours(self):

        self.materialise_test_files()

        for monolith in self.renderer.file_monoliths:

            properties = self.visual_resolver.resolve(
                monolith.metadata
            )

            self.assertEqual(
                monolith.colour,
                properties.colour
            )


    def test_world_positions(self):

        layout = self.materialise_test_files()

        placements = {

            placement.metadata.name: placement

            for placement in
                layout.city.get_world_file_placements()
        }

        for monolith in self.renderer.file_monoliths:

            placement = placements[
                monolith.metadata.name
            ]

            position = monolith.node.getPos(
                self.root
            )

            self.assertAlmostEqual(
                position.x,
                placement.position[0],
                places=4
            )

            self.assertAlmostEqual(
                position.y,
                placement.position[1],
                places=4
            )

            self.assertAlmostEqual(
                position.z,
                placement.position[2],
                places=4
            )


    def test_file_monolith_parent(self):

        self.materialise_test_files()

        for monolith in self.renderer.file_monoliths:

            self.assertEqual(
                monolith.node.getParent(),
                self.renderer.file_monoliths_node
            )


    def test_file_group_parent(self):

        self.materialise_test_files()

        self.assertEqual(
            self.renderer.file_monoliths_node.getParent(),
            self.renderer.node
        )


    def test_metadata_textures_created(self):

        self.materialise_test_files()

        for monolith in self.renderer.file_monoliths:

            self.assertIsNotNone(
                monolith.vertical_texture
            )

            self.assertIsNotNone(
                monolith.top_texture
            )


    def test_monolith_geometry_created(self):

        self.materialise_test_files()

        for monolith in self.renderer.file_monoliths:

            self.assertIsNotNone(
                monolith.surface_node
            )

            self.assertIsNotNone(
                monolith.edge_node
            )

            self.assertEqual(
                monolith.surface_node.getNumChildren(),
                3
            )


    def test_multiple_city_blocks(self):

        files = []

        for index in range(20):

            metadata = self.create_file(
                name=f"large_file_{index:04d}.zip",
                size_bytes=10 ** 30
            )

            files.append(
                metadata
            )

        layout = self.create_layout(
            files
        )

        self.assertGreater(
            layout.city.block_count,
            1
        )

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            20
        )

        placements = {

            placement.metadata.name: placement

            for placement in
                layout.city.get_world_file_placements()
        }

        for monolith in self.renderer.file_monoliths:

            placement = placements[
                monolith.metadata.name
            ]

            position = monolith.node.getPos(
                self.root
            )

            for actual, expected in zip(
                position,
                placement.position
            ):

                self.assertAlmostEqual(
                    actual,
                    expected,
                    places=4
                )


    def test_environment_visibility(self):

        self.materialise_test_files()

        self.renderer.hide()

        for monolith in self.renderer.file_monoliths:

            self.assertTrue(
                monolith.node.isHidden()
            )

        self.renderer.show()

        for monolith in self.renderer.file_monoliths:

            self.assertFalse(
                monolith.node.isHidden()
            )


    def test_destroy_file_monoliths(self):

        self.materialise_test_files()

        monoliths = tuple(
            self.renderer.file_monoliths
        )

        self.renderer.destroy()

        for monolith in monoliths:

            self.assertIsNone(
                monolith.node
            )

            self.assertIsNone(
                monolith.surface_node
            )

            self.assertIsNone(
                monolith.edge_node
            )

            self.assertIsNone(
                monolith.vertical_texture
            )

            self.assertIsNone(
                monolith.top_texture
            )

        self.assertEqual(
            self.renderer.file_monolith_count,
            0
        )

        self.assertIsNone(
            self.renderer.file_monoliths_node
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_recreate_environment(self):

        layout = self.materialise_test_files()

        original_monoliths = tuple(
            self.renderer.file_monoliths
        )

        self.renderer.destroy()

        self.renderer.create(
            layout
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            layout.city.file_count
        )

        for monolith in original_monoliths:

            self.assertIsNone(
                monolith.node
            )

            self.assertNotIn(
                monolith,
                self.renderer.file_monoliths
            )


    def test_independent_environments(self):

        layout = self.materialise_test_files()

        second_renderer = EnvironmentRenderer(
            parent=self.root
        )

        try:

            second_renderer.create(
                layout
            )

            self.renderer.destroy()

            self.assertTrue(
                second_renderer.is_materialised
            )

            self.assertEqual(
                second_renderer.file_monolith_count,
                layout.city.file_count
            )

            for monolith in second_renderer.file_monoliths:

                self.assertIsNotNone(
                    monolith.node
                )

        finally:

            second_renderer.destroy()


    def test_failed_materialisation_cleanup(self):

        files = self.create_test_files()

        layout = self.create_layout(
            files
        )

        created_monoliths = []

        original_create = (
            self.renderer.create_file_monolith
        )

        def create_with_failure(placement):

            if created_monoliths:

                raise RuntimeError(
                    "Simulated monolith creation failure."
                )

            monolith = original_create(
                placement
            )

            created_monoliths.append(
                monolith
            )

            return monolith

        with patch.object(
            self.renderer,
            "create_file_monolith",
            side_effect=create_with_failure
        ):

            with self.assertRaises(RuntimeError):

                self.renderer.create(
                    layout
                )

        self.assertEqual(
            len(created_monoliths),
            1
        )

        self.assertIsNone(
            created_monoliths[0].node
        )

        self.assertIsNone(
            created_monoliths[0].vertical_texture
        )

        self.assertIsNone(
            created_monoliths[0].top_texture
        )

        self.assertFalse(
            self.renderer.is_materialised
        )

        self.assertEqual(
            self.renderer.file_monolith_count,
            0
        )

        self.assertIsNone(
            self.renderer.file_monoliths_node
        )

        self.assertIsNone(
            self.renderer.layout
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )