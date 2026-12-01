import unittest

from unittest.mock import patch

from panda3d.core import NodePath

from filesystem.synthetic_filesystem import SyntheticFilesystem

from rendering.directory_gateway import DirectoryGateway

from spatial.gateway_energy_properties import (
    GatewayEnergyProperties
)

from rendering.gateway_signage import GatewaySignage

from rendering.gateway_metadata_texture import (
    GatewayMetadataTexture
)

class DirectoryGatewayTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        filesystem = SyntheticFilesystem(
            seed=42
        )

        items = filesystem.create_gateways(
            count=1,
            include_parent=False,
            include_drive=False
        )

        self.item = items[0]

        self.position = (
            12.0,
            -8.0,
            0.0
        )

        self.heading = 90.0

        self.gateways = []


    def tearDown(self):

        try:

            for gateway in reversed(
                self.gateways
            ):

                gateway.destroy()

        finally:

            self.root.removeNode()


    def create_gateway(
        self,
        **arguments
    ):

        parameters = {

            "parent": self.root,

            "position": self.position,

            "visual_properties":
                self.item.visual_properties,

            "heading": self.heading,

            "metadata": self.item.metadata
        }

        parameters.update(
            arguments
        )

        gateway = DirectoryGateway(
            **parameters
        )

        self.gateways.append(
            gateway
        )

        return gateway


    def get_geometry_count(
        self,
        gateway
    ):

        geometry = gateway.node.findAllMatches(
            "**/+GeomNode"
        )

        return geometry.getNumPaths()


    def assert_structure_present(
        self,
        gateway
    ):

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )


    def assert_structure_absent(
        self,
        gateway
    ):

        self.assertIsNone(
            gateway.left_pillar
        )

        self.assertIsNone(
            gateway.right_pillar
        )

        self.assertIsNone(
            gateway.header
        )


    def test_default_structure_configuration(self):

        gateway = self.create_gateway()

        self.assertTrue(
            gateway.include_structure
        )

        self.assert_structure_present(
            gateway
        )


    def test_default_geometry_count(self):

        gateway = self.create_gateway()

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_explicit_structure_configuration(self):

        gateway = self.create_gateway(
            include_structure=True
        )

        self.assertTrue(
            gateway.include_structure
        )

        self.assert_structure_present(
            gateway
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_structure_disabled(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertFalse(
            gateway.include_structure
        )

        self.assert_structure_absent(
            gateway
        )


    def test_structure_disabled_geometry_count(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            4
        )


    def test_structure_disabled_preserves_root(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertIsNotNone(
            gateway.node
        )

        self.assertFalse(
            gateway.node.isEmpty()
        )

        self.assertEqual(
            gateway.node.getName(),
            "directory_gateway"
        )

        self.assertEqual(
            gateway.node.getParent(),
            self.root
        )


    def test_structure_disabled_preserves_metadata(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertIs(
            gateway.metadata,
            self.item.metadata
        )


    def test_structure_disabled_preserves_visual_properties(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertIs(
            gateway.visual_properties,
            self.item.visual_properties
        )


    def test_structure_disabled_preserves_position(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertEqual(
            gateway.position,
            self.position
        )

        self.assertEqual(
            tuple(gateway.node.getPos()),
            self.position
        )


    def test_structure_disabled_preserves_heading(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertEqual(
            gateway.heading,
            self.heading
        )

        self.assertAlmostEqual(
            gateway.node.getH(),
            self.heading
        )


    def test_structure_disabled_preserves_signage(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertIsNotNone(
            gateway.signage
        )

        self.assertFalse(
            gateway.signage.node.isEmpty()
        )

        self.assertEqual(
            gateway.signage.node.getParent(),
            gateway.node
        )

        geometry = gateway.signage.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry.getNumPaths(),
            3
        )


    def test_structure_disabled_preserves_energy_field(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        self.assertIsNotNone(
            gateway.energy_field
        )

        self.assertFalse(
            gateway.energy_field.node.isEmpty()
        )

        self.assertEqual(
            gateway.energy_field.node.getParent(),
            gateway.node
        )

        geometry = gateway.energy_field.node.findAllMatches(
            "**/+GeomNode"
        )

        self.assertEqual(
            geometry.getNumPaths(),
            1
        )


    def test_structure_disabled_preserves_animation_phase(self):

        gateway = self.create_gateway(
            include_structure=False,
            animation_phase=3.5
        )

        self.assertEqual(
            gateway.animation_phase,
            3.5
        )

        self.assertEqual(
            gateway.energy_field.animation_phase,
            3.5
        )


    def test_structural_creation_methods_are_not_called(self):

        with patch.object(
            DirectoryGateway,
            "create_pillars"
        ) as create_pillars:

            with patch.object(
                DirectoryGateway,
                "create_header"
            ) as create_header:

                gateway = self.create_gateway(
                    include_structure=False
                )

                create_pillars.assert_not_called()

                create_header.assert_not_called()

        self.assert_structure_absent(
            gateway
        )


    def test_without_structure_or_metadata(self):

        gateway = self.create_gateway(
            include_structure=False,
            metadata=None
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNotNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            1
        )


    def test_without_structure_or_energy(self):

        properties = GatewayEnergyProperties(
            enabled=False
        )

        gateway = self.create_gateway(
            include_structure=False,
            energy_properties=properties
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNotNone(
            gateway.signage
        )

        self.assertIsNotNone(
            gateway.energy_field
        )

        self.assertIsNone(
            gateway.energy_field.node
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            3
        )


    def test_logical_gateway_without_geometry(self):

        properties = GatewayEnergyProperties(
            enabled=False
        )

        gateway = self.create_gateway(
            include_structure=False,
            metadata=None,
            energy_properties=properties
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertFalse(
            gateway.node.isEmpty()
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            0
        )


    def test_structure_disabled_allows_repositioning(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        position = (
            20.0,
            30.0,
            2.0
        )

        gateway.set_position(
            position
        )

        self.assertEqual(
            gateway.position,
            position
        )

        self.assertEqual(
            tuple(gateway.node.getPos()),
            position
        )

        self.assert_structure_absent(
            gateway
        )


    def test_structure_disabled_allows_rotation(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.set_heading(
            37.5
        )

        self.assertEqual(
            gateway.heading,
            37.5
        )

        self.assertAlmostEqual(
            gateway.node.getH(),
            37.5
        )

        self.assert_structure_absent(
            gateway
        )


    def test_structure_disabled_allows_energy_updates(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        properties = GatewayEnergyProperties(
            opacity=0.5
        )

        gateway.set_energy_properties(
            properties
        )

        self.assertIs(
            gateway.energy_properties,
            properties
        )

        self.assertIs(
            gateway.energy_field.energy_properties,
            properties
        )

        self.assert_structure_absent(
            gateway
        )


    def test_structure_disabled_allows_energy_disabling(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        properties = GatewayEnergyProperties(
            enabled=False
        )

        gateway.set_energy_properties(
            properties
        )

        self.assertIsNone(
            gateway.energy_field.node
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            3
        )


    def test_structure_disabled_allows_energy_reenabling(self):

        gateway = self.create_gateway(
            include_structure=False,
            energy_properties=GatewayEnergyProperties(
                enabled=False
            )
        )

        gateway.set_energy_properties(
            GatewayEnergyProperties(
                enabled=True
            )
        )

        self.assertIsNotNone(
            gateway.energy_field.node
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            4
        )

        self.assert_structure_absent(
            gateway
        )


    def test_invalid_structure_configuration(self):

        values = (

            None,

            0,

            1,

            "true",

            "false",

            ()
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_gateway(
                        include_structure=value
                    )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_with_structure(self):

        gateway = self.create_gateway()

        gateway.destroy()

        self.assertIsNone(
            gateway.node
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_without_structure(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.destroy()

        self.assertIsNone(
            gateway.node
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_destroy_preserves_logical_properties(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.destroy()

        self.assertFalse(
            gateway.include_structure
        )

        self.assertIs(
            gateway.metadata,
            self.item.metadata
        )

        self.assertIs(
            gateway.visual_properties,
            self.item.visual_properties
        )

        self.assertEqual(
            gateway.position,
            self.position
        )

        self.assertEqual(
            gateway.heading,
            self.heading
        )


    def test_repeated_destruction(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.destroy()

        gateway.destroy()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_recreation_with_structure(self):

        gateway = self.create_gateway()

        gateway.create()

        self.assertTrue(
            gateway.include_structure
        )

        self.assert_structure_present(
            gateway
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_recreation_without_structure(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.create()

        self.assertFalse(
            gateway.include_structure
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            4
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_recreation_after_destruction(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.destroy()

        gateway.create()

        self.assertFalse(
            gateway.include_structure
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            4
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_recreation_replaces_visual_components(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        original_signage = gateway.signage

        original_energy_field = gateway.energy_field

        gateway.create()

        self.assertIsNot(
            gateway.signage,
            original_signage
        )

        self.assertIsNot(
            gateway.energy_field,
            original_energy_field
        )

        self.assertIsNone(
            original_signage.node
        )

        self.assertIsNone(
            original_energy_field.node
        )


    def test_independent_structure_configurations(self):

        individual = self.create_gateway(
            include_structure=True
        )

        logical = self.create_gateway(
            include_structure=False
        )

        self.assert_structure_present(
            individual
        )

        self.assert_structure_absent(
            logical
        )

        self.assertEqual(
            self.get_geometry_count(individual),
            16
        )

        self.assertEqual(
            self.get_geometry_count(logical),
            4
        )

        self.assertEqual(
            self.root.getNumChildren(),
            2
        )


    def test_destroy_preserves_unrelated_nodes(self):

        unrelated = self.root.attachNewNode(
            "unrelated"
        )

        gateway = self.create_gateway(
            include_structure=False
        )

        gateway.destroy()

        self.assertFalse(
            unrelated.isEmpty()
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_pillar_construction_failure_cleanup(self):

        with patch.object(
            DirectoryGateway,
            "create_pillars",
            side_effect=RuntimeError(
                "Pillar construction failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Pillar construction failed."
            ):

                self.create_gateway()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_header_construction_failure_cleanup(self):

        with patch.object(
            DirectoryGateway,
            "create_header",
            side_effect=RuntimeError(
                "Header construction failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Header construction failed."
            ):

                self.create_gateway()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_signage_construction_failure_with_structure(self):

        with patch.object(
            DirectoryGateway,
            "create_signage",
            side_effect=RuntimeError(
                "Signage construction failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Signage construction failed."
            ):

                self.create_gateway()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_signage_construction_failure_without_structure(self):

        with patch.object(
            DirectoryGateway,
            "create_signage",
            side_effect=RuntimeError(
                "Signage construction failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Signage construction failed."
            ):

                self.create_gateway(
                    include_structure=False
                )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_energy_construction_failure_with_structure(self):

        with patch.object(
            DirectoryGateway,
            "create_energy_field",
            side_effect=RuntimeError(
                "Energy construction failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Energy construction failed."
            ):

                self.create_gateway()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_energy_construction_failure_without_structure(self):

        with patch.object(
            DirectoryGateway,
            "create_energy_field",
            side_effect=RuntimeError(
                "Energy construction failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Energy construction failed."
            ):

                self.create_gateway(
                    include_structure=False
                )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_failed_recreation_cleanup(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        with patch.object(
            gateway,
            "create_energy_field",
            side_effect=RuntimeError(
                "Recreation failed."
            )
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Recreation failed."
            ):

                gateway.create()

        self.assertIsNone(
            gateway.node
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_recovery_after_failed_recreation(self):

        gateway = self.create_gateway(
            include_structure=False
        )

        with patch.object(
            gateway,
            "create_signage",
            side_effect=RuntimeError(
                "Recreation failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                gateway.create()

        gateway.create()

        self.assertFalse(
            gateway.include_structure
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            4
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_default_signage_configuration(self):

        gateway = self.create_gateway()

        self.assertTrue(
            gateway.include_signage
        )

        self.assertTrue(
            gateway.has_signage_metadata
        )

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertTrue(
            gateway.is_signage_visible
        )


    def test_explicit_signage_configuration(self):

        gateway = self.create_gateway(
            include_signage=True
        )

        self.assertTrue(
            gateway.include_signage
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_signage_disabled(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        self.assertFalse(
            gateway.include_signage
        )

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertTrue(
            gateway.has_signage_metadata
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        self.assertIsNone(
            gateway.signage
        )


    def test_invalid_signage_configuration(self):

        values = (

            None,

            0,

            1,

            "true",

            "false",

            ()
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaisesRegex(

                    ValueError,

                    "Include signage must be a boolean"
                ):

                    self.create_gateway(
                        include_signage=value
                    )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_signage_disabled_skips_creation(self):

        with patch.object(

            DirectoryGateway,

            "create_signage"

        ) as create_signage:

            gateway = self.create_gateway(
                include_signage=False
            )

            create_signage.assert_not_called()

        self.assertIsNone(
            gateway.signage
        )


    def test_signage_disabled_skips_texture_generation(self):

        with patch.object(

            GatewayMetadataTexture,

            "create_header_texture"

        ) as create_header_texture:

            with patch.object(

                GatewayMetadataTexture,

                "create_top_texture"

            ) as create_top_texture:

                self.create_gateway(
                    include_signage=False
                )

                create_header_texture.assert_not_called()

                create_top_texture.assert_not_called()


    def test_structure_and_signage_configurations(self):

        configurations = (

            (True, True, 16),

            (True, False, 13),

            (False, True, 4),

            (False, False, 1)
        )

        for include_structure, include_signage, expected in configurations:

            with self.subTest(

                include_structure=include_structure,

                include_signage=include_signage
            ):

                gateway = self.create_gateway(

                    include_structure=include_structure,

                    include_signage=include_signage
                )

                self.assertEqual(
                    self.get_geometry_count(gateway),
                    expected
                )

                self.assertEqual(
                    gateway.is_signage_materialised,
                    include_signage
                )

                if include_structure:

                    self.assert_structure_present(
                        gateway
                    )

                else:

                    self.assert_structure_absent(
                        gateway
                    )

                self.assertIsNotNone(
                    gateway.energy_field
                )


    def test_logical_gateway_retains_metadata_without_geometry(self):

        gateway = self.create_gateway(

            include_structure=False,

            include_signage=False,

            energy_properties=GatewayEnergyProperties(
                enabled=False
            )
        )

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertTrue(
            gateway.has_signage_metadata
        )

        self.assertIs(
            gateway.metadata,
            self.item.metadata
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            0
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )


    def test_deferred_signage_creation(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        gateway.create_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertTrue(
            gateway.is_signage_visible
        )

        self.assertIsInstance(
            gateway.signage,
            GatewaySignage
        )

        self.assertEqual(
            gateway.signage.node.getParent(),
            gateway.node
        )

        self.assertEqual(
            gateway.signage.node.getNumChildren(),
            3
        )

        self.assertIsNotNone(
            gateway.signage.header_texture
        )

        self.assertIsNotNone(
            gateway.signage.top_texture
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )

        self.assertFalse(
            gateway.include_signage
        )


    def test_deferred_signage_creation_without_structure(self):

        gateway = self.create_gateway(

            include_structure=False,

            include_signage=False
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            1
        )

        gateway.create_signage()

        self.assert_structure_absent(
            gateway
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            4
        )


    def test_repeated_signage_creation_preserves_resources(self):

        gateway = self.create_gateway()

        original_signage = gateway.signage

        original_node = original_signage.node

        original_header_texture = (
            original_signage.header_texture
        )

        original_top_texture = (
            original_signage.top_texture
        )

        gateway.create_signage()

        gateway.create_signage()

        self.assertIs(
            gateway.signage,
            original_signage
        )

        self.assertIs(
            gateway.signage.node,
            original_node
        )

        self.assertIs(
            gateway.signage.header_texture,
            original_header_texture
        )

        self.assertIs(
            gateway.signage.top_texture,
            original_top_texture
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_repeated_signage_creation_skips_texture_generation(self):

        gateway = self.create_gateway()

        with patch.object(

            GatewayMetadataTexture,

            "create_header_texture"

        ) as create_header_texture:

            with patch.object(

                GatewayMetadataTexture,

                "create_top_texture"

            ) as create_top_texture:

                gateway.create_signage()

                gateway.create_signage()

                create_header_texture.assert_not_called()

                create_top_texture.assert_not_called()


    def test_independent_signage_destruction(self):

        gateway = self.create_gateway()

        original_signage = gateway.signage

        gateway.destroy_signage()

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            original_signage.node
        )

        self.assertIsNone(
            original_signage.header_texture
        )

        self.assertIsNone(
            original_signage.top_texture
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )


    def test_repeated_signage_destruction(self):

        gateway = self.create_gateway()

        gateway.destroy_signage()

        gateway.destroy_signage()

        self.assertIsNone(
            gateway.signage
        )

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )


    def test_destroy_unmaterialised_signage(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        gateway.destroy_signage()

        self.assertIsNone(
            gateway.signage
        )

        self.assertTrue(
            gateway.is_materialised
        )


    def test_signage_rematerialisation(self):

        gateway = self.create_gateway()

        original_signage = gateway.signage

        original_header_texture = (
            original_signage.header_texture
        )

        original_top_texture = (
            original_signage.top_texture
        )

        gateway.destroy_signage()

        gateway.create_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertIsNot(
            gateway.signage,
            original_signage
        )

        self.assertIsNot(
            gateway.signage.header_texture,
            original_header_texture
        )

        self.assertIsNot(
            gateway.signage.top_texture,
            original_top_texture
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_signage_creation_replaces_released_component(self):

        gateway = self.create_gateway()

        original_signage = gateway.signage

        original_signage.destroy()

        self.assertFalse(
            gateway.is_signage_materialised
        )

        gateway.create_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertIsNot(
            gateway.signage,
            original_signage
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_signage_lifecycle_preserves_gateway_components(self):

        gateway = self.create_gateway()

        original_node = gateway.node

        original_left_pillar = gateway.left_pillar

        original_right_pillar = gateway.right_pillar

        original_header = gateway.header

        original_energy_field = gateway.energy_field

        original_energy_node = gateway.energy_field.node

        gateway.destroy_signage()

        gateway.create_signage()

        self.assertIs(
            gateway.node,
            original_node
        )

        self.assertIs(
            gateway.left_pillar,
            original_left_pillar
        )

        self.assertIs(
            gateway.right_pillar,
            original_right_pillar
        )

        self.assertIs(
            gateway.header,
            original_header
        )

        self.assertIs(
            gateway.energy_field,
            original_energy_field
        )

        self.assertIs(
            gateway.energy_field.node,
            original_energy_node
        )


    def test_signage_lifecycle_preserves_logical_properties(self):

        gateway = self.create_gateway()

        gateway.destroy_signage()

        gateway.create_signage()

        self.assertIs(
            gateway.metadata,
            self.item.metadata
        )

        self.assertIs(
            gateway.visual_properties,
            self.item.visual_properties
        )

        self.assertEqual(
            gateway.position,
            self.position
        )

        self.assertEqual(
            gateway.heading,
            self.heading
        )

        self.assertEqual(
            tuple(gateway.node.getPos()),
            self.position
        )

        self.assertAlmostEqual(
            gateway.node.getH(),
            self.heading
        )


    def test_signage_creation_without_metadata(self):

        gateway = self.create_gateway(
            metadata=None
        )

        gateway.create_signage()

        self.assertFalse(
            gateway.has_signage_metadata
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )


    def test_signage_creation_after_gateway_destruction(self):

        gateway = self.create_gateway()

        gateway.destroy()

        self.assertFalse(
            gateway.is_materialised
        )

        self.assertTrue(
            gateway.has_signage_metadata
        )

        with self.assertRaisesRegex(

            RuntimeError,

            "unmaterialised gateway"
        ):

            gateway.create_signage()

        self.assertIsNone(
            gateway.signage
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_independent_gateway_signage_configurations(self):

        first = self.create_gateway(
            include_signage=True
        )

        second = self.create_gateway(
            include_signage=False
        )

        original_signage = first.signage

        second.create_signage()

        second.destroy_signage()

        self.assertTrue(
            first.is_signage_materialised
        )

        self.assertIs(
            first.signage,
            original_signage
        )

        self.assertFalse(
            second.is_signage_materialised
        )

        self.assertEqual(
            self.root.getNumChildren(),
            2
        )


    def test_hide_signage_preserves_materialisation(self):

        gateway = self.create_gateway()

        gateway.hide_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        self.assertFalse(
            gateway.node.isHidden()
        )

        self.assertFalse(
            gateway.energy_field.node.isHidden()
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_show_signage_restores_visibility(self):

        gateway = self.create_gateway()

        original_signage = gateway.signage

        gateway.hide_signage()

        gateway.show_signage()

        self.assertTrue(
            gateway.is_signage_visible
        )

        self.assertIs(
            gateway.signage,
            original_signage
        )


    def test_visibility_operations_do_not_materialise_signage(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        gateway.show_signage()

        gateway.hide_signage()

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )


    def test_signage_respects_gateway_visibility(self):

        gateway = self.create_gateway()

        gateway.node.hide()

        gateway.show_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        gateway.node.show()

        self.assertTrue(
            gateway.is_signage_visible
        )


    def test_deferred_signage_creation_under_hidden_parent(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        self.root.hide()

        gateway.create_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        self.root.show()

        self.assertTrue(
            gateway.is_signage_visible
        )


    def test_repeated_creation_preserves_hidden_signage(self):

        gateway = self.create_gateway()

        gateway.hide_signage()

        original_signage = gateway.signage

        gateway.create_signage()

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertFalse(
            gateway.is_signage_visible
        )

        self.assertIs(
            gateway.signage,
            original_signage
        )


    def test_deferred_texture_creation_failure_preserves_gateway(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        original_node = gateway.node

        original_energy_field = gateway.energy_field

        with patch.object(

            GatewayMetadataTexture,

            "create_top_texture",

            side_effect=RuntimeError(
                "Texture creation failed."
            )

        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Texture creation failed"
            ):

                gateway.create_signage()

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIs(
            gateway.node,
            original_node
        )

        self.assertIs(
            gateway.energy_field,
            original_energy_field
        )

        self.assert_structure_present(
            gateway
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )

        signage_nodes = gateway.node.findAllMatches(
            "**/gateway_signage"
        )

        self.assertEqual(
            signage_nodes.getNumPaths(),
            0
        )


    def test_deferred_panel_creation_failure_preserves_gateway(self):

        gateway = self.create_gateway(

            include_structure=False,

            include_signage=False
        )

        with patch.object(

            GatewaySignage,

            "create_top_panel",

            side_effect=RuntimeError(
                "Panel creation failed."
            )

        ):

            with self.assertRaisesRegex(

                RuntimeError,

                "Panel creation failed"
            ):

                gateway.create_signage()

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assert_structure_absent(
            gateway
        )

        self.assertIsNotNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            1
        )

        signage_nodes = gateway.node.findAllMatches(
            "**/gateway_signage"
        )

        self.assertEqual(
            signage_nodes.getNumPaths(),
            0
        )


    def test_recovery_after_deferred_signage_failure(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        with patch.object(

            GatewayMetadataTexture,

            "create_header_texture",

            side_effect=RuntimeError(
                "Texture creation failed."
            )

        ):

            with self.assertRaises(RuntimeError):

                gateway.create_signage()

        gateway.create_signage()

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_gateway_destruction_releases_deferred_signage(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        gateway.create_signage()

        original_signage = gateway.signage

        gateway.destroy()

        self.assertFalse(
            gateway.is_materialised
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            original_signage.node
        )

        self.assertIsNone(
            original_signage.header_texture
        )

        self.assertIsNone(
            original_signage.top_texture
        )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_gateway_recreation_respects_disabled_signage(self):

        gateway = self.create_gateway(
            include_signage=False
        )

        gateway.create_signage()

        original_signage = gateway.signage

        gateway.create()

        self.assertTrue(
            gateway.is_materialised
        )

        self.assertFalse(
            gateway.include_signage
        )

        self.assertFalse(
            gateway.is_signage_materialised
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            original_signage.node
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_gateway_recreation_respects_enabled_signage(self):

        gateway = self.create_gateway(
            include_signage=True
        )

        gateway.destroy_signage()

        gateway.create()

        self.assertTrue(
            gateway.include_signage
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_repeated_signage_materialisation_and_release(self):

        gateway = self.create_gateway(

            include_structure=False,

            include_signage=False
        )

        original_node = gateway.node

        original_energy_field = gateway.energy_field

        for index in range(10):

            with self.subTest(iteration=index):

                gateway.create_signage()

                signage = gateway.signage

                self.assertTrue(
                    gateway.is_signage_materialised
                )

                self.assertEqual(
                    self.get_geometry_count(gateway),
                    4
                )

                gateway.destroy_signage()

                self.assertFalse(
                    gateway.is_signage_materialised
                )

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
                    self.get_geometry_count(gateway),
                    1
                )

                self.assertIs(
                    gateway.node,
                    original_node
                )

                self.assertIs(
                    gateway.energy_field,
                    original_energy_field
                )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )