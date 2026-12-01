import argparse
import ctypes
from dataclasses import replace
import gc
import math

from ctypes import wintypes
from time import perf_counter
from time import monotonic
from statistics import mean

from panda3d.core import WindowProperties
from panda3d.core import GeomNode
from panda3d.core import ClockObject

from base_explorer_app import BaseExplorerApp

from filesystem.synthetic_filesystem import SyntheticFilesystem
from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from rendering.environment_renderer import EnvironmentRenderer

from rendering.rendering_effects import RenderingEffects

from navigation.camera_controller import NavigationMode

from rendering.file_rendering_mode import FileRenderingMode

from rendering.gateway_structure_rendering_mode import (
    GatewayStructureRenderingMode
)

from rendering.gateway_signage_rendering_mode import (
    GatewaySignageRenderingMode
)

from profiling.gateway_profiling_configuration import (
    GatewayProfilingConfiguration
)

from profiling.gateway_component_timings import (
    GatewayComponentTimings
)

from profiling.profiled_directory_gateway import (
    ProfiledDirectoryGateway
)

class ProcessMemoryCounters(ctypes.Structure):

    _fields_ = [

        ("cb", wintypes.DWORD),

        ("PageFaultCount", wintypes.DWORD),

        ("PeakWorkingSetSize", ctypes.c_size_t),

        ("WorkingSetSize", ctypes.c_size_t),

        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),

        ("QuotaPagedPoolUsage", ctypes.c_size_t),

        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),

        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),

        ("PagefileUsage", ctypes.c_size_t),

        ("PeakPagefileUsage", ctypes.c_size_t),

        ("PrivateUsage", ctypes.c_size_t)
    ]


class ProcessMemoryMonitor:

    def __init__(self):

        self.kernel32 = ctypes.WinDLL(
            "kernel32",
            use_last_error=True
        )

        self.psapi = ctypes.WinDLL(
            "psapi",
            use_last_error=True
        )

        self.kernel32.GetCurrentProcess.argtypes = []

        self.kernel32.GetCurrentProcess.restype = (
            wintypes.HANDLE
        )

        self.psapi.GetProcessMemoryInfo.argtypes = [

            wintypes.HANDLE,

            ctypes.POINTER(ProcessMemoryCounters),

            wintypes.DWORD
        ]

        self.psapi.GetProcessMemoryInfo.restype = (
            wintypes.BOOL
        )

        self.process = (
            self.kernel32.GetCurrentProcess()
        )


    def capture(self):

        counters = ProcessMemoryCounters()

        counters.cb = ctypes.sizeof(
            counters
        )

        successful = self.psapi.GetProcessMemoryInfo(
            self.process,
            ctypes.byref(counters),
            counters.cb
        )

        if not successful:

            raise ctypes.WinError(
                ctypes.get_last_error()
            )

        return {

            "working_set": counters.WorkingSetSize,

            "peak_working_set": counters.PeakWorkingSetSize,

            "private_usage": counters.PrivateUsage
        }


    @staticmethod
    def to_mib(value):

        return value / (1024 ** 2)


    def print_snapshot(
        self,
        heading,
        snapshot
    ):

        print()

        print(heading)

        print("-" * len(heading))

        print(
            f"Working set: "
            f"{self.to_mib(snapshot['working_set']):,.2f} MiB"
        )

        print(
            f"Peak working set: "
            f"{self.to_mib(snapshot['peak_working_set']):,.2f} MiB"
        )

        print(
            f"Private committed memory: "
            f"{self.to_mib(snapshot['private_usage']):,.2f} MiB"
        )


class PerformanceEnvironmentRenderer(EnvironmentRenderer):

    def __init__(
        self,
        parent,
        include_metadata_textures=True,
        file_rendering_mode=FileRenderingMode.INDIVIDUAL,
        gateway_profiling_configuration=None,
        gateway_structure_rendering_mode=(
            GatewayStructureRenderingMode.INDIVIDUAL
        ),
        gateway_signage_rendering_mode=(
            GatewaySignageRenderingMode.EAGER
        )
    ):

        self.operation_durations = {}

        self.initial_gateway_signage_count = 0

        if gateway_profiling_configuration is None:

            gateway_profiling_configuration = (
                GatewayProfilingConfiguration()
            )

        if not isinstance(
            gateway_profiling_configuration,
            GatewayProfilingConfiguration
        ):

            raise TypeError(
                "Expected a gateway profiling configuration."
            )

        self.gateway_profiling_configuration = (
            gateway_profiling_configuration
        )

        self.gateway_component_timings = (
            GatewayComponentTimings()
        )

        super().__init__(

            parent=parent,

            file_rendering_mode=file_rendering_mode,

            include_metadata_textures=include_metadata_textures,

            gateway_structure_rendering_mode=(
                gateway_structure_rendering_mode
            ),

            gateway_signage_rendering_mode=(
                gateway_signage_rendering_mode
            )
        )


    def measure_operation(
        self,
        name,
        operation
    ):

        start = perf_counter()

        try:

            return operation()

        finally:

            duration = (

                perf_counter()

                - start
            )

            self.operation_durations[name] = (
                duration
            )


    def create_ground_grid(self):

        self.measure_operation(
            "Ground grid",
            super().create_ground_grid
        )


    def create_city_infrastructure(self):

        self.measure_operation(
            "City infrastructure",
            super().create_city_infrastructure
        )


    def create_gateway_infrastructure(self):

        self.measure_operation(
            "Gateway infrastructure",
            super().create_gateway_infrastructure
        )


    def create_navigation_plaza(self):

        self.measure_operation(
            "Navigation plaza",
            super().create_navigation_plaza
        )


    def create_file_monoliths(self):

        self.measure_operation(
            "File monoliths",
            super().create_file_monoliths
        )


    def create_directory_gateways(self):

        self.gateway_component_timings.reset()

        self.initial_gateway_signage_count = 0

        self.measure_operation(

            "Directory gateways",

            super().create_directory_gateways
        )

        self.initial_gateway_signage_count = (
            self.materialised_gateway_signage_count
        )


    def create_gateway_signage_manager(self):

        if not self.gateway_profiling_configuration.include_signage:

            return

        super().create_gateway_signage_manager()


    def create_batched_gateway_structures(self):

        if not self.gateway_profiling_configuration.include_structure:

            return

        self.gateway_component_timings.measure(

            "Batched structures",

            super().create_batched_gateway_structures
        )


    def create_directory_gateway(
        self,
        placement,
        animation_phase
    ):

        configuration = (
            self.gateway_profiling_configuration
        )

        if self.uses_batched_gateway_structure_rendering:

            configuration = replace(

                configuration,

                include_structure=False
            )

        gateway = ProfiledDirectoryGateway(

            parent=self.directory_gateways_node,

            position=placement.position,

            visual_properties=placement.visual_properties,

            heading=placement.heading,

            metadata=placement.metadata,

            energy_properties=self.gateway_energy_properties,

            animation_phase=animation_phase,

            profiling_configuration=configuration,

            component_timings=(
                self.gateway_component_timings
            ),

            defer_signage=(
                self.uses_dynamic_gateway_signage
            )
        )

        return gateway



class FramePerformanceSampler:

    def __init__(self):

        self.frame_times = []

        self.previous_time = None


    def reset(self):

        self.frame_times.clear()

        self.previous_time = None


    def sample(self):

        current_time = perf_counter()

        if self.previous_time is not None:

            duration = (

                current_time

                - self.previous_time
            )

            if duration > 0:

                self.frame_times.append(
                    duration
                )

        self.previous_time = current_time


    @property
    def frame_count(self):

        return len(
            self.frame_times
        )


    @property
    def elapsed_seconds(self):

        return sum(
            self.frame_times
        )


    def percentile(
        self,
        percentage
    ):

        if not self.frame_times:

            return 0.0

        ordered = sorted(
            self.frame_times
        )

        index = math.ceil(

            len(ordered)

            * percentage

            / 100

        ) - 1

        index = max(
            0,
            index
        )

        return ordered[index]


    def print_statistics(self):

        if not self.frame_times:

            print("No frame samples available.")

            return

        average_frame_time = mean(
            self.frame_times
        )

        minimum_frame_time = min(
            self.frame_times
        )

        maximum_frame_time = max(
            self.frame_times
        )

        average_fps = (

            self.frame_count

            / self.elapsed_seconds
        )

        minimum_fps = (
            1.0 / maximum_frame_time
        )

        maximum_fps = (
            1.0 / minimum_frame_time
        )

        print()

        print("FRAME PERFORMANCE")

        print("=================")

        print(
            f"Sampled frames: "
            f"{self.frame_count:,}"
        )

        print(
            f"Sampling duration: "
            f"{self.elapsed_seconds:.3f} seconds"
        )

        print(
            f"Average FPS: "
            f"{average_fps:.2f}"
        )

        print(
            f"Minimum instantaneous FPS: "
            f"{minimum_fps:.2f}"
        )

        print(
            f"Maximum instantaneous FPS: "
            f"{maximum_fps:.2f}"
        )

        print(
            f"Average frame time: "
            f"{average_frame_time * 1000:.3f} ms"
        )

        print(
            f"50th percentile frame time: "
            f"{self.percentile(50) * 1000:.3f} ms"
        )

        print(
            f"95th percentile frame time: "
            f"{self.percentile(95) * 1000:.3f} ms"
        )

        print(
            f"99th percentile frame time: "
            f"{self.percentile(99) * 1000:.3f} ms"
        )

        print(
            f"Maximum frame time: "
            f"{maximum_frame_time * 1000:.3f} ms"
        )


class PerformanceInspectionApp(BaseExplorerApp):

    def __init__(
        self,
        arguments,
        snapshot=None,
        enumeration_duration=0.0
    ):

        self.arguments = arguments

        self.snapshot = snapshot

        self.enumeration_duration = (
            enumeration_duration
        )

        self.layout_duration = 0.0

        self.materialisation_duration = 0.0

        self.destruction_duration = 0.0

        self.memory_monitor = ProcessMemoryMonitor()

        self.frame_sampler = FramePerformanceSampler()

        self.memory_before_layout = None

        self.memory_after_layout = None

        self.memory_after_materialisation = None

        self.sampling_start = None

        self.warmup_start = None

        self.sampling_active = False

        self.performance_task_name = (
            "environment_performance_sampling"
        )

        self.gateway_signage_task_name = (
            "performance_gateway_signage_update"
        )

        self.gateway_signage_task_registered = False

        super().__init__()

        self.configure_benchmark_camera()

        self.start_performance_sampling()


    def configure_window(self):

        super().configure_window()

        properties = WindowProperties()

        properties.setTitle(
            "3D File Explorer - Performance Inspection"
        )

        self.win.requestProperties(
            properties
        )


    def create_initial_environment(self):

        self.memory_before_layout = (
            self.memory_monitor.capture()
        )

        if self.snapshot is None:

            self.create_synthetic_layout()

        else:

            self.create_directory_layout()

        self.memory_after_layout = (
            self.memory_monitor.capture()
        )

        print()

        print("Materialising environment...", flush=True)

        start = perf_counter()

        file_rendering_mode = FileRenderingMode.INDIVIDUAL

        if self.arguments.batched:

            file_rendering_mode = FileRenderingMode.BATCHED

        gateway_structure_rendering_mode = (
            GatewayStructureRenderingMode.INDIVIDUAL
        )

        if self.arguments.batched_gateways:

            gateway_structure_rendering_mode = (
                GatewayStructureRenderingMode.BATCHED
            )

        gateway_signage_rendering_mode = (
            GatewaySignageRenderingMode.EAGER
        )

        if self.arguments.dynamic_signage:

            gateway_signage_rendering_mode = (
                GatewaySignageRenderingMode.DYNAMIC
            )

        gateway_configuration = (
            GatewayProfilingConfiguration.from_mode(
                self.arguments.gateway_mode
            )
        )

        self.environment_renderer = PerformanceEnvironmentRenderer(

            parent=self.render,

            file_rendering_mode=file_rendering_mode,

            include_metadata_textures=(
                not self.arguments.no_textures
            ),

            gateway_profiling_configuration=(
                gateway_configuration
            ),

            gateway_structure_rendering_mode=(
                gateway_structure_rendering_mode
            ),

            gateway_signage_rendering_mode=(
                gateway_signage_rendering_mode
            )
        )

        self.environment_renderer.create(
            self.layout
        )

        self.materialisation_duration = (

            perf_counter()

            - start
        )

        self.memory_after_materialisation = (
            self.memory_monitor.capture()
        )


    def create_synthetic_layout(self):

        filesystem = SyntheticFilesystem(
            seed=self.arguments.seed
        )

        generation_start = perf_counter()

        files = filesystem.create_files(
            self.arguments.files
        )

        gateways = filesystem.create_gateways(
            count=self.arguments.directories,
            include_parent=True,
            include_drive=False
        )

        self.enumeration_duration = (

            perf_counter()

            - generation_start
        )

        layout_start = perf_counter()

        self.layout = self.layout_engine.create_layout(
            files=files,
            gateway_items=gateways
        )

        self.layout_duration = (

            perf_counter()

            - layout_start
        )


    def create_directory_layout(self):

        builder = DirectoryEnvironmentBuilder(
            layout_engine=self.layout_engine
        )

        layout_start = perf_counter()

        self.layout = builder.build(
            self.snapshot
        )

        self.layout_duration = (

            perf_counter()

            - layout_start
        )


    def create_rendering_effects(self):

        self.rendering_effects = RenderingEffects(
            app=self,
            bloom_enabled=not self.arguments.no_bloom,
            bloom_intensity=1.5,
            bloom_min_trigger=0.3,
            bloom_max_trigger=0.8,
            bloom_desaturation=0.0,
            bloom_size="medium"
        )


    def configure_benchmark_camera(self):

        if self.arguments.view == "overview":

            return

        origin = self.layout.navigation_origin

        position = (

            origin[0],

            origin[1],

            origin[2] + 1.7
        )

        self.navigation_controller.reposition(
            position=position,
            orientation=(0.0, 0.0, 0.0),
            navigation_mode=NavigationMode.GROUND_LEVEL
        )


    def register_application_events(self):

        super().register_application_events()

        self.accept(
            "5",
            self.print_runtime_information
        )

        self.accept(
            "6",
            self.start_performance_sampling
        )

        self.register_gateway_signage_task()


    def register_gateway_signage_task(self):

        if self.gateway_signage_task_registered:

            return

        renderer = self.environment_renderer

        if renderer is None:

            return

        if renderer.gateway_signage_manager is None:

            return

        self.gateway_signage_task_registered = True

        self.taskMgr.add(

            self.update_gateway_signage_task,

            self.gateway_signage_task_name,

            sort=50
        )


    def update_gateway_signage_task(
        self,
        task
    ):

        if self.application_destroyed:

            return task.done

        renderer = self.environment_renderer

        if renderer is None:

            return task.done

        renderer.update_gateway_signage(

            camera=self.camera,

            current_time=monotonic()
        )

        return task.cont


    def remove_gateway_signage_task(self):

        if not self.gateway_signage_task_registered:

            return

        self.taskMgr.remove(
            self.gateway_signage_task_name
        )

        self.gateway_signage_task_registered = False


    def start_performance_sampling(self):

        self.taskMgr.remove(
            self.performance_task_name
        )

        self.frame_sampler.reset()

        self.sampling_start = None

        self.warmup_start = perf_counter()

        self.sampling_active = False

        print()

        print(
            f"Warming up for "
            f"{self.arguments.warmup:.1f} seconds..."
        )

        self.taskMgr.add(
            self.update_performance_sampling,
            self.performance_task_name,
            sort=100
        )


    def update_performance_sampling(
        self,
        task
    ):

        current_time = perf_counter()

        if not self.sampling_active:

            warmup_elapsed = (

                current_time

                - self.warmup_start
            )

            if warmup_elapsed < self.arguments.warmup:

                return task.cont

            self.frame_sampler.reset()

            self.sampling_start = current_time

            self.sampling_active = True

            print()

            print(
                f"Sampling frames for "
                f"{self.arguments.duration:.1f} seconds..."
            )

        self.frame_sampler.sample()

        elapsed = (

            current_time

            - self.sampling_start
        )

        if elapsed < self.arguments.duration:

            return task.cont

        self.sampling_active = False

        self.print_runtime_information()

        if self.arguments.auto_exit:

            self.taskMgr.stop()

        return task.done


    def print_layout_information(self):

        print()

        print("ENVIRONMENT PERFORMANCE INSPECTION")

        print("==================================")

        if self.snapshot is None:

            print("Source: Synthetic filesystem")

            print(
                f"Seed: {self.arguments.seed}"
            )

        else:

            print(
                f"Source: {self.snapshot.directory_path}"
            )

            print(
                f"Filesystem warnings: "
                f"{self.snapshot.warning_count}"
            )

        if self.arguments.batched:

            rendering_mode = "Batched"

        else:

            rendering_mode = "Individual"

        print(
            f"File rendering mode: "
            f"{rendering_mode}"
        )

        gateway_structure_rendering_mode = (
            self.environment_renderer.gateway_structure_rendering_mode
        )

        print(
            f"Gateway structure rendering mode: "
            f"{gateway_structure_rendering_mode.value.capitalize()}"
        )

        gateway_signage_rendering_mode = (
            self.environment_renderer.gateway_signage_rendering_mode
        )

        print(
            f"Gateway signage rendering mode: "
            f"{gateway_signage_rendering_mode.value.capitalize()}"
        )

        print(
            f"Metadata textures: "
            f"{self.environment_renderer.include_metadata_textures}"
        )

        print(
            f"Initial bloom enabled: "
            f"{not self.arguments.no_bloom}"
        )

        print(
            f"Camera view: "
            f"{self.arguments.view}"
        )

        configuration = (
            self.environment_renderer.gateway_profiling_configuration
        )

        print(
            f"Gateway profiling mode: "
            f"{self.arguments.gateway_mode}"
        )

        print(
            f"Gateway structure enabled: "
            f"{configuration.include_structure}"
        )

        print(
            f"Gateway signage enabled: "
            f"{configuration.include_signage}"
        )

        print(
            f"Gateway energy enabled: "
            f"{configuration.include_energy}"
        )

        super().print_layout_information()

        self.print_construction_information()

        self.print_gateway_construction_information()

        self.print_scene_information()

        self.print_initial_memory_information()


    def print_gateway_construction_information(self):

        renderer = self.environment_renderer

        timings = renderer.gateway_component_timings

        timings.print_statistics()

        gateway_duration = (
            renderer.operation_durations.get(
                "Directory gateways",
                0.0
            )
        )

        component_duration = (
            timings.total_duration
        )

        remaining_duration = (

            gateway_duration

            - component_duration
        )

        print(
            f"Total gateway construction: "
            f"{gateway_duration:.6f} seconds"
        )

        print(
            f"Remaining gateway construction time: "
            f"{remaining_duration:.6f} seconds"
        )

        if gateway_duration <= 0:

            return

        print()

        print("GATEWAY CONSTRUCTION DISTRIBUTION")

        print("=================================")

        for name in timings.COMPONENT_NAMES:

            timing = timings.get_timing(
                name
            )

            percentage = (

                timing.total_duration

                / gateway_duration

                * 100.0
            )

            print(
                f"{name}: "
                f"{percentage:.2f}%"
            )

        remaining_percentage = (

            remaining_duration

            / gateway_duration

            * 100.0
        )

        print(
            f"Remaining construction: "
            f"{remaining_percentage:.2f}%"
        )


    def print_construction_information(self):

        print()

        print("CONSTRUCTION PERFORMANCE")

        print("========================")

        print(
            f"Enumeration or generation: "
            f"{self.enumeration_duration:.6f} seconds"
        )

        print(
            f"Layout calculation: "
            f"{self.layout_duration:.6f} seconds"
        )

        print()

        durations = (
            self.environment_renderer.operation_durations
        )

        for name, duration in durations.items():

            print(
                f"{name}: "
                f"{duration:.6f} seconds"
            )

        total_duration = (

            self.enumeration_duration

            + self.layout_duration

            + self.materialisation_duration
        )

        print()

        print(
            f"Total materialisation: "
            f"{self.materialisation_duration:.6f} seconds"
        )

        print(
            f"Total construction: "
            f"{total_duration:.6f} seconds"
        )


    def print_scene_information(self):

        renderer = self.environment_renderer

        root = renderer.node

        descendants = root.findAllMatches(
            "**"
        )

        geometry_paths = root.findAllMatches(
            "**/+GeomNode"
        )

        geometry_count = 0

        primitive_count = 0

        for path in geometry_paths:

            node = path.node()

            if not isinstance(
                node,
                GeomNode
            ):

                continue

            geometry_count += node.getNumGeoms()

            for index in range(
                node.getNumGeoms()
            ):

                geometry = node.getGeom(
                    index
                )

                primitive_count += (
                    geometry.getNumPrimitives()
                )

        print()

        print("SCENE COMPLEXITY")

        print("================")

        print(
            f"File monoliths: "
            f"{renderer.file_monolith_count:,}"
        )

        print(
            f"Directory gateways: "
            f"{renderer.directory_gateway_count:,}"
        )

        print(
            f"Scene graph node paths: "
            f"{descendants.getNumPaths():,}"
        )

        print(
            f"Geometry node paths: "
            f"{geometry_paths.getNumPaths():,}"
        )

        print(
            f"Geoms: "
            f"{geometry_count:,}"
        )

        print(
            f"Geom primitive objects: "
            f"{primitive_count:,}"
        )

        texture_count = 0

        if renderer.include_metadata_textures:

            texture_count = (

                renderer.file_monolith_count

                * 2
            )

        print(
            f"Expected file metadata textures: "
            f"{texture_count:,}"
        )

        self.print_file_geometry_information()

        self.print_gateway_geometry_information()


    def print_gateway_geometry_information(self):

        renderer = self.environment_renderer

        gateways = renderer.get_directory_gateways()

        gateway_root = renderer.directory_gateways_node

        structure_count = 0

        signage_count = 0

        energy_count = 0

        structure_geometry_count = 0

        signage_geometry_count = 0

        energy_geometry_count = 0

        texture_count = 0

        for gateway in gateways:

            components = (

                gateway.left_pillar,

                gateway.right_pillar,

                gateway.header
            )

            for component in components:

                if component is None:

                    continue

                if component.node is None:

                    continue

                structure_count += 1

                geometry = component.node.findAllMatches(
                    "**/+GeomNode"
                )

                structure_geometry_count += (
                    geometry.getNumPaths()
                )

            if gateway.signage is not None:

                signage = gateway.signage

                if signage.node is not None:

                    signage_count += 1

                    geometry = signage.node.findAllMatches(
                        "**/+GeomNode"
                    )

                    signage_geometry_count += (
                        geometry.getNumPaths()
                    )

                if signage.header_texture is not None:

                    texture_count += 1

                if signage.top_texture is not None:

                    texture_count += 1

            if gateway.energy_field is not None:

                energy = gateway.energy_field

                if energy.node is not None:

                    energy_count += 1

                    geometry = energy.node.findAllMatches(
                        "**/+GeomNode"
                    )

                    energy_geometry_count += (
                        geometry.getNumPaths()
                    )

        structure_renderer = (
            renderer.gateway_structure_renderer
        )

        batched_structure_geometry_count = 0

        if structure_renderer is not None:

            structure_count += (

                structure_renderer.materialised_gateway_count

                * 3
            )

            if structure_renderer.node is not None:

                geometry = (
                    structure_renderer.node.findAllMatches(
                        "**/+GeomNode"
                    )
                )

                batched_structure_geometry_count = (
                    geometry.getNumPaths()
                )

            structure_geometry_count += (
                batched_structure_geometry_count
            )

        actual_geometry_count = 0

        gateway_node_count = 0

        if gateway_root is not None:

            nodes = gateway_root.findAllMatches(
                "**"
            )

            geometry = gateway_root.findAllMatches(
                "**/+GeomNode"
            )

            gateway_node_count = (
                nodes.getNumPaths()
            )

            actual_geometry_count = (
                geometry.getNumPaths()
            )


        configuration = (
            renderer.gateway_profiling_configuration
        )

        logical_gateway_count = len(
            gateways
        )

        expected_structure_geometry_count = 0

        individual_structure_geometry_count = 0

        expected_signage_geometry_count = 0

        expected_energy_geometry_count = 0

        if configuration.include_structure:

            individual_structure_geometry_count = (

                logical_gateway_count

                * 12
            )

            if renderer.uses_batched_gateway_structure_rendering:

                district = renderer.layout.gateway_district

                if district is not None:

                    batch_keys = {

                        (
                            placement.position[1],

                            placement.visual_properties.edge_thickness
                        )

                        for placement in district.placements
                    }

                    expected_structure_geometry_count = (

                        len(batch_keys)

                        * 2
                    )

            else:

                expected_structure_geometry_count = (
                    individual_structure_geometry_count
                )

        if configuration.include_signage:

            if renderer.uses_dynamic_gateway_signage:

                expected_signage_count = (
                    renderer.materialised_gateway_signage_count
                )

            else:

                expected_signage_count = sum(

                    gateway.metadata is not None

                    for gateway in gateways
                )

            expected_signage_geometry_count = (

                expected_signage_count

                * 3
            )

        if (

            configuration.include_energy

            and renderer.gateway_energy_properties.enabled
        ):

            expected_energy_geometry_count = (
                logical_gateway_count
            )

        expected_geometry_count = (

            expected_structure_geometry_count

            + expected_signage_geometry_count

            + expected_energy_geometry_count
        )

        eliminated_structure_geometry_count = (

            individual_structure_geometry_count

            - structure_geometry_count
        )

        structure_reduction_percentage = 0.0

        if individual_structure_geometry_count > 0:

            structure_reduction_percentage = (

                eliminated_structure_geometry_count

                / individual_structure_geometry_count

                * 100.0
            )

        component_geometry_count = (

            structure_geometry_count

            + signage_geometry_count

            + energy_geometry_count
        )

        print()

        print("GATEWAY GEOMETRY")

        print("================")

        print(
            f"Logical gateways: "
            f"{len(gateways):,}"
        )

        print(
            f"Gateway node paths: "
            f"{gateway_node_count:,}"
        )

        print(
            f"Materialised structural components: "
            f"{structure_count:,}"
        )

        print(
            f"Materialised signage components: "
            f"{signage_count:,}"
        )

        print(
            f"Materialised energy fields: "
            f"{energy_count:,}"
        )

        print(
            f"Structural geometry nodes: "
            f"{structure_geometry_count:,}"
        )

        print(
            f"Signage geometry nodes: "
            f"{signage_geometry_count:,}"
        )

        print(
            f"Energy geometry nodes: "
            f"{energy_geometry_count:,}"
        )

        print(
            f"Gateway signage texture references: "
            f"{texture_count:,}"
        )

        print(
            f"Total component geometry nodes: "
            f"{component_geometry_count:,}"
        )

        print(
            f"Actual gateway geometry nodes: "
            f"{actual_geometry_count:,}"
        )

        print(
            f"Geometry node counts agree: "
            f"{component_geometry_count == actual_geometry_count}"
        )

        print(
            f"Expected structural geometry nodes: "
            f"{expected_structure_geometry_count:,}"
        )

        print(
            f"Expected signage geometry nodes: "
            f"{expected_signage_geometry_count:,}"
        )

        print(
            f"Expected energy geometry nodes: "
            f"{expected_energy_geometry_count:,}"
        )

        print(
            f"Expected total gateway geometry nodes: "
            f"{expected_geometry_count:,}"
        )

        print(
            f"Structural geometry counts agree: "
            f"{structure_geometry_count == expected_structure_geometry_count}"
        )

        print(
            f"Signage geometry counts agree: "
            f"{signage_geometry_count == expected_signage_geometry_count}"
        )

        print(
            f"Energy geometry counts agree: "
            f"{energy_geometry_count == expected_energy_geometry_count}"
        )

        print(
            f"Expected gateway geometry counts agree: "
            f"{expected_geometry_count == actual_geometry_count}"
        )

        print(
            f"Individual structural geometry nodes (calculated): "
            f"{individual_structure_geometry_count:,}"
        )

        print(
            f"Eliminated structural geometry nodes: "
            f"{eliminated_structure_geometry_count:,}"
        )

        print(
            f"Structural geometry node reduction: "
            f"{structure_reduction_percentage:.2f}%"
        )

        self.print_batched_gateway_geometry_information(
            batched_structure_geometry_count
        )


    def print_gateway_signage_information(self):

        renderer = self.environment_renderer

        configuration = (
            renderer.gateway_profiling_configuration
        )

        manager = renderer.gateway_signage_manager

        gateways = renderer.get_directory_gateways()

        eligible_count = 0

        if configuration.include_signage:

            eligible_count = sum(

                gateway.has_signage_metadata

                for gateway in gateways
            )

        resident_count = (
            renderer.materialised_gateway_signage_count
        )

        visible_count = sum(

            gateway.is_signage_visible

            for gateway in gateways
        )

        initial_count = (
            renderer.initial_gateway_signage_count
        )

        residency_percentage = 0.0

        if eligible_count > 0:

            residency_percentage = (

                resident_count

                / eligible_count

                * 100.0
            )

        print()

        print("GATEWAY SIGNAGE RESIDENCY")

        print("=========================")

        print(
            f"Eligible gateways: "
            f"{eligible_count:,}"
        )

        print(
            f"Initial signage residency: "
            f"{initial_count:,}"
        )

        print(
            f"Current signage residency: "
            f"{resident_count:,}"
        )

        print(
            f"Visible signage: "
            f"{visible_count:,}"
        )

        print(
            f"Signage residency percentage: "
            f"{residency_percentage:.2f}%"
        )

        print(
            f"Eager signage textures (calculated): "
            f"{eligible_count * 2:,}"
        )

        print(
            f"Resident signage textures (calculated): "
            f"{resident_count * 2:,}"
        )

        print(
            f"Eager signage geometry nodes (calculated): "
            f"{eligible_count * 3:,}"
        )

        print(
            f"Resident signage geometry nodes (calculated): "
            f"{resident_count * 3:,}"
        )

        print(
            f"Dynamic signage manager active: "
            f"{manager is not None and not manager.is_destroyed}"
        )

        if manager is None:

            return

        policy = manager.policy

        statistics = manager.statistics

        print()

        print("DYNAMIC SIGNAGE POLICY")

        print("======================")

        print(
            f"Activation distance: "
            f"{policy.activation_distance:.2f}"
        )

        print(
            f"Release distance: "
            f"{policy.release_distance:.2f}"
        )

        print(
            f"Maximum signage residency: "
            f"{policy.maximum_materialised_signage:,}"
        )

        print(
            f"Maximum creations per update: "
            f"{policy.maximum_creations_per_update:,}"
        )

        print(
            f"Maximum releases per update: "
            f"{policy.maximum_releases_per_update:,}"
        )

        print(
            f"Update interval: "
            f"{policy.update_interval_seconds * 1000:.3f} ms"
        )

        print()

        print("DYNAMIC SIGNAGE PERFORMANCE")

        print("===========================")

        print(
            f"Completed signage updates: "
            f"{statistics.completed_updates:,}"
        )

        print(
            f"Skipped signage updates: "
            f"{statistics.skipped_updates:,}"
        )

        print(
            f"Peak signage residency: "
            f"{statistics.peak_materialised_count:,}"
        )

        print(
            f"Successful signage creations: "
            f"{statistics.successful_creations:,}"
        )

        print(
            f"Successful signage releases: "
            f"{statistics.successful_releases:,}"
        )

        print(
            f"Signage creation failures: "
            f"{statistics.creation_failures:,}"
        )

        print(
            f"Signage release failures: "
            f"{statistics.release_failures:,}"
        )

        print(
            f"Total signage creation duration: "
            f"{statistics.total_creation_duration:.6f} seconds"
        )

        print(
            f"Average signage creation duration: "
            f"{statistics.average_creation_duration * 1000:.3f} ms"
        )

        print(
            f"Total signage release duration: "
            f"{statistics.total_release_duration:.6f} seconds"
        )

        print(
            f"Average signage release duration: "
            f"{statistics.average_release_duration * 1000:.3f} ms"
        )

        print(
            f"Total signage update duration: "
            f"{statistics.total_update_duration:.6f} seconds"
        )

        print(
            f"Average signage update duration: "
            f"{statistics.average_update_duration * 1000:.3f} ms"
        )

        print(
            f"Maximum signage update duration: "
            f"{statistics.maximum_update_duration * 1000:.3f} ms"
        )

        print(
            f"Signage residency limit respected: "
            f"{statistics.peak_materialised_count <= policy.maximum_materialised_signage}"
        )


    def print_batched_gateway_geometry_information(
        self,
        actual_geometry_count
    ):

        renderer = self.environment_renderer

        batch = renderer.gateway_structure_renderer

        if batch is None:

            return

        print()

        print("BATCHED GATEWAY STRUCTURES")

        print("==========================")

        print(
            f"Logical gateways: "
            f"{batch.gateway_count:,}"
        )

        print(
            f"Materialised gateways: "
            f"{batch.materialised_gateway_count:,}"
        )

        print(
            f"Logical structural batches: "
            f"{batch.batch_count:,}"
        )

        print(
            f"Structural batch renderers: "
            f"{batch.batch_renderer_count:,}"
        )

        print(
            f"Visible structural batches: "
            f"{batch.visible_batch_count:,}"
        )

        print(
            f"Visible structural gateways: "
            f"{batch.visible_gateway_count:,}"
        )

        print(
            f"Surface vertices: "
            f"{batch.surface_vertex_count:,}"
        )

        print(
            f"Edge vertices: "
            f"{batch.edge_vertex_count:,}"
        )

        print(
            f"Surface triangles: "
            f"{batch.triangle_count:,}"
        )

        print(
            f"Edge segments: "
            f"{batch.edge_count:,}"
        )

        print(
            f"Reported structural geometry nodes: "
            f"{batch.geometry_node_count:,}"
        )

        print(
            f"Actual batched structural geometry nodes: "
            f"{actual_geometry_count:,}"
        )

        print(
            f"Geometry node counts agree: "
            f"{batch.geometry_node_count == actual_geometry_count}"
        )


    def print_file_geometry_information(self):

        renderer = self.environment_renderer

        batch = renderer.batched_file_renderer

        file_root = renderer.file_geometry_root

        file_node_count = 0

        file_geometry_node_count = 0

        if file_root is not None:

            file_nodes = file_root.findAllMatches(
                "**"
            )

            file_geometry_nodes = file_root.findAllMatches(
                "**/+GeomNode"
            )

            file_node_count = file_nodes.getNumPaths()

            file_geometry_node_count = (
                file_geometry_nodes.getNumPaths()
            )

        individual_geometry_node_count = (

            renderer.file_monolith_count

            * 4
        )

        eliminated_geometry_node_count = (

            individual_geometry_node_count

            - file_geometry_node_count
        )

        reduction_percentage = 0.0

        if individual_geometry_node_count > 0:

            reduction_percentage = (

                eliminated_geometry_node_count

                / individual_geometry_node_count

                * 100.0
            )

        print()

        print("FILE GEOMETRY")

        print("=============")

        print(
            f"File node paths: "
            f"{file_node_count:,}"
        )

        print(
            f"Actual file geometry nodes: "
            f"{file_geometry_node_count:,}"
        )

        print(
            f"Individual geometry nodes (calculated): "
            f"{individual_geometry_node_count:,}"
        )

        print(
            f"Eliminated geometry nodes: "
            f"{eliminated_geometry_node_count:,}"
        )

        print(
            f"Geometry node reduction: "
            f"{reduction_percentage:.2f}%"
        )

        if batch is None:

            return

        print()

        print("BATCHED GEOMETRY")

        print("================")

        print(
            f"Logical files: "
            f"{batch.file_count:,}"
        )

        print(
            f"Materialised files: "
            f"{batch.materialised_file_count:,}"
        )

        print(
            f"Logical blocks: "
            f"{batch.block_count:,}"
        )

        print(
            f"Block renderers: "
            f"{batch.block_renderer_count:,}"
        )

        print(
            f"Visible blocks: "
            f"{batch.visible_block_count:,}"
        )

        print(
            f"Surface vertices: "
            f"{batch.surface_vertex_count:,}"
        )

        print(
            f"Edge vertices: "
            f"{batch.edge_vertex_count:,}"
        )

        print(
            f"Surface triangles: "
            f"{batch.triangle_count:,}"
        )

        print(
            f"Edge segments: "
            f"{batch.edge_count:,}"
        )

        print(
            f"Reported geometry nodes: "
            f"{batch.geometry_node_count:,}"
        )

        print(
            f"Geometry node counts agree: "
            f"{batch.geometry_node_count == file_geometry_node_count}"
        )


    def print_initial_memory_information(self):

        self.memory_monitor.print_snapshot(
            "MEMORY BEFORE LAYOUT",
            self.memory_before_layout
        )

        self.memory_monitor.print_snapshot(
            "MEMORY AFTER LAYOUT",
            self.memory_after_layout
        )

        self.memory_monitor.print_snapshot(
            "MEMORY AFTER MATERIALISATION",
            self.memory_after_materialisation
        )


    def print_runtime_information(self):

        clock = ClockObject.getGlobalClock()

        print()

        print("RUNTIME INFORMATION")

        print("===================")

        print(
            f"Current clock FPS: "
            f"{clock.getAverageFrameRate():.2f}"
        )

        print(
            f"Window width: "
            f"{self.win.getXSize()}"
        )

        print(
            f"Window height: "
            f"{self.win.getYSize()}"
        )

        self.frame_sampler.print_statistics()

        self.print_gateway_geometry_information()

        self.print_gateway_signage_information()

        snapshot = self.memory_monitor.capture()

        self.memory_monitor.print_snapshot(
            "CURRENT PROCESS MEMORY",
            snapshot
        )


    def destroy_application_resources(self):

        structure_renderer = None

        signage_manager = None

        if self.environment_renderer is not None:

            structure_renderer = (
                self.environment_renderer.gateway_structure_renderer
            )

            signage_manager = (
                self.environment_renderer.gateway_signage_manager
            )

        start = perf_counter()

        try:

            try:

                self.remove_gateway_signage_task()

            finally:

                try:

                    self.taskMgr.remove(
                        self.performance_task_name
                    )

                    self.ignore(
                        "5"
                    )

                    self.ignore(
                        "6"
                    )

                finally:

                    super().destroy_application_resources()

        finally:

            self.destruction_duration = (

                perf_counter()

                - start
            )

            gc.collect()

            print()

            print("ENVIRONMENT CLEANUP")

            print("===================")

            print(
                f"Application resource destruction: "
                f"{self.destruction_duration:.6f} seconds"
            )

            if structure_renderer is not None:

                structures_released = (

                    not structure_renderer.is_materialised

                    and structure_renderer.node is None

                    and structure_renderer.batch_renderer_count == 0

                    and structure_renderer.materialised_gateway_count == 0

                    and structure_renderer.geometry_node_count == 0
                )

                print(
                    f"Batched gateway structures released: "
                    f"{structures_released}"
                )

            if signage_manager is not None:

                signage_released = (

                    signage_manager.is_destroyed

                    and signage_manager.gateway_count == 0

                    and signage_manager.materialised_signage_count == 0

                    and signage_manager.last_selection is None
                )

                print(
                    f"Dynamic gateway signage released: "
                    f"{signage_released}"
                )

                print(
                    f"Gateway signage update task removed: "
                    f"{not self.gateway_signage_task_registered}"
                )

            snapshot = self.memory_monitor.capture()

            self.memory_monitor.print_snapshot(
                "MEMORY AFTER APPLICATION RESOURCE CLEANUP",
                snapshot
            )


def run_layout_only(
    arguments,
    snapshot=None,
    enumeration_duration=0.0
):

    memory_monitor = ProcessMemoryMonitor()

    memory_before = memory_monitor.capture()

    # The production layout engine does not depend on
    # a Panda3D window or an initialised ShowBase instance.

    layout_engine = BaseExplorerApp.create_layout_engine(
        None
    )

    if snapshot is None:

        filesystem = SyntheticFilesystem(
            seed=arguments.seed
        )

        generation_start = perf_counter()

        files = filesystem.create_files(
            arguments.files
        )

        gateways = filesystem.create_gateways(
            count=arguments.directories,
            include_parent=True,
            include_drive=False
        )

        enumeration_duration = (

            perf_counter()

            - generation_start
        )

        layout_start = perf_counter()

        layout = layout_engine.create_layout(
            files=files,
            gateway_items=gateways
        )

    else:

        builder = DirectoryEnvironmentBuilder(
            layout_engine=layout_engine
        )

        layout_start = perf_counter()

        layout = builder.build(
            snapshot
        )

    layout_duration = (

        perf_counter()

        - layout_start
    )

    memory_after = memory_monitor.capture()

    print()

    print("LAYOUT PERFORMANCE")

    print("==================")

    print(
        f"Files: {layout.file_count:,}"
    )

    print(
        f"Blocks: {layout.block_count:,}"
    )

    print(
        f"Streets: {layout.city.street_count:,}"
    )

    print(
        f"Gateways: {layout.gateway_count:,}"
    )

    print(
        f"Width: {layout.width:.2f}"
    )

    print(
        f"Depth: {layout.depth:.2f}"
    )

    print(
        f"Enumeration or generation: "
        f"{enumeration_duration:.6f} seconds"
    )

    print(
        f"Layout calculation: "
        f"{layout_duration:.6f} seconds"
    )

    memory_monitor.print_snapshot(
        "MEMORY BEFORE CONSTRUCTION",
        memory_before
    )

    memory_monitor.print_snapshot(
        "MEMORY AFTER CONSTRUCTION",
        memory_after
    )

    return 0


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Measure filesystem environment "
            "construction and rendering performance."
        )
    )

    parser.add_argument(
        "--directory",
        default=None
    )

    parser.add_argument(
        "--files",
        type=int,
        default=100
    )

    parser.add_argument(
        "--directories",
        type=int,
        default=5
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42
    )

    parser.add_argument(
        "--duration",
        type=float,
        default=15.0
    )

    parser.add_argument(
        "--warmup",
        type=float,
        default=5.0
    )

    parser.add_argument(
        "--view",
        choices=("overview", "ground"),
        default="overview"
    )

    parser.add_argument(
        "--layout-only",
        action="store_true"
    )

    parser.add_argument(
        "--no-textures",
        action="store_true"
    )

    parser.add_argument(
        "--batched",
        action="store_true",
        help=(
            "Use batched file geometry. "
            "Automatically disables file metadata textures."
        )
    )

    parser.add_argument(

        "--batched-gateways",

        action="store_true",

        help=(
            "Use batched directory gateway structural geometry. "
            "Gateway signage and energy profiling remain independent."
        )
    )

    parser.add_argument(

        "--dynamic-signage",

        action="store_true",

        help=(
            "Materialise directory gateway signage "
            "dynamically according to camera proximity."
        )
    )

    parser.add_argument(
        "--no-bloom",
        action="store_true"
    )

    parser.add_argument(
        "--auto-exit",
        action="store_true"
    )

    parser.add_argument(
        "--allow-large",
        action="store_true"
    )

    parser.add_argument(

        "--gateway-mode",

        choices=(
            GatewayProfilingConfiguration.available_modes()
        ),

        default="baseline",

        help=(
            "Select which directory gateway visual "
            "components are materialised."
        )
    )

    arguments = parser.parse_args()

    if arguments.batched:

        arguments.no_textures = True

    if arguments.files < 0:

        parser.error(
            "File count must be non-negative."
        )

    if arguments.directories < 0:

        parser.error(
            "Directory count must be non-negative."
        )

    if (

        not math.isfinite(arguments.duration)

        or arguments.duration <= 0
    ):

        parser.error(
            "Sampling duration must be finite and positive."
        )

    if (

        not math.isfinite(arguments.warmup)

        or arguments.warmup < 0
    ):

        parser.error(
            "Warmup duration must be finite and non-negative."
        )

    snapshot = None

    enumeration_duration = 0.0

    if arguments.directory is not None:

        enumerator = DirectoryEnumerator()

        enumeration_start = perf_counter()

        try:

            snapshot = enumerator.enumerate(
                arguments.directory
            )

        except (
            DirectoryEnumerationError,
            OSError,
            ValueError
        ) as exception:

            print(
                str(exception)
            )

            return 1

        enumeration_duration = (

            perf_counter()

            - enumeration_start
        )

    if snapshot is None:

        file_count = arguments.files

    else:

        file_count = snapshot.file_count

    if arguments.layout_only:

        return run_layout_only(
            arguments=arguments,
            snapshot=snapshot,
            enumeration_duration=enumeration_duration
        )

    if (

        file_count > 1000

        and not arguments.no_textures

        and not arguments.allow_large
    ):

        parser.error(
            "Textured environments containing more than "
            "1,000 files require --allow-large. "
            "Consider using --layout-only or --no-textures."
        )

    app = PerformanceInspectionApp(
        arguments=arguments,
        snapshot=snapshot,
        enumeration_duration=enumeration_duration
    )

    try:

        app.run()

    finally:

        app.destroy()

        gc.collect()

        memory_monitor = ProcessMemoryMonitor()

        memory_monitor.print_snapshot(
            "MEMORY AFTER APPLICATION DESTRUCTION",
            memory_monitor.capture()
        )

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )