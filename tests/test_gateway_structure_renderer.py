import math
import unittest

from unittest.mock import patch

from panda3d.core import NodePath

from layout.environment_bounds import EnvironmentBounds
from layout.gateway_district import GatewayDistrict
from layout.gateway_placement import GatewayPlacement

from models.gateway_metadata import GatewayMetadata
from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import GatewayVisualProperties

from rendering.batched_gateway_structures import BatchedGatewayStructures
from rendering.gateway_structure_renderer import GatewayStructureRenderer


class GatewayStructureRendererTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_environment"
        )

        self.addCleanup(
            self.parent.removeNode
        )


    def create_placement(
        self,
        index,
        position=(0.0, 0.0, 0.0),
        heading=0.0,
        gateway_type=GatewayType.CHILD_DIRECTORY,
        edge_thickness=2.0,
        surface_brightness=0.08
    ):

        if gateway_type == GatewayType.DRIVE_HUB:

            destination_path = None

        elif gateway_type == GatewayType.DRIVE:

            destination_path = "D:\\"

        else:

            destination_path = (
                f"C:\\Example\\Gateway_{index}"
            )

        metadata = GatewayMetadata(
            name=f"Gateway_{index}",
            destination_path=destination_path,
            gateway_type=gateway_type
        )

        properties = GatewayVisualProperties(
            gateway_type=gateway_type,
            edge_thickness=edge_thickness,
            surface_brightness=surface_brightness
        )

        x, y, _ = position

        bounds = EnvironmentBounds(
            minimum_x=x - 5.0,
            maximum_x=x + 5.0,
            minimum_y=y - 5.0,
            maximum_y=y + 5.0
        )

        placement = GatewayPlacement(
            metadata=metadata,
            visual_properties=properties,
            position=position,
            heading=heading,
            reserved_bounds=bounds
        )

        return placement


    def create_district(
        self,
        placements=None
    ):

        if placements is None:

            placements = (

                self.create_placement(
                    index=0,
                    position=(0.0, 0.0, 0.0),
                    gateway_type=GatewayType.PARENT_DIRECTORY
                ),

                self.create_placement(
                    index=1,
                    position=(-10.0, -20.0, 0.0)
                ),

                self.create_placement(
                    index=2,
                    position=(10.0, -20.0, 0.0)
                ),

                self.create_placement(
                    index=3,
                    position=(-10.0, -40.0, 0.0)
                ),

                self.create_placement(
                    index=4,
                    position=(10.0, -40.0, 0.0)
                )
            )

        bounds = EnvironmentBounds(
            minimum_x=-100.0,
            maximum_x=100.0,
            minimum_y=-100.0,
            maximum_y=100.0
        )

        row_positions = {

            placement.position[1]

            for placement in placements
        }

        district = GatewayDistrict(
            placements=tuple(placements),
            bounds=bounds,
            corridor_bounds=bounds,
            connecting_street_bounds=bounds,
            row_count=len(row_positions)
        )

        return district


    def create_renderer(
        self,
        district=None
    ):

        if district is None:

            district = self.create_district()

        renderer = GatewayStructureRenderer(
            parent=self.parent,
            gateway_district=district
        )

        self.addCleanup(
            renderer.destroy
        )

        return renderer


    def test_renderer_is_materialised(self):

        renderer = self.create_renderer()

        self.assertTrue(
            renderer.is_materialised
        )


    def test_renderer_is_initially_visible(self):

        renderer = self.create_renderer()

        self.assertTrue(
            renderer.is_visible
        )


    def test_original_district_is_preserved(self):

        district = self.create_district()

        renderer = self.create_renderer(
            district
        )

        self.assertIs(
            renderer.gateway_district,
            district
        )


    def test_node_name(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.node.getName(),
            "gateway_structure_renderer"
        )


    def test_node_parent(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.node.getParent(),
            self.parent
        )


    def test_gateway_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.gateway_count,
            5
        )


    def test_batch_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.batch_count,
            3
        )


    def test_batch_renderer_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.batch_renderer_count,
            3
        )


    def test_materialised_gateway_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.materialised_gateway_count,
            5
        )


    def test_initial_visibility_counts(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.visible_batch_count,
            3
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            5
        )


    def test_batch_types(self):

        renderer = self.create_renderer()

        for batch in renderer.get_batches():

            self.assertIsInstance(
                batch,
                BatchedGatewayStructures
            )


    def test_batch_parents(self):

        renderer = self.create_renderer()

        for batch in renderer.get_batches():

            self.assertEqual(
                batch.node.getParent(),
                renderer.node
            )


    def test_batch_keys(self):

        renderer = self.create_renderer()

        expected = (

            (0.0, 2.0),

            (-20.0, 2.0),

            (-40.0, 2.0)
        )

        self.assertEqual(
            renderer.get_batch_keys(),
            expected
        )


    def test_batch_lookup(self):

        renderer = self.create_renderer()

        batch = renderer.get_batch(
            (-20.0, 2.0)
        )

        self.assertEqual(
            batch.gateway_count,
            2
        )


    def test_unknown_batch_lookup(self):

        renderer = self.create_renderer()

        self.assertIsNone(
            renderer.get_batch(
                (999.0, 2.0)
            )
        )


    def test_unknown_batch_placements(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.get_batch_placements(
                (999.0, 2.0)
            ),
            ()
        )


    def test_original_placements_are_preserved(self):

        district = self.create_district()

        renderer = self.create_renderer(
            district
        )

        placements = renderer.get_batch_placements(
            (-20.0, 2.0)
        )

        self.assertIs(
            placements[0],
            district.placements[1]
        )

        self.assertIs(
            placements[1],
            district.placements[2]
        )


    def test_batch_collections_are_immutable(self):

        renderer = self.create_renderer()

        self.assertIsInstance(
            renderer.get_batches(),
            tuple
        )

        self.assertIsInstance(
            renderer.get_batch_keys(),
            tuple
        )

        self.assertIsInstance(
            renderer.get_batch_placements(
                (-20.0, 2.0)
            ),
            tuple
        )


    def test_batch_order_preserves_first_occurrence(self):

        placements = (

            self.create_placement(
                index=0,
                position=(0.0, -40.0, 0.0)
            ),

            self.create_placement(
                index=1,
                position=(0.0, -20.0, 0.0)
            ),

            self.create_placement(
                index=2,
                position=(10.0, -40.0, 0.0)
            )
        )

        district = self.create_district(
            placements
        )

        renderer = self.create_renderer(
            district
        )

        self.assertEqual(
            renderer.get_batch_keys(),
            (
                (-40.0, 2.0),
                (-20.0, 2.0)
            )
        )

        self.assertEqual(
            renderer.get_batch_placements(
                (-40.0, 2.0)
            ),
            (
                placements[0],
                placements[2]
            )
        )


    def test_mixed_edge_thickness_creates_separate_batches(self):

        placements = (

            self.create_placement(
                index=0,
                position=(-10.0, -20.0, 0.0),
                edge_thickness=2.0
            ),

            self.create_placement(
                index=1,
                position=(0.0, -20.0, 0.0),
                edge_thickness=3.5
            ),

            self.create_placement(
                index=2,
                position=(10.0, -20.0, 0.0),
                edge_thickness=2.0
            )
        )

        district = self.create_district(
            placements
        )

        renderer = self.create_renderer(
            district
        )

        self.assertEqual(
            renderer.batch_count,
            2
        )

        first = renderer.get_batch(
            (-20.0, 2.0)
        )

        second = renderer.get_batch(
            (-20.0, 3.5)
        )

        self.assertEqual(
            first.gateway_count,
            2
        )

        self.assertEqual(
            second.gateway_count,
            1
        )

        self.assertAlmostEqual(
            first.edge_node.getRenderModeThickness(),
            2.0
        )

        self.assertAlmostEqual(
            second.edge_node.getRenderModeThickness(),
            3.5
        )


    def test_mixed_gateway_types_share_batch(self):

        placements = []

        for index, gateway_type in enumerate(GatewayType):

            placement = self.create_placement(
                index=index,
                position=(index * 10.0, -20.0, 0.0),
                gateway_type=gateway_type
            )

            placements.append(
                placement
            )

        district = self.create_district(
            placements
        )

        renderer = self.create_renderer(
            district
        )

        self.assertEqual(
            renderer.batch_count,
            1
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            len(placements)
        )

        self.assertEqual(
            renderer.geometry_node_count,
            2
        )


    def test_mixed_surface_brightness_shares_batch(self):

        placements = (

            self.create_placement(
                index=0,
                position=(-10.0, -20.0, 0.0),
                surface_brightness=0.08
            ),

            self.create_placement(
                index=1,
                position=(10.0, -20.0, 0.0),
                surface_brightness=0.25
            )
        )

        district = self.create_district(
            placements
        )

        renderer = self.create_renderer(
            district
        )

        self.assertEqual(
            renderer.batch_count,
            1
        )

        self.assertEqual(
            renderer.geometry_node_count,
            2
        )


    def test_mixed_headings_share_batch(self):

        placements = (

            self.create_placement(
                index=0,
                position=(-10.0, -20.0, 0.0),
                heading=0.0
            ),

            self.create_placement(
                index=1,
                position=(10.0, -20.0, 0.0),
                heading=90.0
            )
        )

        district = self.create_district(
            placements
        )

        renderer = self.create_renderer(
            district
        )

        self.assertEqual(
            renderer.batch_count,
            1
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            2
        )


    def test_surface_vertex_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.surface_vertex_count,
            120
        )


    def test_edge_vertex_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.edge_vertex_count,
            120
        )


    def test_triangle_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.triangle_count,
            180
        )


    def test_edge_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.edge_count,
            180
        )


    def test_geometry_node_count(self):

        renderer = self.create_renderer()

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )


    def test_actual_geometry_node_count(self):

        renderer = self.create_renderer()

        geometry_nodes = renderer.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry_nodes.getNumPaths(),
            renderer.geometry_node_count
        )


    def test_actual_surface_vertex_count(self):

        renderer = self.create_renderer()

        count = 0

        for batch in renderer.get_batches():

            geometry = batch.surface_node.node().getGeom(
                0
            )

            vertex_data = geometry.getVertexData()

            count += vertex_data.getNumRows()

        self.assertEqual(
            count,
            renderer.surface_vertex_count
        )


    def test_actual_edge_vertex_count(self):

        renderer = self.create_renderer()

        count = 0

        for batch in renderer.get_batches():

            geometry = batch.edge_node.node().getGeom(
                0
            )

            vertex_data = geometry.getVertexData()

            count += vertex_data.getNumRows()

        self.assertEqual(
            count,
            renderer.edge_vertex_count
        )


    def test_actual_triangle_count(self):

        renderer = self.create_renderer()

        count = 0

        for batch in renderer.get_batches():

            geometry = batch.surface_node.node().getGeom(
                0
            )

            primitive = geometry.getPrimitive(
                0
            )

            count += primitive.getNumPrimitives()

        self.assertEqual(
            count,
            renderer.triangle_count
        )


    def test_actual_edge_count(self):

        renderer = self.create_renderer()

        count = 0

        for batch in renderer.get_batches():

            geometry = batch.edge_node.node().getGeom(
                0
            )

            primitive = geometry.getPrimitive(
                0
            )

            count += primitive.getNumPrimitives()

        self.assertEqual(
            count,
            renderer.edge_count
        )


    def test_empty_district(self):

        district = self.create_district(
            placements=()
        )

        renderer = self.create_renderer(
            district
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.gateway_count,
            0
        )

        self.assertEqual(
            renderer.batch_count,
            0
        )

        self.assertEqual(
            renderer.batch_renderer_count,
            0
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            0
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.surface_vertex_count,
            0
        )

        self.assertEqual(
            renderer.edge_vertex_count,
            0
        )

        self.assertEqual(
            renderer.triangle_count,
            0
        )

        self.assertEqual(
            renderer.edge_count,
            0
        )


    def test_hide(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertFalse(
            renderer.is_visible
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.visible_batch_count,
            0
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            0
        )


    def test_show(self):

        renderer = self.create_renderer()

        renderer.hide()

        renderer.show()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_batch_count,
            3
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            5
        )


    def test_hide_preserves_geometry(self):

        renderer = self.create_renderer()

        renderer.hide()

        self.assertEqual(
            renderer.materialised_gateway_count,
            5
        )

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )


    def test_individual_batch_visibility(self):

        renderer = self.create_renderer()

        batch = renderer.get_batch(
            (-20.0, 2.0)
        )

        batch.hide()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_batch_count,
            2
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            3
        )


    def test_renderer_visibility_preserves_hidden_batches(self):

        renderer = self.create_renderer()

        batch = renderer.get_batch(
            (-20.0, 2.0)
        )

        batch.hide()

        renderer.hide()

        renderer.show()

        self.assertTrue(
            batch.node.isHidden()
        )

        self.assertEqual(
            renderer.visible_batch_count,
            2
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            3
        )


    def test_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertFalse(
            renderer.is_visible
        )

        self.assertIsNone(
            renderer.node
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroy_releases_all_batches(self):

        renderer = self.create_renderer()

        batches = renderer.get_batches()

        renderer.destroy()

        for batch in batches:

            self.assertFalse(
                batch.is_materialised
            )

            self.assertEqual(
                batch.geometry_node_count,
                0
            )


    def test_destroy_preserves_logical_groups(self):

        renderer = self.create_renderer()

        keys = renderer.get_batch_keys()

        renderer.destroy()

        self.assertEqual(
            renderer.gateway_count,
            5
        )

        self.assertEqual(
            renderer.batch_count,
            3
        )

        self.assertEqual(
            renderer.get_batch_keys(),
            keys
        )

        self.assertEqual(
            len(
                renderer.get_batch_placements(
                    (-20.0, 2.0)
                )
            ),
            2
        )


    def test_destroy_resets_rendering_statistics(self):

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertEqual(
            renderer.batch_renderer_count,
            0
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            0
        )

        self.assertEqual(
            renderer.visible_batch_count,
            0
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            renderer.surface_vertex_count,
            0
        )

        self.assertEqual(
            renderer.edge_vertex_count,
            0
        )

        self.assertEqual(
            renderer.triangle_count,
            0
        )

        self.assertEqual(
            renderer.edge_count,
            0
        )


    def test_destroy_clears_batch_lookup(self):

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertEqual(
            renderer.get_batches(),
            ()
        )

        self.assertIsNone(
            renderer.get_batch(
                (-20.0, 2.0)
            )
        )


    def test_repeated_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        renderer.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_visibility_methods_after_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        renderer.show()

        renderer.hide()

        self.assertFalse(
            renderer.is_visible
        )


    def test_recreate_after_destroy(self):

        renderer = self.create_renderer()

        renderer.destroy()

        renderer.create()

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            5
        )

        self.assertEqual(
            renderer.geometry_node_count,
            6
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_recreation_replaces_existing_batches(self):

        renderer = self.create_renderer()

        original_batches = renderer.get_batches()

        renderer.create()

        replacement_batches = renderer.get_batches()

        for original, replacement in zip(
            original_batches,
            replacement_batches
        ):

            self.assertIsNot(
                original,
                replacement
            )

            self.assertFalse(
                original.is_materialised
            )

            self.assertTrue(
                replacement.is_materialised
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_recreation_restores_default_visibility(self):

        renderer = self.create_renderer()

        renderer.get_batch(
            (-20.0, 2.0)
        ).hide()

        renderer.hide()

        renderer.create()

        self.assertTrue(
            renderer.is_visible
        )

        self.assertEqual(
            renderer.visible_batch_count,
            3
        )

        self.assertEqual(
            renderer.visible_gateway_count,
            5
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.parent.attachNewNode(
            "unrelated"
        )

        renderer = self.create_renderer()

        renderer.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_independent_renderers(self):

        first = self.create_renderer()

        second = self.create_renderer()

        first.hide()

        self.assertFalse(
            first.is_visible
        )

        self.assertTrue(
            second.is_visible
        )

        first.destroy()

        self.assertTrue(
            second.is_materialised
        )

        self.assertEqual(
            second.geometry_node_count,
            6
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            1
        )


    def test_invalid_district(self):

        with self.assertRaises(TypeError):

            self.create_renderer(
                district="invalid"
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_invalid_placement(self):

        district = GatewayDistrict(
            placements=("invalid",),
            bounds=None,
            corridor_bounds=None,
            connecting_street_bounds=None,
            row_count=1
        )

        with self.assertRaises(TypeError):

            self.create_renderer(
                district
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_non_finite_edge_thickness(self):

        for value in (

            math.inf,

            math.nan
        ):

            with self.subTest(value=value):

                placement = self.create_placement(
                    index=0,
                    edge_thickness=value
                )

                district = self.create_district(
                    placements=(placement,)
                )

                with self.assertRaises(ValueError):

                    self.create_renderer(
                        district
                    )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_non_finite_heading(self):

        placement = self.create_placement(
            index=0,
            heading=math.inf
        )

        district = self.create_district(
            placements=(placement,)
        )

        with self.assertRaises(ValueError):

            self.create_renderer(
                district
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_first_batch_creation_failure(self):

        with patch(
            "rendering.gateway_structure_renderer.BatchedGatewayStructures",
            side_effect=RuntimeError(
                "Simulated batch creation failure."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated batch creation failure."
            ):

                self.create_renderer()

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_partial_creation_failure_releases_previous_batches(self):

        created_batches = []

        original = (
            GatewayStructureRenderer.create_batch
        )

        def create_batch(
            instance,
            placements
        ):

            if len(created_batches) == 2:

                raise RuntimeError(
                    "Simulated third batch failure."
                )

            batch = original(
                instance,
                placements
            )

            created_batches.append(
                batch
            )

            return batch

        with patch.object(
            GatewayStructureRenderer,
            "create_batch",
            new=create_batch
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated third batch failure."
            ):

                self.create_renderer()

        self.assertEqual(
            len(created_batches),
            2
        )

        for batch in created_batches:

            self.assertFalse(
                batch.is_materialised
            )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_failed_recreation_leaves_no_geometry(self):

        renderer = self.create_renderer()

        original_batches = renderer.get_batches()

        with patch.object(
            renderer,
            "create_batch",
            side_effect=RuntimeError(
                "Simulated recreation failure."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create()

        for batch in original_batches:

            self.assertFalse(
                batch.is_materialised
            )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.batch_renderer_count,
            0
        )

        self.assertEqual(
            renderer.geometry_node_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroy_continues_after_batch_failure(self):

        renderer = self.create_renderer()

        batches = renderer.get_batches()

        first = batches[0]

        self.addCleanup(
            first.destroy
        )

        with patch.object(
            first,
            "destroy",
            side_effect=RuntimeError(
                "Simulated batch destruction failure."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated batch destruction failure."
            ):

                renderer.destroy()

        for batch in batches[1:]:

            self.assertFalse(
                batch.is_materialised
            )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.node
        )

        self.assertEqual(
            renderer.batch_renderer_count,
            0
        )

        self.assertEqual(
            self.parent.getNumChildren(),
            0
        )


    def test_destroyed_batch_affects_materialisation(self):

        renderer = self.create_renderer()

        batch = renderer.get_batch(
            (-20.0, 2.0)
        )

        batch.destroy()

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            3
        )

        self.assertEqual(
            renderer.geometry_node_count,
            4
        )


    def test_geometry_node_count_scales_with_rows(self):

        placements = []

        for index in range(1000):

            column = index % 6

            row = index // 6

            x = column * 10.0

            y = -20.0 - row * 20.0

            placement = self.create_placement(
                index=index,
                position=(x, y, 0.0)
            )

            placements.append(
                placement
            )

        district = self.create_district(
            placements
        )

        renderer = self.create_renderer(
            district
        )

        self.assertEqual(
            renderer.gateway_count,
            1000
        )

        self.assertEqual(
            renderer.materialised_gateway_count,
            1000
        )

        self.assertEqual(
            renderer.batch_count,
            167
        )

        self.assertEqual(
            renderer.batch_renderer_count,
            167
        )

        self.assertEqual(
            renderer.geometry_node_count,
            334
        )

        self.assertEqual(
            renderer.surface_vertex_count,
            24000
        )

        self.assertEqual(
            renderer.edge_vertex_count,
            24000
        )

        self.assertEqual(
            renderer.triangle_count,
            36000
        )

        self.assertEqual(
            renderer.edge_count,
            36000
        )

        geometry_nodes = renderer.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry_nodes.getNumPaths(),
            334
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )