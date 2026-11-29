import unittest

from unittest.mock import patch

from panda3d.core import NodePath

from models.drive_metadata import DriveMetadata

from models.drive_type import DriveType

from models.drive_gateway_metadata import (
    DriveGatewayMetadata
)

from models.drive_storage_information import (
    DriveStorageInformation
)

from models.gateway_metadata import GatewayMetadata

from models.gateway_type import GatewayType

from spatial.gateway_visual_properties import (
    GatewayVisualProperties
)

from rendering.gateway_signage import GatewaySignage

from rendering.gateway_metadata_texture import (
    GatewayMetadataTexture
)

from rendering.drive_gateway_metadata_texture import (
    DriveGatewayMetadataTexture
)

from rendering.directory_gateway import DirectoryGateway


class DriveGatewaySignageTests(unittest.TestCase):

    def setUp(self):

        self.parent = NodePath(
            "test_render"
        )

        self.signage = None

        self.gateway = None


    def tearDown(self):

        if self.gateway is not None:

            self.gateway.destroy()

        if self.signage is not None:

            self.signage.destroy()

        self.parent.removeNode()


    def create_drive_metadata(self):

        information = DriveStorageInformation(

            total_bytes=1000,

            total_free_bytes=400,

            available_free_bytes=250
        )

        drive = DriveMetadata(

            letter="C",

            drive_type=DriveType.FIXED,

            storage_information=information
        )

        metadata = DriveGatewayMetadata.from_drive(
            drive
        )

        return metadata


    def create_generic_metadata(
        self,
        gateway_type
    ):

        metadata = GatewayMetadata(

            name="Test gateway",

            destination_path="C:\\",

            gateway_type=gateway_type
        )

        return metadata


    def create_signage(
        self,
        metadata
    ):

        properties = GatewayVisualProperties(

            gateway_type=metadata.gateway_type
        )

        self.signage = GatewaySignage(

            parent=self.parent,

            metadata=metadata,

            visual_properties=properties
        )

        return self.signage


    def test_specialised_texture_generator_selected(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        generator = signage.create_texture_generator()

        self.assertIsInstance(

            generator,

            DriveGatewayMetadataTexture
        )


    def test_generic_drive_texture_generator_selected(self):

        metadata = self.create_generic_metadata(

            GatewayType.DRIVE
        )

        signage = self.create_signage(
            metadata
        )

        generator = signage.create_texture_generator()

        self.assertIs(

            type(generator),

            GatewayMetadataTexture
        )


    def test_child_texture_generator_unchanged(self):

        metadata = self.create_generic_metadata(

            GatewayType.CHILD_DIRECTORY
        )

        signage = self.create_signage(
            metadata
        )

        generator = signage.create_texture_generator()

        self.assertIs(

            type(generator),

            GatewayMetadataTexture
        )


    def test_parent_texture_generator_unchanged(self):

        metadata = self.create_generic_metadata(

            GatewayType.PARENT_DIRECTORY
        )

        signage = self.create_signage(
            metadata
        )

        generator = signage.create_texture_generator()

        self.assertIs(

            type(generator),

            GatewayMetadataTexture
        )


    def test_specialised_texture_names(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        self.assertEqual(

            signage.header_texture.getName(),

            "drive_gateway_metadata_header"
        )

        self.assertEqual(

            signage.top_texture.getName(),

            "drive_gateway_metadata_top"
        )


    def test_generic_texture_names_unchanged(self):

        metadata = self.create_generic_metadata(

            GatewayType.CHILD_DIRECTORY
        )

        signage = self.create_signage(
            metadata
        )

        self.assertEqual(

            signage.header_texture.getName(),

            "gateway_metadata_header"
        )

        self.assertEqual(

            signage.top_texture.getName(),

            "gateway_metadata_top"
        )


    def test_signage_panel_count(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        self.assertEqual(

            signage.node.getNumChildren(),

            3
        )


    def test_signage_panel_names(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        names = {

            child.getName()

            for child in signage.node.getChildren()
        }

        self.assertEqual(

            names,

            {

                "gateway_front_signage",

                "gateway_rear_signage",

                "gateway_top_signage"
            }
        )


    def test_front_and_rear_share_header_texture(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        front = signage.node.find(
            "gateway_front_signage"
        )

        rear = signage.node.find(
            "gateway_rear_signage"
        )

        self.assertEqual(

            front.getTexture(),

            signage.header_texture
        )

        self.assertEqual(

            rear.getTexture(),

            signage.header_texture
        )


    def test_top_panel_uses_top_texture(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        top = signage.node.find(
            "gateway_top_signage"
        )

        self.assertEqual(

            top.getTexture(),

            signage.top_texture
        )


    def test_destroy_releases_signage_resources(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        signage.destroy()

        self.assertIsNone(
            signage.node
        )

        self.assertIsNone(
            signage.header_texture
        )

        self.assertIsNone(
            signage.top_texture
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_recreation_does_not_duplicate_panels(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        signage.create()

        self.assertEqual(

            self.parent.getNumChildren(),

            1
        )

        self.assertEqual(

            signage.node.getNumChildren(),

            3
        )


    def test_texture_generation_failure_cleanup(self):

        metadata = self.create_drive_metadata()

        with patch.object(

            DriveGatewayMetadataTexture,

            "create_header_texture",

            side_effect=RuntimeError(
                "Texture generation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Texture generation failed."
            ):

                self.create_signage(
                    metadata
                )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_partial_texture_generation_failure_cleanup(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        with patch.object(

            DriveGatewayMetadataTexture,

            "create_top_texture",

            side_effect=RuntimeError(
                "Top texture generation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Top texture generation failed."
            ):

                signage.create()

        self.assertIsNone(
            signage.node
        )

        self.assertIsNone(
            signage.header_texture
        )

        self.assertIsNone(
            signage.top_texture
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_partial_panel_creation_failure_cleanup(self):

        metadata = self.create_drive_metadata()

        signage = self.create_signage(
            metadata
        )

        with patch.object(

            signage,

            "create_rear_panel",

            side_effect=RuntimeError(
                "Rear panel creation failed."
            )
        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Rear panel creation failed."
            ):

                signage.create()

        self.assertIsNone(
            signage.node
        )

        self.assertIsNone(
            signage.header_texture
        )

        self.assertIsNone(
            signage.top_texture
        )

        self.assertEqual(

            self.parent.getNumChildren(),

            0
        )


    def test_directory_gateway_uses_specialised_signage(self):

        metadata = self.create_drive_metadata()

        properties = GatewayVisualProperties(

            gateway_type=GatewayType.DRIVE
        )

        self.gateway = DirectoryGateway(

            parent=self.parent,

            position=(0.0, 0.0, 0.0),

            visual_properties=properties,

            metadata=metadata
        )

        self.assertIsNotNone(
            self.gateway.signage
        )

        self.assertEqual(

            self.gateway.signage.header_texture.getName(),

            "drive_gateway_metadata_header"
        )

        self.assertEqual(

            self.gateway.signage.top_texture.getName(),

            "drive_gateway_metadata_top"
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )