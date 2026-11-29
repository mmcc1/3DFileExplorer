import math

import unittest

from dataclasses import replace

from itertools import combinations

from panda3d.core import NodePath

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)

from layout.drive_hub_layout_properties import (
    DriveHubLayoutProperties
)

from layout.gateway_layout_item import GatewayLayoutItem

from layout.oriented_rectangle import OrientedRectangle

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from rendering.drive_hub_infrastructure import (
    DriveHubInfrastructure
)

from rendering.drive_hub_visual_properties import (
    DriveHubVisualProperties
)

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)


class DriveHubInfrastructureTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_render"
        )

        self.engine = DriveHubLayoutEngine()

        self.visual_properties = (
            DriveHubVisualProperties()
        )

        self.infrastructure_properties = (
            InfrastructureVisualProperties()
        )

        self.infrastructure = None


    def tearDown(self):

        if self.infrastructure is not None:

            self.infrastructure.destroy()

        self.parent.removeNode()


    def create_gateway_items(
        self,
        count
    ):

        items = []

        for index in range(count):

            letter = chr(
                ord("A") + index
            )

            metadata = GatewayMetadata(

                name=f"{letter}:",

                destination_path=f"{letter}:\\",

                gateway_type=GatewayType.DRIVE
            )

            visual_properties = GatewayVisualProperties(
                gateway_type=GatewayType.DRIVE
            )

            item = GatewayLayoutItem(

                metadata=metadata,

                visual_properties=visual_properties
            )

            items.append(
                item
            )

        return tuple(
            items
        )


    def create_layout(
        self,
        count
    ):

        items = self.create_gateway_items(
            count
        )

        layout = self.engine.create_layout(
            gateway_items=items
        )

        return layout


    def create_infrastructure(
        self,
        count
    ):

        if self.infrastructure is not None:

            self.infrastructure.destroy()

        layout = self.create_layout(
            count
        )

        self.infrastructure = DriveHubInfrastructure(

            parent=self.parent,

            layout=layout,

            visual_properties=self.visual_properties,

            infrastructure_properties=(
                self.infrastructure_properties
            )
        )

        return self.infrastructure


    def assert_point(
        self,
        actual,
        expected
    ):

        self.assertAlmostEqual(

            actual[0],

            expected[0],

            places=7
        )

        self.assertAlmostEqual(

            actual[1],

            expected[1],

            places=7
        )


    @staticmethod
    def rectangles_overlap(
        first,
        second
    ):

        # Separating axis test using both rectangles'
        # local X and Y axes.

        axes = []

        for rectangle in (
            first,
            second
        ):

            cosine, sine = (
                rectangle.rotation_components
            )

            axes.extend(

                (

                    (cosine, sine),

                    (-sine, cosine)
                )
            )

        for axis_x, axis_y in axes:

            first_projections = [

                x * axis_x + y * axis_y

                for x, y in first.corners
            ]

            second_projections = [

                x * axis_x + y * axis_y

                for x, y in second.corners
            ]

            if (

                max(first_projections)

                <= min(second_projections) + 1e-8

                or

                max(second_projections)

                <= min(first_projections) + 1e-8
            ):

                return False

        return True


    def test_default_properties(self):

        layout = self.create_layout(
            1
        )

        infrastructure = DriveHubInfrastructure(

            parent=self.parent,

            layout=layout
        )

        self.infrastructure = infrastructure

        self.assertIsInstance(

            infrastructure.visual_properties,

            DriveHubVisualProperties
        )

        self.assertIsInstance(

            infrastructure.infrastructure_properties,

            InfrastructureVisualProperties
        )


    def test_invalid_layout(self):

        with self.assertRaises(TypeError):

            DriveHubInfrastructure(

                parent=self.parent,

                layout=None
            )


    def test_invalid_visual_properties(self):

        with self.assertRaises(TypeError):

            DriveHubInfrastructure(

                parent=self.parent,

                layout=self.create_layout(1),

                visual_properties="invalid"
            )


    def test_invalid_infrastructure_properties(self):

        with self.assertRaises(TypeError):

            DriveHubInfrastructure(

                parent=self.parent,

                layout=self.create_layout(1),

                infrastructure_properties="invalid"
            )


    def test_empty_hub(self):

        infrastructure = self.create_infrastructure(
            0
        )

        self.assertTrue(
            infrastructure.is_materialised
        )

        self.assertEqual(

            infrastructure.pathway_count,

            0
        )

        self.assertEqual(

            infrastructure.node.getNumChildren(),

            0
        )

        self.assertIsNone(
            infrastructure.surface_node
        )

        self.assertIsNone(
            infrastructure.boundary_node
        )

        self.assertIsNone(
            infrastructure.centre_line_node
        )


    def test_single_drive(self):

        infrastructure = self.create_infrastructure(
            1
        )

        self.assertEqual(

            infrastructure.pathway_count,

            1
        )

        self.assertIsInstance(

            infrastructure.pathways[0],

            OrientedRectangle
        )


    def test_all_supported_drive_counts(self):

        for count in range(27):

            with self.subTest(count=count):

                infrastructure = (
                    self.create_infrastructure(count)
                )

                self.assertTrue(
                    infrastructure.is_materialised
                )

                self.assertEqual(

                    infrastructure.pathway_count,

                    count
                )


    def test_geometry_nodes_are_batched(self):

        for count in (
            1,
            6,
            26
        ):

            with self.subTest(count=count):

                infrastructure = (
                    self.create_infrastructure(count)
                )

                self.assertEqual(

                    infrastructure.node.getNumChildren(),

                    3
                )


    def test_scene_graph_node_names(self):

        infrastructure = self.create_infrastructure(
            6
        )

        self.assertEqual(

            infrastructure.node.getName(),

            "drive_hub_infrastructure"
        )

        self.assertEqual(

            infrastructure.surface_node.getName(),

            "drive_hub_surfaces"
        )

        self.assertEqual(

            infrastructure.boundary_node.getName(),

            "drive_hub_boundaries"
        )

        self.assertEqual(

            infrastructure.centre_line_node.getName(),

            "drive_hub_centre_lines"
        )


    def test_pathway_uses_preferred_width(self):

        infrastructure = self.create_infrastructure(
            1
        )

        pathway = infrastructure.pathways[0]

        self.assertAlmostEqual(

            pathway.width,

            self.visual_properties.pathway_width
        )


    def test_pathway_width_reduced_for_dense_hub(self):

        infrastructure = self.create_infrastructure(
            26
        )

        for pathway in infrastructure.pathways:

            self.assertLess(

                pathway.width,

                self.visual_properties.pathway_width
            )

            self.assertGreater(

                pathway.width,

                0.0
            )


    def test_custom_pathway_width(self):

        self.visual_properties = replace(

            self.visual_properties,

            pathway_width=2.0
        )

        infrastructure = self.create_infrastructure(
            1
        )

        self.assertAlmostEqual(

            infrastructure.pathways[0].width,

            2.0
        )


    def test_pathway_width_does_not_exceed_plot_width(self):

        self.visual_properties = replace(

            self.visual_properties,

            pathway_width=100.0
        )

        infrastructure = self.create_infrastructure(
            1
        )

        plot = (
            infrastructure.layout.placements[0].reserved_plot
        )

        pathway = infrastructure.pathways[0]

        self.assertLessEqual(

            pathway.width,

            plot.width
        )


    def test_pathway_heading_matches_plot(self):

        infrastructure = self.create_infrastructure(
            7
        )

        for placement, pathway in zip(

            infrastructure.layout.placements,

            infrastructure.pathways
        ):

            self.assertEqual(

                pathway.heading,

                placement.reserved_plot.heading
            )


    def test_pathway_connects_to_plot_edge(self):

        infrastructure = self.create_infrastructure(
            11
        )

        for placement, pathway in zip(

            infrastructure.layout.placements,

            infrastructure.pathways
        ):

            plot = placement.reserved_plot

            plot_edge = plot.local_to_world(

                0.0,

                plot.half_depth
            )

            pathway_edge = pathway.local_to_world(

                0.0,

                -pathway.half_depth
            )

            self.assert_point(

                pathway_edge,

                plot_edge
            )


    def test_pathway_connects_to_plaza(self):

        infrastructure = self.create_infrastructure(
            11
        )

        expected_radius = (

            infrastructure.layout.plaza_radius

            * self.visual_properties.plaza_connection_ratio
        )

        for pathway in infrastructure.pathways:

            x, y = pathway.local_to_world(

                0.0,

                pathway.half_depth
            )

            radius = math.hypot(
                x,
                y
            )

            self.assertAlmostEqual(

                radius,

                expected_radius,

                places=7
            )


    def test_complete_inner_edge_inside_plaza(self):

        for count in range(1, 27):

            with self.subTest(count=count):

                infrastructure = (
                    self.create_infrastructure(count)
                )

                radius = infrastructure.layout.plaza_radius

                for pathway in infrastructure.pathways:

                    for local_x in (

                        -pathway.half_width,

                        pathway.half_width
                    ):

                        x, y = pathway.local_to_world(

                            local_x,

                            pathway.half_depth
                        )

                        self.assertLessEqual(

                            math.hypot(x, y),

                            radius + 1e-8
                        )


    def test_pathway_has_positive_dimensions(self):

        infrastructure = self.create_infrastructure(
            26
        )

        for pathway in infrastructure.pathways:

            self.assertGreater(

                pathway.width,

                0.0
            )

            self.assertGreater(

                pathway.depth,

                0.0
            )


    def test_pathways_do_not_overlap(self):

        for count in range(2, 27):

            with self.subTest(count=count):

                infrastructure = (
                    self.create_infrastructure(count)
                )

                for first, second in combinations(

                    infrastructure.pathways,

                    2
                ):

                    self.assertFalse(

                        self.rectangles_overlap(

                            first,

                            second
                        )
                    )


    def test_pathways_do_not_overlap_gateway_plots(self):

        for count in range(1, 27):

            with self.subTest(count=count):

                infrastructure = (
                    self.create_infrastructure(count)
                )

                for pathway in infrastructure.pathways:

                    for placement in (
                        infrastructure.layout.placements
                    ):

                        self.assertFalse(

                            self.rectangles_overlap(

                                pathway,

                                placement.reserved_plot
                            )
                        )


    def test_pathways_inside_environment_bounds(self):

        infrastructure = self.create_infrastructure(
            26
        )

        bounds = infrastructure.layout.bounds

        for pathway in infrastructure.pathways:

            for x, y in pathway.corners:

                self.assertTrue(

                    bounds.contains(

                        x,

                        y
                    )
                )


    def test_custom_starting_angle(self):

        self.engine = DriveHubLayoutEngine(

            layout_properties=DriveHubLayoutProperties(

                starting_angle=37.0
            )
        )

        infrastructure = self.create_infrastructure(
            9
        )

        for placement, pathway in zip(

            infrastructure.layout.placements,

            infrastructure.pathways
        ):

            plot = placement.reserved_plot

            self.assertEqual(

                pathway.heading,

                plot.heading
            )

            self.assert_point(

                pathway.local_to_world(

                    0.0,

                    -pathway.half_depth
                ),

                plot.local_to_world(

                    0.0,

                    plot.half_depth
                )
            )


    def test_surface_vertex_count(self):

        infrastructure = self.create_infrastructure(
            6
        )

        geom_node = infrastructure.surface_node.node()

        geom = geom_node.getGeom(
            0
        )

        vertex_data = geom.getVertexData()

        # Four vertices for each plot and pathway.

        expected_count = (

            6

            * 2

            * 4
        )

        self.assertEqual(

            vertex_data.getNumRows(),

            expected_count
        )


    def test_surface_triangle_count(self):

        infrastructure = self.create_infrastructure(
            6
        )

        geom = (
            infrastructure.surface_node.node().getGeom(0)
        )

        primitive = geom.getPrimitive(
            0
        )

        # Two triangles for each plot and pathway.

        expected_count = (

            6

            * 2

            * 2
        )

        self.assertEqual(

            primitive.getNumPrimitives(),

            expected_count
        )


    def test_missing_reserved_plot_rejected(self):

        layout = self.create_layout(
            1
        )

        placement = replace(

            layout.placements[0],

            reserved_plot=None
        )

        layout = replace(

            layout,

            placements=(placement,)
        )

        with self.assertRaises(ValueError):

            DriveHubInfrastructure(

                parent=self.parent,

                layout=layout
            )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_misaligned_plot_rejected(self):

        layout = self.create_layout(
            1
        )

        placement = layout.placements[0]

        plot = replace(

            placement.reserved_plot,

            heading=90.0
        )

        placement = replace(

            placement,

            heading=plot.heading,

            reserved_plot=plot,

            reserved_bounds=plot.bounds
        )

        layout = replace(

            layout,

            placements=(placement,)
        )

        with self.assertRaises(ValueError):

            DriveHubInfrastructure(

                parent=self.parent,

                layout=layout
            )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_pathway_geometry_is_deterministic(self):

        infrastructure = self.create_infrastructure(
            7
        )

        first = infrastructure.pathways

        infrastructure.create()

        second = infrastructure.pathways

        self.assertEqual(

            first,

            second
        )


    def test_recreation_does_not_duplicate_nodes(self):

        infrastructure = self.create_infrastructure(
            6
        )

        infrastructure.create()

        infrastructure.create()

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )

        self.assertEqual(

            infrastructure.node.getNumChildren(),

            3
        )

        self.assertEqual(

            infrastructure.pathway_count,

            6
        )


    def test_destroy_removes_scene_graph(self):

        infrastructure = self.create_infrastructure(
            6
        )

        infrastructure.destroy()

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )

        self.assertFalse(
            infrastructure.is_materialised
        )


    def test_destroy_clears_references(self):

        infrastructure = self.create_infrastructure(
            6
        )

        infrastructure.destroy()

        self.assertIsNone(
            infrastructure.node
        )

        self.assertIsNone(
            infrastructure.surface_node
        )

        self.assertIsNone(
            infrastructure.boundary_node
        )

        self.assertIsNone(
            infrastructure.centre_line_node
        )

        self.assertEqual(

            infrastructure.pathways,

            ()
        )


    def test_destroy_is_idempotent(self):

        infrastructure = self.create_infrastructure(
            6
        )

        infrastructure.destroy()

        infrastructure.destroy()

        self.assertFalse(
            infrastructure.is_materialised
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_recreation_after_destroy(self):

        infrastructure = self.create_infrastructure(
            6
        )

        infrastructure.destroy()

        infrastructure.create()

        self.assertTrue(
            infrastructure.is_materialised
        )

        self.assertEqual(

            infrastructure.pathway_count,

            6
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.parent.attachNewNode(
            "unrelated"
        )

        infrastructure = self.create_infrastructure(
            6
        )

        infrastructure.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )