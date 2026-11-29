import unittest

from dataclasses import replace

from unittest.mock import patch

from panda3d.core import NodePath

from layout.environment_bounds import EnvironmentBounds

from layout.gateway_district_planner import (
    GatewayDistrictPlanner
)

from layout.gateway_layout_properties import (
    GatewayLayoutProperties
)

from layout.gateway_layout_item import GatewayLayoutItem

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.gateway_infrastructure import (
    GatewayInfrastructure
)

from rendering.infrastructure_visual_properties import (
    InfrastructureVisualProperties
)


class GatewayInfrastructureTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.properties = InfrastructureVisualProperties()

        self.planner = GatewayDistrictPlanner(

            layout_properties=GatewayLayoutProperties()
        )

        self.city_bounds = EnvironmentBounds(

            minimum_x=-50.0,

            maximum_x=50.0,

            minimum_y=-50.0,

            maximum_y=50.0
        )

        self.infrastructure = None


    def tearDown(self):

        if self.infrastructure is not None:

            self.infrastructure.destroy()

        self.root.removeNode()


    def create_item(
        self,
        gateway_type,
        name,
        destination_path
    ):

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination_path,

            gateway_type=gateway_type
        )

        visual_properties = GatewayVisualProperties(

            gateway_type=gateway_type
        )

        item = GatewayLayoutItem(

            metadata=metadata,

            visual_properties=visual_properties
        )

        return item


    def create_child_item(self):

        return self.create_item(

            gateway_type=GatewayType.CHILD_DIRECTORY,

            name="Documents",

            destination_path=r"C:\Documents"
        )


    def create_parent_item(self):

        return self.create_item(

            gateway_type=GatewayType.PARENT_DIRECTORY,

            name="C:",

            destination_path="C:\\"
        )


    def create_drive_item(self):

        return self.create_item(

            gateway_type=GatewayType.DRIVE,

            name="D:",

            destination_path="D:\\"
        )


    def create_drive_hub_item(self):

        return self.create_item(

            gateway_type=GatewayType.DRIVE_HUB,

            name="Drive Hub",

            destination_path=None
        )


    def create_district(
        self,
        gateway_items
    ):

        district = self.planner.create_district(

            city_bounds=self.city_bounds,

            gateway_items=gateway_items
        )

        return district


    def create_infrastructure(
        self,
        gateway_items,
        properties=None
    ):

        if properties is None:

            properties = self.properties

        district = self.create_district(
            gateway_items
        )

        self.infrastructure = GatewayInfrastructure(

            parent=self.root,

            district=district,

            visual_properties=properties
        )

        return self.infrastructure


    def assert_geometry_available(
        self,
        infrastructure
    ):

        surfaces = infrastructure.node.find(

            "**/gateway_district_surfaces"
        )

        boundaries = infrastructure.node.find(

            "**/gateway_district_boundaries"
        )

        self.assertFalse(
            surfaces.isEmpty()
        )

        self.assertFalse(
            boundaries.isEmpty()
        )


    def test_child_plot_colour(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_child_item(),
            )
        )

        colour = infrastructure.get_plot_colour(

            GatewayType.CHILD_DIRECTORY
        )

        self.assertEqual(

            colour,

            self.properties.gateway_plot_colour
        )


    def test_parent_plot_colour(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_parent_item(),
            )
        )

        colour = infrastructure.get_plot_colour(

            GatewayType.PARENT_DIRECTORY
        )

        self.assertEqual(

            colour,

            self.properties.parent_plot_colour
        )


    def test_drive_plot_colour(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_item(),
            )
        )

        colour = infrastructure.get_plot_colour(

            GatewayType.DRIVE
        )

        self.assertEqual(

            colour,

            self.properties.drive_plot_colour
        )


    def test_drive_hub_plot_colour(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        colour = infrastructure.get_plot_colour(

            GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            colour,

            self.properties.drive_plot_colour
        )


    def test_drive_and_drive_hub_share_plot_colour(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        drive_colour = infrastructure.get_plot_colour(

            GatewayType.DRIVE
        )

        hub_colour = infrastructure.get_plot_colour(

            GatewayType.DRIVE_HUB
        )

        self.assertEqual(

            drive_colour,

            hub_colour
        )


    def test_custom_drive_plot_colour(self):

        custom_colour = (

            0.8, 0.2, 0.9, 1.0
        )

        properties = replace(

            self.properties,

            drive_plot_colour=custom_colour
        )

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            ),

            properties=properties
        )

        for gateway_type in (

            GatewayType.DRIVE,

            GatewayType.DRIVE_HUB
        ):

            with self.subTest(
                gateway_type=gateway_type
            ):

                self.assertEqual(

                    infrastructure.get_plot_colour(
                        gateway_type
                    ),

                    custom_colour
                )


    def test_drive_hub_only_infrastructure(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.assertFalse(
            infrastructure.node.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )

        self.assertEqual(

            infrastructure.district.gateway_count,

            1
        )

        self.assertIsNone(
            infrastructure.district.parent_gateway
        )

        self.assertTrue(
            infrastructure.district.has_return_gateway
        )

        self.assert_geometry_available(
            infrastructure
        )


    def test_drive_hub_and_child_infrastructure(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_child_item()
            )
        )

        self.assertEqual(

            infrastructure.district.gateway_count,

            2
        )

        self.assert_geometry_available(
            infrastructure
        )


    def test_parent_and_child_infrastructure(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(

                self.create_parent_item(),

                self.create_child_item()
            )
        )

        self.assertEqual(

            infrastructure.district.gateway_count,

            2
        )

        self.assert_geometry_available(
            infrastructure
        )


    def test_destination_only_infrastructure(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(

                self.create_child_item(),

                self.create_drive_item()
            )
        )

        self.assertFalse(
            infrastructure.district.has_return_gateway
        )

        self.assert_geometry_available(
            infrastructure
        )


    def test_infrastructure_parent(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        self.assertEqual(

            infrastructure.node.getParent(),

            self.root
        )


    def test_reserved_plots_drawn(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_child_item()
            )
        )

        with patch.object(

            infrastructure,

            "draw_rectangle",

            wraps=infrastructure.draw_rectangle

        ) as draw_rectangle:

            infrastructure.create()

            drawn_bounds = tuple(

                call.args[1]

                for call in draw_rectangle.call_args_list
            )

        expected_bounds = (

            infrastructure.district.bounds,

            *(
                placement.reserved_bounds

                for placement in
                infrastructure.district.placements
            )
        )

        self.assertEqual(

            drawn_bounds,

            expected_bounds
        )


    def test_plot_colours_resolved_for_all_placements(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(

                self.create_drive_hub_item(),

                self.create_child_item(),

                self.create_drive_item()
            )
        )

        with patch.object(

            infrastructure,

            "get_plot_colour",

            wraps=infrastructure.get_plot_colour

        ) as get_plot_colour:

            infrastructure.create()

            gateway_types = tuple(

                call.args[0]

                for call in get_plot_colour.call_args_list
            )

        expected_types = tuple(

            placement.gateway_type

            for placement in
            infrastructure.district.placements
        )

        self.assertEqual(

            gateway_types,

            expected_types
        )


    def test_corridor_edges_drawn(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        with patch.object(

            infrastructure,

            "draw_corridor_edges",

            wraps=infrastructure.draw_corridor_edges

        ) as draw_corridor_edges:

            infrastructure.create()

            drawn_bounds = tuple(

                call.args[1]

                for call in
                draw_corridor_edges.call_args_list
            )

        self.assertEqual(

            drawn_bounds,

            (

                infrastructure.district.corridor_bounds,

                infrastructure.district.connecting_street_bounds
            )
        )


    def test_recreate_infrastructure(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        previous_node = infrastructure.node

        previous_child_count = (
            previous_node.getNumChildren()
        )

        infrastructure.create()

        self.assertTrue(
            previous_node.isEmpty()
        )

        self.assertFalse(
            infrastructure.node.isEmpty()
        )

        self.assertEqual(

            infrastructure.node.getNumChildren(),

            previous_child_count
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )

        self.assert_geometry_available(
            infrastructure
        )


    def test_destroy_infrastructure(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        node = infrastructure.node

        infrastructure.destroy()

        self.assertIsNone(
            infrastructure.node
        )

        self.assertTrue(
            node.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_repeated_destruction(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        infrastructure.destroy()

        infrastructure.destroy()

        self.assertIsNone(
            infrastructure.node
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_create_after_destruction(self):

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        infrastructure.destroy()

        infrastructure.create()

        self.assertFalse(
            infrastructure.node.isEmpty()
        )

        self.assert_geometry_available(
            infrastructure
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_surface_creation_failure_cleanup(self):

        district = self.create_district(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        with patch.object(

            GatewayInfrastructure,

            "create_surfaces",

            side_effect=RuntimeError(
                "Surface creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Surface creation failed"
            ):

                GatewayInfrastructure(

                    parent=self.root,

                    district=district,

                    visual_properties=self.properties
                )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_boundary_creation_failure_cleanup(self):

        district = self.create_district(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        with patch.object(

            GatewayInfrastructure,

            "create_boundaries",

            side_effect=RuntimeError(
                "Boundary creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Boundary creation failed"
            ):

                GatewayInfrastructure(

                    parent=self.root,

                    district=district,

                    visual_properties=self.properties
                )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated_node"
        )

        infrastructure = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        infrastructure.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_independent_infrastructure(self):

        first = self.create_infrastructure(

            gateway_items=(
                self.create_drive_hub_item(),
            )
        )

        second = GatewayInfrastructure(

            parent=self.root,

            district=first.district,

            visual_properties=self.properties
        )

        try:

            self.assertEqual(

                self.root.getNumChildren(),

                2
            )

            first.destroy()

            self.assertFalse(
                second.node.isEmpty()
            )

            self.assert_geometry_available(
                second
            )

            self.assertEqual(

                self.root.getNumChildren(),

                1
            )

        finally:

            second.destroy()


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )