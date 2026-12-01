import io
import unittest

from contextlib import redirect_stdout

from unittest.mock import Mock
from unittest.mock import patch

from panda3d.core import NodePath

from base_explorer_app import BaseExplorerApp

from filesystem.synthetic_filesystem import SyntheticFilesystem

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)

from rendering.environment_renderer import EnvironmentRenderer

from rendering.directory_gateway import DirectoryGateway

from profiling.gateway_profiling_configuration import (
    GatewayProfilingConfiguration
)

from inspect_environment_performance import (
    PerformanceEnvironmentRenderer,
    PerformanceInspectionApp
)


class PerformanceGatewayRenderingTests(unittest.TestCase):

    def setUp(self):

        self.root = NodePath(
            "test_root"
        )

        self.layout_engine = (
            BaseExplorerApp.create_layout_engine(None)
        )

        filesystem = SyntheticFilesystem(
            seed=42
        )

        files = filesystem.create_files(
            count=20
        )

        gateways = filesystem.create_gateways(

            count=12,

            include_parent=True,

            include_drive=False
        )

        self.layout = self.layout_engine.create_layout(

            files=files,

            gateway_items=gateways
        )

        self.renderers = []


    def tearDown(self):

        try:

            for renderer in reversed(
                self.renderers
            ):

                renderer.destroy()

        finally:

            self.root.removeNode()


    def create_renderer(
        self,
        mode="baseline",
        gateway_mode=GatewayStructureRenderingMode.INDIVIDUAL,
        file_mode=FileRenderingMode.BATCHED,
        materialise=True,
        signage_mode=GatewaySignageRenderingMode.EAGER
    ):

        configuration = (
            GatewayProfilingConfiguration.from_mode(
                mode
            )
        )

        renderer = PerformanceEnvironmentRenderer(

            parent=self.root,

            include_metadata_textures=False,

            file_rendering_mode=file_mode,

            gateway_profiling_configuration=configuration,

            gateway_structure_rendering_mode=gateway_mode,

            gateway_signage_rendering_mode=signage_mode
        )

        self.renderers.append(
            renderer
        )

        if materialise:

            renderer.create(
                self.layout
            )

        return renderer


    def create_batched_renderer(
        self,
        mode="baseline",
        materialise=True
    ):

        renderer = self.create_renderer(

            mode=mode,

            gateway_mode=(
                GatewayStructureRenderingMode.BATCHED
            ),

            materialise=materialise
        )

        return renderer


    def get_geometry_count(
        self,
        node
    ):

        geometry = node.findAllMatches(
            "**/+GeomNode"
        )

        return geometry.getNumPaths()


    def get_timing_counts(
        self,
        renderer
    ):

        timings = renderer.gateway_component_timings

        counts = tuple(

            timings.get_timing(
                name
            ).operation_count

            for name in timings.COMPONENT_NAMES
        )

        return counts


    def get_geometry_report(
        self,
        renderer
    ):

        app = object.__new__(
            PerformanceInspectionApp
        )

        app.environment_renderer = renderer

        output = io.StringIO()

        with redirect_stdout(output):

            app.print_gateway_geometry_information()

        return output.getvalue()


    def test_default_gateway_rendering_mode(self):

        renderer = PerformanceEnvironmentRenderer(

            parent=self.root,

            include_metadata_textures=False
        )

        self.renderers.append(
            renderer
        )

        self.assertEqual(

            renderer.gateway_structure_rendering_mode,

            GatewayStructureRenderingMode.INDIVIDUAL
        )


    def test_invalid_profiling_configuration(self):

        with self.assertRaises(TypeError):

            PerformanceEnvironmentRenderer(

                parent=self.root,

                gateway_profiling_configuration="invalid"
            )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_all_gateway_rendering_combinations(self):

        expected = {

            "baseline": (208, 58),

            "no-signage": (169, 19),

            "no-energy": (195, 45),

            "structure-only": (156, 6),

            "logical-only": (0, 0)
        }

        modes = (

            GatewayStructureRenderingMode.INDIVIDUAL,

            GatewayStructureRenderingMode.BATCHED
        )

        for profiling_mode, counts in expected.items():

            for index, gateway_mode in enumerate(modes):

                with self.subTest(

                    profiling_mode=profiling_mode,

                    gateway_mode=gateway_mode
                ):

                    renderer = self.create_renderer(

                        mode=profiling_mode,

                        gateway_mode=gateway_mode
                    )

                    self.assertEqual(

                        renderer.directory_gateway_count,

                        13
                    )

                    self.assertEqual(

                        self.get_geometry_count(
                            renderer.directory_gateways_node
                        ),

                        counts[index]
                    )

                    renderer.destroy()


    def test_all_file_and_gateway_rendering_combinations(self):

        for file_mode in FileRenderingMode:

            for gateway_mode in GatewayStructureRenderingMode:

                with self.subTest(

                    file_mode=file_mode,

                    gateway_mode=gateway_mode
                ):

                    renderer = self.create_renderer(

                        file_mode=file_mode,

                        gateway_mode=gateway_mode
                    )

                    self.assertEqual(

                        renderer.file_monolith_count,

                        20
                    )

                    self.assertEqual(

                        renderer.directory_gateway_count,

                        13
                    )

                    if file_mode == FileRenderingMode.BATCHED:

                        self.assertIsNotNone(
                            renderer.batched_file_renderer
                        )

                    else:

                        self.assertIsNone(
                            renderer.batched_file_renderer
                        )

                    if gateway_mode == GatewayStructureRenderingMode.BATCHED:

                        self.assertIsNotNone(
                            renderer.gateway_structure_renderer
                        )

                    else:

                        self.assertIsNone(
                            renderer.gateway_structure_renderer
                        )

                    renderer.destroy()


    def test_individual_structures_materialised(self):

        renderer = self.create_renderer()

        for gateway in renderer.get_directory_gateways():

            self.assertTrue(
                gateway.include_structure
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
            renderer.gateway_structure_renderer
        )


    def test_batched_structures_not_duplicated(self):

        renderer = self.create_batched_renderer()

        batch = renderer.gateway_structure_renderer

        self.assertIsNotNone(
            batch
        )

        self.assertEqual(

            batch.materialised_gateway_count,

            13
        )

        self.assertEqual(

            batch.batch_count,

            3
        )

        self.assertEqual(

            batch.geometry_node_count,

            6
        )

        for gateway in renderer.get_directory_gateways():

            self.assertFalse(
                gateway.include_structure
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

            self.assertIsNotNone(
                gateway.signage
            )

            self.assertIsNotNone(
                gateway.energy_field
            )

            self.assertEqual(

                self.get_geometry_count(
                    gateway.node
                ),

                4
            )


    def test_logical_only_suppresses_structural_batches(self):

        renderer = self.create_batched_renderer(
            mode="logical-only"
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            13
        )

        for gateway in renderer.get_directory_gateways():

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

            self.get_geometry_count(
                renderer.directory_gateways_node
            ),

            0
        )


    def test_original_profiling_configuration_preserved(self):

        renderer = self.create_batched_renderer()

        configuration = (
            renderer.gateway_profiling_configuration
        )

        self.assertTrue(
            configuration.include_structure
        )

        self.assertTrue(
            configuration.include_signage
        )

        self.assertTrue(
            configuration.include_energy
        )

        for gateway in renderer.get_directory_gateways():

            derived = gateway.profiling_configuration

            self.assertIsNot(

                derived,

                configuration
            )

            self.assertFalse(
                derived.include_structure
            )

            self.assertTrue(
                derived.include_signage
            )

            self.assertTrue(
                derived.include_energy
            )


    def test_individual_component_timing_counts(self):

        expected = {

            "baseline": (13, 13, 13, 13, 0),

            "no-signage": (13, 13, 0, 13, 0),

            "no-energy": (13, 13, 13, 0, 0),

            "structure-only": (13, 13, 0, 0, 0),

            "logical-only": (0, 0, 0, 0, 0)
        }

        for mode, counts in expected.items():

            with self.subTest(mode=mode):

                renderer = self.create_renderer(
                    mode=mode
                )

                self.assertEqual(

                    self.get_timing_counts(
                        renderer
                    ),

                    counts
                )

                renderer.destroy()


    def test_batched_component_timing_counts(self):

        expected = {

            "baseline": (0, 0, 13, 13, 1),

            "no-signage": (0, 0, 0, 13, 1),

            "no-energy": (0, 0, 13, 0, 1),

            "structure-only": (0, 0, 0, 0, 1),

            "logical-only": (0, 0, 0, 0, 0)
        }

        for mode, counts in expected.items():

            with self.subTest(mode=mode):

                renderer = self.create_batched_renderer(
                    mode=mode
                )

                self.assertEqual(

                    self.get_timing_counts(
                        renderer
                    ),

                    counts
                )

                renderer.destroy()


    def test_component_timings_within_gateway_duration(self):

        for gateway_mode in GatewayStructureRenderingMode:

            with self.subTest(gateway_mode=gateway_mode):

                renderer = self.create_renderer(

                    gateway_mode=gateway_mode
                )

                component_duration = (
                    renderer.gateway_component_timings.total_duration
                )

                gateway_duration = (
                    renderer.operation_durations[
                        "Directory gateways"
                    ]
                )

                self.assertGreater(

                    component_duration,

                    0.0
                )

                self.assertLessEqual(

                    component_duration,

                    gateway_duration
                )

                renderer.destroy()


    def test_timing_reset_after_recreation(self):

        renderer = self.create_batched_renderer()

        expected = (
            0,
            0,
            13,
            13,
            1
        )

        self.assertEqual(

            self.get_timing_counts(
                renderer
            ),

            expected
        )

        renderer.destroy()

        renderer.create(
            self.layout
        )

        self.assertEqual(

            self.get_timing_counts(
                renderer
            ),

            expected
        )


    def test_individual_geometry_reporting(self):

        renderer = self.create_renderer()

        report = self.get_geometry_report(
            renderer
        )

        expected = (

            "Structural geometry nodes: 156",

            "Signage geometry nodes: 39",

            "Energy geometry nodes: 13",

            "Actual gateway geometry nodes: 208",

            "Expected total gateway geometry nodes: 208",

            "Expected gateway geometry counts agree: True",

            "Structural geometry node reduction: 0.00%"
        )

        for value in expected:

            self.assertIn(

                value,

                report
            )

        self.assertNotIn(

            "BATCHED GATEWAY STRUCTURES",

            report
        )


    def test_batched_geometry_reporting(self):

        renderer = self.create_batched_renderer()

        report = self.get_geometry_report(
            renderer
        )

        expected = (

            "Materialised structural components: 39",

            "Structural geometry nodes: 6",

            "Signage geometry nodes: 39",

            "Energy geometry nodes: 13",

            "Actual gateway geometry nodes: 58",

            "Expected total gateway geometry nodes: 58",

            "Expected gateway geometry counts agree: True",

            "Structural geometry node reduction: 96.15%",

            "BATCHED GATEWAY STRUCTURES",

            "Logical structural batches: 3",

            "Structural batch renderers: 3",

            "Reported structural geometry nodes: 6",

            "Actual batched structural geometry nodes: 6"
        )

        for value in expected:

            self.assertIn(

                value,

                report
            )


    def test_logical_only_geometry_reporting(self):

        renderer = self.create_batched_renderer(
            mode="logical-only"
        )

        report = self.get_geometry_report(
            renderer
        )

        expected = (

            "Logical gateways: 13",

            "Structural geometry nodes: 0",

            "Signage geometry nodes: 0",

            "Energy geometry nodes: 0",

            "Actual gateway geometry nodes: 0",

            "Expected total gateway geometry nodes: 0",

            "Expected gateway geometry counts agree: True"
        )

        for value in expected:

            self.assertIn(

                value,

                report
            )

        self.assertNotIn(

            "BATCHED GATEWAY STRUCTURES",

            report
        )


    def test_geometry_reporting_in_all_modes(self):

        for mode in GatewayProfilingConfiguration.available_modes():

            for gateway_mode in GatewayStructureRenderingMode:

                with self.subTest(

                    mode=mode,

                    gateway_mode=gateway_mode
                ):

                    renderer = self.create_renderer(

                        mode=mode,

                        gateway_mode=gateway_mode
                    )

                    report = self.get_geometry_report(
                        renderer
                    )

                    expected = (

                        "Geometry node counts agree: True",

                        "Structural geometry counts agree: True",

                        "Signage geometry counts agree: True",

                        "Energy geometry counts agree: True",

                        "Expected gateway geometry counts agree: True"
                    )

                    for value in expected:

                        self.assertIn(

                            value,

                            report
                        )

                    self.assertNotIn(

                        "counts agree: False",

                        report
                    )

                    renderer.destroy()


    def test_structural_construction_failure_cleanup(self):

        renderer = self.create_batched_renderer(
            materialise=False
        )

        with patch.object(

            EnvironmentRenderer,

            "create_batched_gateway_structures",

            side_effect=RuntimeError(
                "Structural construction failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )

        self.assertEqual(

            self.get_timing_counts(
                renderer
            ),

            (0, 0, 0, 0, 1)
        )


    def test_signage_failure_after_batch_construction(self):

        renderer = self.create_batched_renderer(
            materialise=False
        )

        with patch.object(

            DirectoryGateway,

            "create_signage",

            side_effect=RuntimeError(
                "Signage construction failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        self.assertFalse(
            renderer.is_materialised
        )

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            0
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )

        self.assertEqual(

            self.get_timing_counts(
                renderer
            ),

            (0, 0, 1, 0, 1)
        )


    def test_recovery_after_construction_failure(self):

        renderer = self.create_batched_renderer(
            materialise=False
        )

        with patch.object(

            DirectoryGateway,

            "create_signage",

            side_effect=RuntimeError(
                "Signage construction failed."
            )
        ):

            with self.assertRaises(RuntimeError):

                renderer.create(
                    self.layout
                )

        renderer.create(
            self.layout
        )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            13
        )

        self.assertEqual(

            self.get_geometry_count(
                renderer.directory_gateways_node
            ),

            58
        )

        self.assertEqual(

            self.get_timing_counts(
                renderer
            ),

            (0, 0, 13, 13, 1)
        )


    def test_batched_structure_destruction(self):

        renderer = self.create_batched_renderer()

        batch = renderer.gateway_structure_renderer

        renderer.destroy()

        self.assertIsNone(
            renderer.gateway_structure_renderer
        )

        self.assertFalse(
            batch.is_materialised
        )

        self.assertIsNone(
            batch.node
        )

        self.assertEqual(

            batch.batch_renderer_count,

            0
        )

        self.assertEqual(

            batch.materialised_gateway_count,

            0
        )

        self.assertEqual(

            batch.geometry_node_count,

            0
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_repeated_destruction(self):

        renderer = self.create_batched_renderer()

        renderer.destroy()

        renderer.destroy()

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_repeated_materialisation_and_destruction(self):

        renderer = self.create_batched_renderer(
            materialise=False
        )

        for index in range(3):

            with self.subTest(iteration=index):

                renderer.create(
                    self.layout
                )

                self.assertEqual(

                    self.get_geometry_count(
                        renderer.directory_gateways_node
                    ),

                    58
                )

                batch = renderer.gateway_structure_renderer

                renderer.destroy()

                self.assertFalse(
                    batch.is_materialised
                )

                self.assertEqual(

                    batch.geometry_node_count,

                    0
                )

                self.assertEqual(

                    self.root.getNumChildren(),

                    0
                )


    def create_dynamic_renderer(
        self,
        mode="baseline",
        gateway_mode=GatewayStructureRenderingMode.BATCHED,
        file_mode=FileRenderingMode.BATCHED,
        materialise=True
    ):

        return self.create_renderer(

            mode=mode,

            gateway_mode=gateway_mode,

            file_mode=file_mode,

            materialise=materialise,

            signage_mode=GatewaySignageRenderingMode.DYNAMIC
        )


    def update_signage(
        self,
        renderer,
        position,
        current_time
    ):

        camera = renderer.directory_gateways_node.attachNewNode(
            "test_signage_camera"
        )

        try:

            camera.setPos(
                *position
            )

            return renderer.update_gateway_signage(

                camera=camera,

                current_time=current_time
            )

        finally:

            camera.removeNode()


    def materialise_signage(
        self,
        renderer
    ):

        gateway = renderer.get_directory_gateways()[0]

        selection = self.update_signage(

            renderer=renderer,

            position=gateway.position,

            current_time=0.0
        )

        self.assertIsNotNone(
            selection
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        return gateway


    def get_signage_report(
        self,
        renderer
    ):

        app = object.__new__(
            PerformanceInspectionApp
        )

        app.environment_renderer = renderer

        output = io.StringIO()

        with redirect_stdout(output):

            app.print_gateway_signage_information()

        return output.getvalue()


    def test_default_signage_rendering_mode(self):

        renderer = self.create_renderer()

        self.assertEqual(

            renderer.gateway_signage_rendering_mode,

            GatewaySignageRenderingMode.EAGER
        )

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(

            renderer.initial_gateway_signage_count,

            13
        )


    def test_invalid_signage_rendering_mode(self):

        with self.assertRaises(ValueError):

            self.create_renderer(
                signage_mode="invalid"
            )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_dynamic_signage_initially_deferred(self):

        renderer = self.create_dynamic_renderer()

        self.assertIsNotNone(
            renderer.gateway_signage_manager
        )

        self.assertEqual(

            renderer.initial_gateway_signage_count,

            0
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            0
        )

        for gateway in renderer.get_directory_gateways():

            self.assertTrue(
                gateway.defer_signage
            )

            self.assertFalse(
                gateway.include_signage
            )

            self.assertTrue(
                gateway.profiling_configuration.include_signage
            )

            self.assertTrue(
                gateway.has_signage_metadata
            )

            self.assertIsNone(
                gateway.signage
            )


    def test_dynamic_signage_runtime_materialisation(self):

        renderer = self.create_dynamic_renderer()

        gateway = self.materialise_signage(
            renderer
        )

        self.assertTrue(
            gateway.is_signage_visible
        )

        self.assertEqual(

            renderer.initial_gateway_signage_count,

            0
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            1
        )

        statistics = (
            renderer.gateway_signage_manager.statistics
        )

        self.assertEqual(

            statistics.successful_creations,

            1
        )

        self.assertEqual(

            statistics.creation_failures,

            0
        )


    def test_dynamic_signage_runtime_release(self):

        renderer = self.create_dynamic_renderer()

        gateway = self.materialise_signage(
            renderer
        )

        signage = gateway.signage

        self.update_signage(

            renderer=renderer,

            position=(100000.0, 100000.0, 100000.0),

            current_time=1.0
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertFalse(
            signage.is_materialised
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            0
        )

        statistics = (
            renderer.gateway_signage_manager.statistics
        )

        self.assertEqual(

            statistics.successful_releases,

            1
        )


    def test_runtime_signage_excluded_from_construction_timings(self):

        renderer = self.create_dynamic_renderer()

        counts_before = self.get_timing_counts(
            renderer
        )

        duration_before = (
            renderer.gateway_component_timings.total_duration
        )

        self.materialise_signage(
            renderer
        )

        self.assertEqual(

            self.get_timing_counts(renderer),

            counts_before
        )

        self.assertEqual(

            renderer.gateway_component_timings.total_duration,

            duration_before
        )

        self.assertEqual(

            renderer.gateway_component_timings.get_timing(
                "Signage"
            ).operation_count,

            0
        )

        self.assertEqual(

            renderer.gateway_signage_manager.statistics.successful_creations,

            1
        )


    def test_disabled_signage_has_no_dynamic_manager(self):

        modes = (

            "no-signage",

            "structure-only",

            "logical-only"
        )

        for mode in modes:

            with self.subTest(mode=mode):

                renderer = self.create_dynamic_renderer(
                    mode=mode
                )

                self.assertIsNone(
                    renderer.gateway_signage_manager
                )

                for gateway in renderer.get_directory_gateways():

                    self.assertIsNone(
                        gateway.signage
                    )

                    gateway.create_signage()

                    self.assertIsNone(
                        gateway.signage
                    )

                self.assertEqual(

                    renderer.materialised_gateway_signage_count,

                    0
                )

                renderer.destroy()


    def test_all_dynamic_gateway_profiling_combinations(self):

        expected = {

            "baseline": (169, 19),

            "no-signage": (169, 19),

            "no-energy": (156, 6),

            "structure-only": (156, 6),

            "logical-only": (0, 0)
        }

        modes = (

            GatewayStructureRenderingMode.INDIVIDUAL,

            GatewayStructureRenderingMode.BATCHED
        )

        for profiling_mode, counts in expected.items():

            for index, gateway_mode in enumerate(modes):

                with self.subTest(

                    profiling_mode=profiling_mode,

                    gateway_mode=gateway_mode
                ):

                    renderer = self.create_dynamic_renderer(

                        mode=profiling_mode,

                        gateway_mode=gateway_mode
                    )

                    self.assertEqual(

                        renderer.directory_gateway_count,

                        13
                    )

                    self.assertEqual(

                        self.get_geometry_count(
                            renderer.directory_gateways_node
                        ),

                        counts[index]
                    )

                    configuration = (
                        renderer.gateway_profiling_configuration
                    )

                    if configuration.include_signage:

                        self.materialise_signage(
                            renderer
                        )

                        self.assertEqual(

                            self.get_geometry_count(
                                renderer.directory_gateways_node
                            ),

                            counts[index] + 3
                        )

                    else:

                        self.assertIsNone(
                            renderer.gateway_signage_manager
                        )

                    renderer.destroy()


    def test_dynamic_signage_with_all_file_and_structure_modes(self):

        for file_mode in FileRenderingMode:

            for gateway_mode in GatewayStructureRenderingMode:

                with self.subTest(

                    file_mode=file_mode,

                    gateway_mode=gateway_mode
                ):

                    renderer = self.create_dynamic_renderer(

                        file_mode=file_mode,

                        gateway_mode=gateway_mode
                    )

                    self.assertEqual(

                        renderer.file_monolith_count,

                        20
                    )

                    self.assertEqual(

                        renderer.directory_gateway_count,

                        13
                    )

                    self.materialise_signage(
                        renderer
                    )

                    self.assertEqual(

                        renderer.materialised_gateway_signage_count,

                        1
                    )

                    renderer.destroy()


    def test_initial_dynamic_geometry_reporting(self):

        renderer = self.create_dynamic_renderer()

        report = self.get_geometry_report(
            renderer
        )

        expected = (

            "Materialised signage components: 0",

            "Signage geometry nodes: 0",

            "Gateway signage texture references: 0",

            "Actual gateway geometry nodes: 19",

            "Expected total gateway geometry nodes: 19",

            "Expected gateway geometry counts agree: True"
        )

        for value in expected:

            self.assertIn(
                value,
                report
            )


    def test_runtime_dynamic_geometry_reporting(self):

        renderer = self.create_dynamic_renderer()

        self.materialise_signage(
            renderer
        )

        report = self.get_geometry_report(
            renderer
        )

        expected = (

            "Materialised signage components: 1",

            "Signage geometry nodes: 3",

            "Gateway signage texture references: 2",

            "Actual gateway geometry nodes: 22",

            "Expected total gateway geometry nodes: 22",

            "Signage geometry counts agree: True",

            "Expected gateway geometry counts agree: True"
        )

        for value in expected:

            self.assertIn(
                value,
                report
            )


    def test_eager_signage_residency_reporting(self):

        renderer = self.create_renderer()

        report = self.get_signage_report(
            renderer
        )

        expected = (

            "Eligible gateways: 13",

            "Initial signage residency: 13",

            "Current signage residency: 13",

            "Signage residency percentage: 100.00%",

            "Dynamic signage manager active: False"
        )

        for value in expected:

            self.assertIn(
                value,
                report
            )

        self.assertNotIn(

            "DYNAMIC SIGNAGE PERFORMANCE",

            report
        )


    def test_dynamic_signage_residency_reporting(self):

        renderer = self.create_dynamic_renderer()

        self.materialise_signage(
            renderer
        )

        report = self.get_signage_report(
            renderer
        )

        expected = (

            "Eligible gateways: 13",

            "Initial signage residency: 0",

            "Current signage residency: 1",

            "Visible signage: 1",

            "Eager signage textures (calculated): 26",

            "Resident signage textures (calculated): 2",

            "Dynamic signage manager active: True",

            "Activation distance: 120.00",

            "Release distance: 160.00",

            "Maximum signage residency: 64",

            "Peak signage residency: 1",

            "Successful signage creations: 1",

            "Signage creation failures: 0",

            "Signage release failures: 0",

            "Signage residency limit respected: True"
        )

        for value in expected:

            self.assertIn(
                value,
                report
            )


    def test_disabled_signage_residency_reporting(self):

        renderer = self.create_dynamic_renderer(
            mode="no-signage"
        )

        report = self.get_signage_report(
            renderer
        )

        expected = (

            "Eligible gateways: 0",

            "Initial signage residency: 0",

            "Current signage residency: 0",

            "Dynamic signage manager active: False"
        )

        for value in expected:

            self.assertIn(
                value,
                report
            )

        self.assertNotIn(

            "DYNAMIC SIGNAGE PERFORMANCE",

            report
        )


    def test_dynamic_signage_failure_preserves_environment(self):

        renderer = self.create_dynamic_renderer()

        gateway = renderer.get_directory_gateways()[0]

        with patch.object(

            DirectoryGateway,

            "create_signage",

            side_effect=RuntimeError(
                "Runtime signage creation failed."
            )
        ):

            self.update_signage(

                renderer=renderer,

                position=gateway.position,

                current_time=0.0
            )

        self.assertTrue(
            renderer.is_materialised
        )

        self.assertEqual(

            renderer.directory_gateway_count,

            13
        )

        self.assertEqual(

            renderer.materialised_gateway_signage_count,

            0
        )

        manager = renderer.gateway_signage_manager

        self.assertEqual(

            manager.statistics.creation_failures,

            1
        )

        self.update_signage(

            renderer=renderer,

            position=gateway.position,

            current_time=1.0
        )

        self.assertTrue(
            gateway.is_signage_materialised
        )

        self.assertEqual(

            manager.statistics.successful_creations,

            1
        )


    def test_dynamic_signage_destruction(self):

        renderer = self.create_dynamic_renderer()

        gateway = self.materialise_signage(
            renderer
        )

        signage = gateway.signage

        manager = renderer.gateway_signage_manager

        renderer.destroy()

        self.assertIsNone(
            renderer.gateway_signage_manager
        )

        self.assertTrue(
            manager.is_destroyed
        )

        self.assertEqual(

            manager.gateway_count,

            0
        )

        self.assertEqual(

            manager.materialised_signage_count,

            0
        )

        self.assertIsNone(
            gateway.signage
        )

        self.assertFalse(
            signage.is_materialised
        )

        self.assertEqual(

            self.root.getNumChildren(),

            0
        )


    def test_dynamic_signage_repeated_materialisation(self):

        renderer = self.create_dynamic_renderer(
            materialise=False
        )

        previous_manager = None

        for index in range(3):

            with self.subTest(iteration=index):

                renderer.create(
                    self.layout
                )

                manager = renderer.gateway_signage_manager

                self.assertIsNot(

                    manager,

                    previous_manager
                )

                self.assertEqual(

                    renderer.initial_gateway_signage_count,

                    0
                )

                self.assertEqual(

                    manager.statistics.successful_creations,

                    0
                )

                self.materialise_signage(
                    renderer
                )

                renderer.destroy()

                self.assertTrue(
                    manager.is_destroyed
                )

                self.assertEqual(

                    manager.materialised_signage_count,

                    0
                )

                self.assertEqual(

                    self.root.getNumChildren(),

                    0
                )

                previous_manager = manager


class PerformanceGatewaySignageTaskTests(unittest.TestCase):

    def setUp(self):

        self.app = object.__new__(
            PerformanceInspectionApp
        )

        self.app.application_destroyed = False

        self.app.gateway_signage_task_name = (
            "performance_gateway_signage_update"
        )

        self.app.gateway_signage_task_registered = False

        self.app.taskMgr = Mock()

        self.app.camera = NodePath(
            "test_camera"
        )

        self.app.environment_renderer = Mock()

        self.app.environment_renderer.gateway_signage_manager = (
            Mock()
        )

        self.task = Mock()


    def tearDown(self):

        self.app.camera.removeNode()


    def test_register_signage_task(self):

        self.app.register_gateway_signage_task()

        self.assertTrue(
            self.app.gateway_signage_task_registered
        )

        self.app.taskMgr.add.assert_called_once_with(

            self.app.update_gateway_signage_task,

            self.app.gateway_signage_task_name,

            sort=50
        )


    def test_no_task_without_signage_manager(self):

        self.app.environment_renderer.gateway_signage_manager = (
            None
        )

        self.app.register_gateway_signage_task()

        self.app.taskMgr.add.assert_not_called()

        self.assertFalse(
            self.app.gateway_signage_task_registered
        )


    def test_no_task_without_renderer(self):

        self.app.environment_renderer = None

        self.app.register_gateway_signage_task()

        self.app.taskMgr.add.assert_not_called()


    def test_repeated_registration(self):

        self.app.register_gateway_signage_task()

        self.app.register_gateway_signage_task()

        self.app.taskMgr.add.assert_called_once()


    def test_signage_update_task(self):

        with patch(

            "inspect_environment_performance.monotonic",

            return_value=123.0
        ):

            result = self.app.update_gateway_signage_task(
                self.task
            )

        self.app.environment_renderer.update_gateway_signage.assert_called_once_with(

            camera=self.app.camera,

            current_time=123.0
        )

        self.assertIs(

            result,

            self.task.cont
        )


    def test_destroyed_application_stops_task(self):

        self.app.application_destroyed = True

        result = self.app.update_gateway_signage_task(
            self.task
        )

        self.assertIs(

            result,

            self.task.done
        )

        self.app.environment_renderer.update_gateway_signage.assert_not_called()


    def test_missing_renderer_stops_task(self):

        self.app.environment_renderer = None

        result = self.app.update_gateway_signage_task(
            self.task
        )

        self.assertIs(

            result,

            self.task.done
        )


    def test_remove_signage_task(self):

        self.app.register_gateway_signage_task()

        self.app.remove_gateway_signage_task()

        self.app.taskMgr.remove.assert_called_once_with(
            self.app.gateway_signage_task_name
        )

        self.assertFalse(
            self.app.gateway_signage_task_registered
        )


    def test_remove_unregistered_task(self):

        self.app.remove_gateway_signage_task()

        self.app.taskMgr.remove.assert_not_called()


    def test_repeated_task_removal(self):

        self.app.register_gateway_signage_task()

        self.app.remove_gateway_signage_task()

        self.app.remove_gateway_signage_task()

        self.app.taskMgr.remove.assert_called_once()


    def test_registration_failure_allows_cleanup(self):

        self.app.taskMgr.add.side_effect = RuntimeError(
            "Task registration failed."
        )

        with self.assertRaises(RuntimeError):

            self.app.register_gateway_signage_task()

        self.assertTrue(
            self.app.gateway_signage_task_registered
        )

        self.app.remove_gateway_signage_task()

        self.app.taskMgr.remove.assert_called_once()

        self.assertFalse(
            self.app.gateway_signage_task_registered
        )


    def test_removal_failure_preserves_registration_state(self):

        self.app.register_gateway_signage_task()

        self.app.taskMgr.remove.side_effect = RuntimeError(
            "Task removal failed."
        )

        with self.assertRaises(RuntimeError):

            self.app.remove_gateway_signage_task()

        self.assertTrue(
            self.app.gateway_signage_task_registered
        )

        self.app.taskMgr.remove.side_effect = None

        self.app.remove_gateway_signage_task()

        self.assertFalse(
            self.app.gateway_signage_task_registered
        )


class PerformanceGatewayCommandLineTests(unittest.TestCase):

    def parse_arguments(
        self,
        *arguments
    ):

        command_line = [

            "inspect_environment_performance.py",

            "--layout-only"
        ]

        command_line.extend(
            arguments
        )

        with patch(

            "sys.argv",

            command_line
        ):

            with patch(

                "inspect_environment_performance.run_layout_only",

                return_value=0
            ) as run_layout_only:

                from inspect_environment_performance import main

                result = main()

                self.assertEqual(

                    result,

                    0
                )

                run_layout_only.assert_called_once()

                parsed = (
                    run_layout_only.call_args.kwargs["arguments"]
                )

        return parsed


    def test_default_rendering_configuration(self):

        arguments = self.parse_arguments()

        self.assertFalse(
            arguments.batched
        )

        self.assertFalse(
            arguments.batched_gateways
        )

        self.assertFalse(
            arguments.no_textures
        )

        self.assertEqual(

            arguments.gateway_mode,

            "baseline"
        )

        self.assertFalse(
            arguments.dynamic_signage
        )


    def test_file_batching_only(self):

        arguments = self.parse_arguments(
            "--batched"
        )

        self.assertTrue(
            arguments.batched
        )

        self.assertFalse(
            arguments.batched_gateways
        )

        self.assertTrue(
            arguments.no_textures
        )


    def test_gateway_batching_only(self):

        arguments = self.parse_arguments(
            "--batched-gateways"
        )

        self.assertFalse(
            arguments.batched
        )

        self.assertTrue(
            arguments.batched_gateways
        )

        self.assertFalse(
            arguments.no_textures
        )


    def test_combined_batching(self):

        arguments = self.parse_arguments(

            "--batched",

            "--batched-gateways"
        )

        self.assertTrue(
            arguments.batched
        )

        self.assertTrue(
            arguments.batched_gateways
        )

        self.assertTrue(
            arguments.no_textures
        )


    def test_all_profiling_modes_with_gateway_batching(self):

        modes = (
            GatewayProfilingConfiguration.available_modes()
        )

        for mode in modes:

            with self.subTest(mode=mode):

                arguments = self.parse_arguments(

                    "--batched-gateways",

                    "--gateway-mode",

                    mode
                )

                self.assertTrue(
                    arguments.batched_gateways
                )

                self.assertEqual(

                    arguments.gateway_mode,

                    mode
                )


    def test_logical_only_with_combined_batching(self):

        arguments = self.parse_arguments(

            "--batched",

            "--batched-gateways",

            "--gateway-mode",

            "logical-only"
        )

        self.assertTrue(
            arguments.batched
        )

        self.assertTrue(
            arguments.batched_gateways
        )

        self.assertEqual(

            arguments.gateway_mode,

            "logical-only"
        )


    def test_dynamic_signage_only(self):

        arguments = self.parse_arguments(
            "--dynamic-signage"
        )

        self.assertTrue(
            arguments.dynamic_signage
        )

        self.assertFalse(
            arguments.batched
        )

        self.assertFalse(
            arguments.batched_gateways
        )

        self.assertFalse(
            arguments.no_textures
        )


    def test_all_rendering_optimisation_combinations(self):

        for file_batching in (False, True):

            for gateway_batching in (False, True):

                for dynamic_signage in (False, True):

                    with self.subTest(

                        file_batching=file_batching,

                        gateway_batching=gateway_batching,

                        dynamic_signage=dynamic_signage
                    ):

                        flags = []

                        if file_batching:

                            flags.append(
                                "--batched"
                            )

                        if gateway_batching:

                            flags.append(
                                "--batched-gateways"
                            )

                        if dynamic_signage:

                            flags.append(
                                "--dynamic-signage"
                            )

                        arguments = self.parse_arguments(
                            *flags
                        )

                        self.assertEqual(

                            arguments.batched,

                            file_batching
                        )

                        self.assertEqual(

                            arguments.batched_gateways,

                            gateway_batching
                        )

                        self.assertEqual(

                            arguments.dynamic_signage,

                            dynamic_signage
                        )

                        self.assertEqual(

                            arguments.no_textures,

                            file_batching
                        )


    def test_dynamic_signage_with_all_profiling_modes(self):

        modes = (
            GatewayProfilingConfiguration.available_modes()
        )

        for mode in modes:

            with self.subTest(mode=mode):

                arguments = self.parse_arguments(

                    "--batched",

                    "--batched-gateways",

                    "--dynamic-signage",

                    "--gateway-mode",

                    mode
                )

                self.assertTrue(
                    arguments.batched
                )

                self.assertTrue(
                    arguments.batched_gateways
                )

                self.assertTrue(
                    arguments.dynamic_signage
                )

                self.assertEqual(

                    arguments.gateway_mode,

                    mode
                )


if __name__ == "__main__":

    unittest.main()