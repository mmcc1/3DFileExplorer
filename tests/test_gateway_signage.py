import unittest

from unittest.mock import patch

from panda3d.core import NodePath

from panda3d.core import Texture

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from models.drive_metadata import DriveMetadata

from models.drive_type import DriveType

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.gateway_metadata_texture import (
    GatewayMetadataTexture
)

from rendering.drive_gateway_metadata_texture import (
    DriveGatewayMetadataTexture
)

from rendering.gateway_signage import GatewaySignage


class GatewaySignageTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.signages = []


    def tearDown(self):

        try:

            for signage in self.signages:

                signage.destroy()

        finally:

            self.root.removeNode()


    def create_metadata(
        self,
        gateway_type
    ):

        if gateway_type == GatewayType.DRIVE_HUB:

            name = "Drive Hub"

            destination_path = None

        else:

            name = "C:"

            destination_path = "C:\\"

        metadata = GatewayMetadata(

            name=name,

            destination_path=destination_path,

            gateway_type=gateway_type
        )

        return metadata


    def create_signage(
        self,
        gateway_type=GatewayType.DRIVE_HUB,
        metadata=None
    ):

        if metadata is None:

            metadata = self.create_metadata(
                gateway_type
            )

        properties = GatewayVisualProperties(
            gateway_type=metadata.gateway_type
        )

        signage = GatewaySignage(

            parent=self.root,

            metadata=metadata,

            visual_properties=properties
        )

        self.signages.append(
            signage
        )

        return signage


    def create_drive_metadata(self):

        drive = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        return metadata


    def test_drive_hub_signage_created(self):

        signage = self.create_signage()

        self.assertIsNotNone(
            signage.node
        )

        self.assertFalse(
            signage.node.isEmpty()
        )


    def test_drive_hub_signage_parent(self):

        signage = self.create_signage()

        self.assertEqual(

            signage.node.getParent(),

            self.root
        )


    def test_drive_hub_metadata_retained(self):

        signage = self.create_signage()

        self.assertEqual(

            signage.metadata.name,

            "Drive Hub"
        )

        self.assertIsNone(
            signage.metadata.destination_path
        )


    def test_drive_hub_uses_standard_texture_generator(self):

        signage = self.create_signage()

        generator = signage.create_texture_generator()

        self.assertIs(

            type(generator),

            GatewayMetadataTexture
        )


    def test_drive_uses_specialised_texture_generator(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata=metadata
        )

        generator = signage.create_texture_generator()

        self.assertIs(

            type(generator),

            DriveGatewayMetadataTexture
        )


    def test_header_texture_available(self):

        signage = self.create_signage()

        self.assertIsInstance(

            signage.header_texture,

            Texture
        )


    def test_top_texture_available(self):

        signage = self.create_signage()

        self.assertIsInstance(

            signage.top_texture,

            Texture
        )


    def test_three_signage_panels_created(self):

        signage = self.create_signage()

        self.assertEqual(

            signage.node.getNumChildren(),

            3
        )


    def test_front_panel_created(self):

        signage = self.create_signage()

        panel = signage.node.find(
            "**/gateway_front_signage"
        )

        self.assertFalse(
            panel.isEmpty()
        )

        self.assertEqual(

            panel.getTexture(),

            signage.header_texture
        )


    def test_rear_panel_created(self):

        signage = self.create_signage()

        panel = signage.node.find(
            "**/gateway_rear_signage"
        )

        self.assertFalse(
            panel.isEmpty()
        )

        self.assertEqual(

            panel.getTexture(),

            signage.header_texture
        )


    def test_top_panel_created(self):

        signage = self.create_signage()

        panel = signage.node.find(
            "**/gateway_top_signage"
        )

        self.assertFalse(
            panel.isEmpty()
        )

        self.assertEqual(

            panel.getTexture(),

            signage.top_texture
        )


    def test_front_panel_position(self):

        signage = self.create_signage()

        panel = signage.node.find(
            "**/gateway_front_signage"
        )

        properties = signage.visual_properties

        expected_y = (

            -properties.depth / 2

            - signage.surface_offset
        )

        expected_z = (

            properties.entrance_height

            + properties.header_height / 2
        )

        self.assertAlmostEqual(

            panel.getY(),

            expected_y,

            places=5
        )

        self.assertAlmostEqual(

            panel.getZ(),

            expected_z,

            places=5
        )


    def test_rear_panel_orientation(self):

        signage = self.create_signage()

        panel = signage.node.find(
            "**/gateway_rear_signage"
        )

        self.assertAlmostEqual(

            panel.getH() % 360.0,

            180.0
        )


    def test_top_panel_orientation(self):

        signage = self.create_signage()

        panel = signage.node.find(
            "**/gateway_top_signage"
        )

        self.assertAlmostEqual(

            panel.getP(),

            -90.0
        )


    def test_all_gateway_types_support_signage(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                signage = self.create_signage(
                    gateway_type=gateway_type
                )

                self.assertFalse(
                    signage.node.isEmpty()
                )

                self.assertEqual(

                    signage.node.getNumChildren(),

                    3
                )


    def test_destroy_removes_signage_node(self):

        signage = self.create_signage()

        signage.destroy()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )

        self.assertIsNone(
            signage.node
        )


    def test_destroy_releases_texture_references(self):

        signage = self.create_signage()

        signage.destroy()

        self.assertIsNone(
            signage.header_texture
        )

        self.assertIsNone(
            signage.top_texture
        )


    def test_repeated_destruction(self):

        signage = self.create_signage()

        signage.destroy()

        signage.destroy()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_recreate_signage(self):

        signage = self.create_signage()

        signage.create()

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )

        self.assertEqual(

            signage.node.getNumChildren(),

            3
        )


    def test_independent_signage_lifecycle(self):

        first = self.create_signage()

        second = self.create_signage()

        first.destroy()

        self.assertFalse(
            second.node.isEmpty()
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


    def test_texture_creation_failure_removes_node(self):

        with patch.object(

            GatewayMetadataTexture,

            "create_header_texture",

            side_effect=RuntimeError(
                "Texture creation failed."
            )

        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Texture creation failed"
            ):

                self.create_signage()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_panel_creation_failure_removes_node(self):

        with patch.object(

            GatewaySignage,

            "create_rear_panel",

            side_effect=RuntimeError(
                "Panel creation failed."
            )

        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Panel creation failed"
            ):

                self.create_signage()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_destruction_preserves_unrelated_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated"
        )

        signage = self.create_signage()

        signage.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(

            unrelated.getParent(),

            self.root
        )

        self.assertEqual(

            self.root.getNumChildren(),

            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )