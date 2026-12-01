import unittest

from unittest.mock import patch

from panda3d.core import NodePath

from filesystem.synthetic_filesystem import SyntheticFilesystem

from rendering.directory_gateway import DirectoryGateway

from profiling.gateway_profiling_configuration import (
    GatewayProfilingConfiguration
)

from profiling.gateway_component_timings import (
    ComponentTiming,
    GatewayComponentTimings
)

from profiling.profiled_directory_gateway import (
    ProfiledDirectoryGateway
)


class GatewayProfilingConfigurationTests(unittest.TestCase):

    def test_default_configuration(self):

        configuration = GatewayProfilingConfiguration()

        self.assertTrue(
            configuration.include_structure
        )

        self.assertTrue(
            configuration.include_signage
        )

        self.assertTrue(
            configuration.include_energy
        )


    def test_available_modes(self):

        expected = (

            "baseline",

            "no-signage",

            "no-energy",

            "structure-only",

            "logical-only"
        )

        self.assertEqual(

            GatewayProfilingConfiguration.available_modes(),

            expected
        )


    def test_mode_configurations(self):

        expected = {

            "baseline": (True, True, True),

            "no-signage": (True, False, True),

            "no-energy": (True, True, False),

            "structure-only": (True, False, False),

            "logical-only": (False, False, False)
        }

        for mode, values in expected.items():

            with self.subTest(mode=mode):

                configuration = (
                    GatewayProfilingConfiguration.from_mode(
                        mode
                    )
                )

                actual = (

                    configuration.include_structure,

                    configuration.include_signage,

                    configuration.include_energy
                )

                self.assertEqual(
                    actual,
                    values
                )


    def test_invalid_mode(self):

        with self.assertRaises(ValueError):

            GatewayProfilingConfiguration.from_mode(
                "invalid"
            )


    def test_invalid_configuration_values(self):

        properties = (

            "include_structure",

            "include_signage",

            "include_energy"
        )

        for name in properties:

            with self.subTest(name=name):

                arguments = {
                    name: "invalid"
                }

                with self.assertRaises(ValueError):

                    GatewayProfilingConfiguration(
                        **arguments
                    )


class GatewayComponentTimingTests(unittest.TestCase):

    def test_initial_timing(self):

        timing = ComponentTiming()

        self.assertEqual(
            timing.operation_count,
            0
        )

        self.assertEqual(
            timing.total_duration,
            0.0
        )

        self.assertEqual(
            timing.average_duration,
            0.0
        )


    def test_recorded_timings(self):

        timing = ComponentTiming()

        timing.record(0.1)

        timing.record(0.3)

        timing.record(0.2)

        self.assertEqual(
            timing.operation_count,
            3
        )

        self.assertAlmostEqual(
            timing.total_duration,
            0.6
        )

        self.assertAlmostEqual(
            timing.average_duration,
            0.2
        )

        self.assertAlmostEqual(
            timing.minimum_duration,
            0.1
        )

        self.assertAlmostEqual(
            timing.maximum_duration,
            0.3
        )


    def test_measurement_returns_operation_result(self):

        timings = GatewayComponentTimings()

        expected = object()

        result = timings.measure(

            "Signage",

            lambda: expected
        )

        self.assertIs(
            result,
            expected
        )

        timing = timings.get_timing(
            "Signage"
        )

        self.assertEqual(
            timing.operation_count,
            1
        )


    def test_measurement_records_failure(self):

        timings = GatewayComponentTimings()

        def fail():

            raise RuntimeError(
                "Construction failed."
            )

        with self.assertRaises(RuntimeError):

            timings.measure(
                "Header",
                fail
            )

        timing = timings.get_timing(
            "Header"
        )

        self.assertEqual(
            timing.operation_count,
            1
        )


    def test_unknown_component(self):

        timings = GatewayComponentTimings()

        with self.assertRaises(ValueError):

            timings.measure(
                "Unknown",
                lambda: None
            )


    def test_reset(self):

        timings = GatewayComponentTimings()

        timings.measure(
            "Pillars",
            lambda: None
        )

        timings.measure(
            "Signage",
            lambda: None
        )

        timings.reset()

        for name in timings.COMPONENT_NAMES:

            timing = timings.get_timing(
                name
            )

            self.assertEqual(
                timing.operation_count,
                0
            )

            self.assertEqual(
                timing.total_duration,
                0.0
            )

        self.assertEqual(
            timings.total_duration,
            0.0
        )


    def test_batched_structure_measurement(self):

        timings = GatewayComponentTimings()

        expected = object()

        result = timings.measure(

            "Batched structures",

            lambda: expected
        )

        self.assertIs(
            result,
            expected
        )

        timing = timings.get_timing(
            "Batched structures"
        )

        self.assertEqual(

            timing.operation_count,

            1
        )

        self.assertEqual(

            timings.total_duration,

            timing.total_duration
        )


    def test_batched_structure_measurement_failure(self):

        timings = GatewayComponentTimings()

        def fail():

            raise RuntimeError(
                "Structural batch construction failed."
            )

        with self.assertRaises(RuntimeError):

            timings.measure(

                "Batched structures",

                fail
            )

        timing = timings.get_timing(
            "Batched structures"
        )

        self.assertEqual(

            timing.operation_count,

            1
        )


    def test_batched_structure_measurement_reset(self):

        timings = GatewayComponentTimings()

        timings.measure(

            "Batched structures",

            lambda: None
        )

        timings.reset()

        timing = timings.get_timing(
            "Batched structures"
        )

        self.assertEqual(

            timing.operation_count,

            0
        )

        self.assertEqual(

            timing.total_duration,

            0.0
        )


class ProfiledDirectoryGatewayTests(unittest.TestCase):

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
        mode="baseline",
        component_timings=None
    ):

        configuration = (
            GatewayProfilingConfiguration.from_mode(
                mode
            )
        )

        gateway = ProfiledDirectoryGateway(

            parent=self.root,

            position=self.position,

            visual_properties=self.item.visual_properties,

            heading=self.heading,

            metadata=self.item.metadata,

            profiling_configuration=configuration,

            component_timings=component_timings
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


    def test_baseline_components(self):

        gateway = self.create_gateway()

        self.assertIsInstance(
            gateway,
            DirectoryGateway
        )

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )

        self.assertIsNotNone(
            gateway.signage
        )

        self.assertIsNotNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            16
        )


    def test_without_signage(self):

        gateway = self.create_gateway(
            "no-signage"
        )

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNotNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            13
        )


    def test_without_energy(self):

        gateway = self.create_gateway(
            "no-energy"
        )

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )

        self.assertIsNotNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            15
        )


    def test_structure_only(self):

        gateway = self.create_gateway(
            "structure-only"
        )

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            12
        )


    def test_logical_only(self):

        gateway = self.create_gateway(
            "logical-only"
        )

        self.assertIsNotNone(
            gateway.node
        )

        self.assertFalse(
            gateway.node.isEmpty()
        )

        self.assertIsNone(
            gateway.left_pillar
        )

        self.assertIsNone(
            gateway.right_pillar
        )

        self.assertIsNone(
            gateway.header
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            0
        )


    def test_logical_properties_preserved(self):

        modes = (
            GatewayProfilingConfiguration.available_modes()
        )

        for mode in modes:

            with self.subTest(mode=mode):

                gateway = self.create_gateway(
                    mode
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
                    tuple(gateway.node.getPos()),
                    self.position
                )

                self.assertAlmostEqual(
                    gateway.node.getH(),
                    self.heading
                )


    def test_logical_gateway_can_be_repositioned(self):

        gateway = self.create_gateway(
            "logical-only"
        )

        position = (
            20.0,
            30.0,
            2.0
        )

        gateway.set_position(
            position
        )

        gateway.set_heading(
            180.0
        )

        self.assertEqual(
            tuple(gateway.node.getPos()),
            position
        )

        self.assertAlmostEqual(
            gateway.node.getH(),
            180.0
        )


    def test_component_timing_counts(self):

        expected = {

            "baseline": (1, 1, 1, 1, 0),

            "no-signage": (1, 1, 0, 1, 0),

            "no-energy": (1, 1, 1, 0, 0),

            "structure-only": (1, 1, 0, 0, 0),

            "logical-only": (0, 0, 0, 0, 0)
        }

        for mode, counts in expected.items():

            with self.subTest(mode=mode):

                gateway = self.create_gateway(
                    mode
                )

                timings = gateway.component_timings

                actual = tuple(

                    timings.get_timing(
                        name
                    ).operation_count

                    for name in timings.COMPONENT_NAMES
                )

                self.assertEqual(
                    actual,
                    counts
                )


    def test_shared_component_timings(self):

        timings = GatewayComponentTimings()

        for index in range(3):

            self.create_gateway(

                mode="baseline",

                component_timings=timings
            )

        expected = {

            "Pillars": 3,

            "Header": 3,

            "Signage": 3,

            "Energy field": 3,

            "Batched structures": 0
        }

        for name in timings.COMPONENT_NAMES:

            timing = timings.get_timing(
                name
            )

            self.assertEqual(

                timing.operation_count,

                expected[name]
            )


    def test_destruction_in_all_modes(self):

        modes = (
            GatewayProfilingConfiguration.available_modes()
        )

        for mode in modes:

            with self.subTest(mode=mode):

                gateway = self.create_gateway(
                    mode
                )

                gateway.destroy()

                self.assertIsNone(
                    gateway.node
                )

                self.assertIsNone(
                    gateway.left_pillar
                )

                self.assertIsNone(
                    gateway.right_pillar
                )

                self.assertIsNone(
                    gateway.header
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


    def test_repeated_destruction(self):

        gateway = self.create_gateway()

        gateway.destroy()

        gateway.destroy()

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )


    def test_recreation_preserves_configuration(self):

        gateway = self.create_gateway(
            "structure-only"
        )

        gateway.create()

        self.assertIsNotNone(
            gateway.left_pillar
        )

        self.assertIsNotNone(
            gateway.right_pillar
        )

        self.assertIsNotNone(
            gateway.header
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertIsNone(
            gateway.energy_field
        )

        self.assertEqual(
            self.get_geometry_count(gateway),
            12
        )

        self.assertEqual(
            self.root.getNumChildren(),
            1
        )


    def test_failed_construction_cleanup(self):

        timings = GatewayComponentTimings()

        with patch.object(

            DirectoryGateway,

            "create_signage",

            side_effect=RuntimeError(
                "Signage construction failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                self.create_gateway(

                    mode="baseline",

                    component_timings=timings
                )

        self.assertEqual(
            self.root.getNumChildren(),
            0
        )

        self.assertEqual(

            timings.get_timing(
                "Pillars"
            ).operation_count,

            1
        )

        self.assertEqual(

            timings.get_timing(
                "Header"
            ).operation_count,

            1
        )

        self.assertEqual(

            timings.get_timing(
                "Signage"
            ).operation_count,

            1
        )

        self.assertEqual(

            timings.get_timing(
                "Energy field"
            ).operation_count,

            0
        )


if __name__ == "__main__":

    unittest.main()