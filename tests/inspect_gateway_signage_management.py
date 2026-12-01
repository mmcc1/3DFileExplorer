import argparse
import gc
import math

from time import perf_counter

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import WindowProperties
from panda3d.core import ClockObject
from panda3d.core import TextNode

from base_explorer_app import BaseExplorerApp

from inspect_gateway_structure_rendering import (
    GatewayStructureInspectionApp
)

from inspect_environment_performance import (
    FramePerformanceSampler,
    ProcessMemoryMonitor
)

from layout.environment_bounds import EnvironmentBounds
from layout.gateway_district import GatewayDistrict

from rendering.directory_gateway import DirectoryGateway
from rendering.ground_grid import GroundGrid
from rendering.rendering_effects import RenderingEffects

from rendering.gateway_structure_renderer import (
    GatewayStructureRenderer
)

from rendering.gateway_signage_manager import (
    GatewaySignageManager
)

from spatial.gateway_signage_policy import (
    GatewaySignagePolicy
)


class GatewaySignageInspectionApp(
    GatewayStructureInspectionApp
):

    MAXIMUM_SAFE_EAGER_GATEWAYS = 200


    def __init__(
        self,
        arguments
    ):

        self.arguments = arguments

        self.inspection_node = None

        self.ground_grid = None

        self.gateway_district = None

        self.gateway_structure_renderer = None

        self.gateway_node = None

        self.gateways = []

        self.signage_manager = None

        self.signage_mode = None

        self.updates_paused = False

        self.status_text = None

        self.last_status_update = None

        self.mode_switch_duration = 0.0

        self.construction_duration = 0.0

        self.destruction_duration = 0.0

        self.peak_signage_count = 0

        self.memory_monitor = ProcessMemoryMonitor()

        self.frame_sampler = FramePerformanceSampler()

        self.memory_before_construction = None

        self.memory_after_construction = None

        self.sampling_start = None

        self.warmup_start = None

        self.sampling_active = False

        self.signage_task_name = (
            "gateway_signage_inspection_update"
        )

        self.performance_task_name = (
            "gateway_signage_performance_sampling"
        )

        self.signage_policy = GatewaySignagePolicy(

            activation_distance=(
                arguments.activation_distance
            ),

            release_distance=(
                arguments.release_distance
            ),

            maximum_materialised_signage=(
                arguments.maximum_signage
            ),

            maximum_creations_per_update=(
                arguments.maximum_creations
            ),

            maximum_releases_per_update=(
                arguments.maximum_releases
            ),

            update_interval_seconds=(
                arguments.update_interval
            )
        )

        # Reuse the structure inspector's placement helpers
        # without constructing its two separate environments.

        BaseExplorerApp.__init__(
            self
        )

        self.create_status_display()

        self.taskMgr.add(

            self.update_signage,

            self.signage_task_name,

            sort=50
        )

        self.start_performance_sampling()


    def configure_window(self):

        BaseExplorerApp.configure_window(
            self
        )

        self.update_window_title()


    def update_window_title(self):

        mode = self.signage_mode

        if mode is None:

            mode = "Initialising"

        structure_mode = "Individual"

        if self.arguments.batched_gateways:

            structure_mode = "Batched"

        title = (

            "3D File Explorer - "

            "Gateway Signage Inspection - "

            f"{mode.capitalize()} - "

            f"{structure_mode} structures"
        )

        properties = WindowProperties()

        properties.setTitle(
            title
        )

        self.win.requestProperties(
            properties
        )


    def create_initial_environment(self):

        self.memory_before_construction = (
            self.memory_monitor.capture()
        )

        started = perf_counter()

        self.inspection_node = self.render.attachNewNode(
            "gateway_signage_inspection"
        )

        try:

            self.gateway_district = (
                self.create_gateway_district()
            )

            self.create_ground_grid()

            self.create_gateways()

            if self.arguments.mode == "eager":

                self.show_eager_signage()

            else:

                self.show_dynamic_signage()

        except Exception:

            self.destroy_inspection_environment()

            raise

        self.construction_duration = (

            perf_counter()

            - started
        )

        self.memory_after_construction = (
            self.memory_monitor.capture()
        )


    def create_gateway_district(self):

        if self.arguments.gateways == 28:

            return super().create_gateway_district()

        placements = []

        row_definitions = (
            self.create_row_definitions()
        )

        gateways_per_row = 4

        row_count = math.ceil(

            self.arguments.gateways

            / gateways_per_row
        )

        for gateway_index in range(
            self.arguments.gateways
        ):

            row_index = (

                gateway_index

                // gateways_per_row
            )

            column_index = (

                gateway_index

                % gateways_per_row
            )

            definition_index = (

                row_index

                % len(row_definitions)
            )

            definition = row_definitions[
                definition_index
            ][column_index]

            x = -30.0 + column_index * 20.0

            y = 48.0 - row_index * 16.0

            placement = self.create_placement(

                row_index=row_index,

                column_index=column_index,

                position=(x, y, 0.0),

                definition=definition
            )

            placements.append(
                placement
            )

        minimum_y = (

            48.0

            - (row_count - 1) * 16.0

            - 22.0
        )

        bounds = EnvironmentBounds(

            minimum_x=-50.0,

            maximum_x=50.0,

            minimum_y=minimum_y,

            maximum_y=70.0
        )

        district = GatewayDistrict(

            placements=tuple(placements),

            bounds=bounds,

            corridor_bounds=bounds,

            connecting_street_bounds=bounds,

            row_count=row_count
        )

        return district


    def create_ground_grid(self):

        bounds = self.gateway_district.bounds

        width = (

            bounds.maximum_x

            - bounds.minimum_x
        )

        depth = (

            bounds.maximum_y

            - bounds.minimum_y
        )

        centre_x = (

            bounds.minimum_x

            + bounds.maximum_x

        ) / 2.0

        centre_y = (

            bounds.minimum_y

            + bounds.maximum_y

        ) / 2.0

        self.ground_grid = GroundGrid(

            parent=self.inspection_node,

            width=width,

            depth=depth,

            spacing=1.0,

            major_interval=5
        )

        self.ground_grid.node.setPos(

            centre_x,

            centre_y,

            0.0
        )


    def create_gateways(self):

        self.gateway_node = (
            self.inspection_node.attachNewNode(
                "inspection_gateways"
            )
        )

        if self.arguments.batched_gateways:

            self.gateway_structure_renderer = (
                GatewayStructureRenderer(

                    parent=self.gateway_node,

                    gateway_district=self.gateway_district
                )
            )

        include_structure = (
            not self.arguments.batched_gateways
        )

        for index, placement in enumerate(
            self.gateway_district.placements
        ):

            animation_phase = (
                index * 0.37
            )

            gateway = DirectoryGateway(

                parent=self.gateway_node,

                position=placement.position,

                visual_properties=placement.visual_properties,

                heading=placement.heading,

                metadata=placement.metadata,

                animation_phase=animation_phase,

                include_structure=include_structure,

                include_signage=False
            )

            self.gateways.append(
                gateway
            )


    def configure_camera(self):

        # Begin within the activation distance of the
        # first gateway row, including in large districts.

        self.camera.setPos(

            0.0,

            75.0,

            18.0
        )

        self.camera.lookAt(

            0.0,

            32.0,

            3.0
        )


    def create_gateway_crossing_monitor(self):

        self.gateway_crossing_monitor = None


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


    def register_application_events(self):

        BaseExplorerApp.register_application_events(
            self
        )

        self.accept(
            "1",
            self.show_eager_signage
        )

        self.accept(
            "2",
            self.show_dynamic_signage
        )

        self.accept(
            "3",
            self.toggle_signage_mode
        )

        self.accept(
            "4",
            self.toggle_signage_updates
        )

        self.accept(
            "5",
            self.print_runtime_information
        )

        self.accept(
            "6",
            self.start_performance_sampling
        )


    @property
    def materialised_signage_count(self):

        count = sum(

            1

            for gateway in self.gateways

            if gateway.is_signage_materialised
        )

        return count


    @property
    def visible_signage_count(self):

        count = sum(

            1

            for gateway in self.gateways

            if gateway.is_signage_visible
        )

        return count


    @property
    def eligible_gateway_count(self):

        count = sum(

            1

            for gateway in self.gateways

            if (

                gateway.is_materialised

                and gateway.has_signage_metadata
            )
        )

        return count


    def update_peak_signage_count(self):

        self.peak_signage_count = max(

            self.peak_signage_count,

            self.materialised_signage_count
        )


    def destroy_signage_manager(self):

        if self.signage_manager is None:

            return

        self.signage_manager.destroy()

        self.signage_manager = None


    def release_all_signage(self):

        first_error = None

        for gateway in self.gateways:

            try:

                gateway.destroy_signage()

            except Exception as error:

                if first_error is None:

                    first_error = error

        if first_error is not None:

            raise first_error


    def show_eager_signage(self):

        if self.signage_mode == "eager":

            return

        if (

            len(self.gateways)
            > self.MAXIMUM_SAFE_EAGER_GATEWAYS

            and not self.arguments.allow_large
        ):

            print()

            print(
                "Eager signage mode refused."
            )

            print(
                "Use --allow-large to enable eager "
                "signage in large environments."
            )

            return

        started = perf_counter()

        self.destroy_signage_manager()

        self.signage_mode = None

        try:

            for gateway in self.gateways:

                gateway.create_signage()

        except Exception:

            self.release_all_signage()

            self.show_dynamic_signage()

            raise

        self.complete_mode_switch(

            mode="eager",

            started=started
        )


    def show_dynamic_signage(self):

        if self.signage_mode == "dynamic":

            return

        started = perf_counter()

        self.destroy_signage_manager()

        self.signage_mode = None

        self.release_all_signage()

        self.signage_manager = GatewaySignageManager(

            gateways=self.gateways,

            policy=self.signage_policy
        )

        self.complete_mode_switch(

            mode="dynamic",

            started=started
        )


    def complete_mode_switch(
        self,
        mode,
        started
    ):

        self.signage_mode = mode

        self.updates_paused = False

        self.peak_signage_count = (
            self.materialised_signage_count
        )

        self.mode_switch_duration = (

            perf_counter()

            - started
        )

        self.update_window_title()

        self.refresh_status_display()

        print()

        print(
            f"Signage mode: {mode.capitalize()}"
        )

        print(
            f"Mode switch duration: "
            f"{self.mode_switch_duration:.6f} seconds"
        )

        print(
            f"Materialised signage: "
            f"{self.materialised_signage_count:,}"
        )

        # Exclude the synchronous mode switch from
        # subsequent steady-state frame measurements.

        if self.status_text is not None:

            self.start_performance_sampling()


    def toggle_signage_mode(self):

        if self.signage_mode == "eager":

            self.show_dynamic_signage()

        else:

            self.show_eager_signage()


    def toggle_signage_updates(self):

        if self.signage_mode != "dynamic":

            print(
                "Dynamic signage mode is not active."
            )

            return

        self.updates_paused = (
            not self.updates_paused
        )

        if self.updates_paused:

            print(
                "Dynamic signage updates paused."
            )

        else:

            print(
                "Dynamic signage updates resumed."
            )

        self.refresh_status_display()


    def update_signage(
        self,
        task
    ):

        current_time = perf_counter()

        if (

            self.signage_mode == "dynamic"

            and not self.updates_paused

            and self.signage_manager is not None
        ):

            # Gateway positions are relative to the
            # inspection environment, not the camera parent.

            position = self.camera.getPos(
                self.inspection_node
            )

            camera_position = (

                float(position[0]),

                float(position[1]),

                float(position[2])
            )

            selection = self.signage_manager.update(

                camera_position=camera_position,

                current_time=current_time
            )

            if selection is not None:

                self.update_peak_signage_count()

        self.update_status_display(
            current_time
        )

        return task.cont


    def create_status_display(self):

        self.status_text = OnscreenText(

            parent=self.aspect2d,

            text="",

            pos=(-1.25, 0.90),

            scale=0.045,

            fg=(0.3, 0.9, 1.0, 1.0),

            shadow=(0.0, 0.0, 0.0, 1.0),

            align=TextNode.ALeft,

            mayChange=True
        )

        self.refresh_status_display()


    def update_status_display(
        self,
        current_time
    ):

        if self.last_status_update is not None:

            elapsed = (

                current_time

                - self.last_status_update
            )

            if elapsed < 0.25:

                return

        self.last_status_update = current_time

        self.refresh_status_display()


    def refresh_status_display(self):

        if self.status_text is None:

            return

        mode = self.signage_mode

        if mode is None:

            mode = "Initialising"

        mode = mode.capitalize()

        if self.updates_paused:

            mode += " (Paused)"

        materialised = (
            self.materialised_signage_count
        )

        visible = (
            self.visible_signage_count
        )

        if self.signage_mode == "dynamic":

            capacity = (
                self.signage_policy.maximum_materialised_signage
            )

        else:

            capacity = (
                self.eligible_gateway_count
            )

        clock = ClockObject.getGlobalClock()

        fps = clock.getAverageFrameRate()

        text = (

            f"Signage: {mode}\n"

            f"Gateways: {len(self.gateways):,}\n"

            f"Resident: {materialised:,}/{capacity:,}\n"

            f"Visible: {visible:,}\n"

            f"Peak resident: {self.peak_signage_count:,}\n"

            f"FPS: {fps:.1f}"
        )

        if self.signage_manager is not None:

            statistics = (
                self.signage_manager.statistics
            )

            text += (

                f"\nCreated: "
                f"{statistics.successful_creations:,}"

                f"\nReleased: "
                f"{statistics.successful_releases:,}"

                f"\nLast update: "
                f"{statistics.last_update_duration * 1000:.2f} ms"

                f"\nMaximum update: "
                f"{statistics.maximum_update_duration * 1000:.2f} ms"
            )

        self.status_text.setText(
            text
        )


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

        return task.done


    def print_layout_information(self):

        print()

        print("GATEWAY SIGNAGE INSPECTION")

        print("==========================")

        print()

        print("CONTROLS")

        print("--------")

        print("1 - Eager signage")

        print("2 - Dynamic signage")

        print("3 - Toggle signage mode")

        print("4 - Pause/resume dynamic updates")

        print("5 - Print runtime information")

        print("6 - Restart performance sampling")

        print("B - Toggle bloom")

        print()

        print("SIGNAGE POLICY")

        print("--------------")

        policy = self.signage_policy

        print(
            f"Activation distance: "
            f"{policy.activation_distance:.2f}"
        )

        print(
            f"Release distance: "
            f"{policy.release_distance:.2f}"
        )

        print(
            f"Hysteresis distance: "
            f"{policy.hysteresis_distance:.2f}"
        )

        print(
            f"Maximum materialised signage: "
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
            f"{policy.update_interval_seconds:.3f} seconds"
        )

        print()

        print(
            f"Environment construction: "
            f"{self.construction_duration:.6f} seconds"
        )

        self.print_geometry_information()

        self.memory_monitor.print_snapshot(

            "MEMORY BEFORE CONSTRUCTION",

            self.memory_before_construction
        )

        self.memory_monitor.print_snapshot(

            "MEMORY AFTER CONSTRUCTION",

            self.memory_after_construction
        )


    def print_geometry_information(self):

        structure_geometry_count = 0

        signage_geometry_count = 0

        energy_geometry_count = 0

        texture_count = 0

        for gateway in self.gateways:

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

                geometry = component.node.findAllMatches(
                    "**/+GeomNode"
                )

                structure_geometry_count += (
                    geometry.getNumPaths()
                )

            signage = gateway.signage

            if signage is not None:

                if signage.node is not None:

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

            energy = gateway.energy_field

            if energy is not None:

                if energy.node is not None:

                    geometry = energy.node.findAllMatches(
                        "**/+GeomNode"
                    )

                    energy_geometry_count += (
                        geometry.getNumPaths()
                    )

        renderer = self.gateway_structure_renderer

        if renderer is not None:

            geometry = renderer.node.findAllMatches(
                "**/+GeomNode"
            )

            structure_geometry_count += (
                geometry.getNumPaths()
            )

        geometry = self.gateway_node.findAllMatches(
            "**/+GeomNode"
        )

        actual_geometry_count = (
            geometry.getNumPaths()
        )

        component_geometry_count = (

            structure_geometry_count

            + signage_geometry_count

            + energy_geometry_count
        )

        expected_signage_geometry_count = (

            self.materialised_signage_count

            * 3
        )

        expected_texture_count = (

            self.materialised_signage_count

            * 2
        )

        print()

        print("GATEWAY GEOMETRY")

        print("================")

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
            f"Signage texture references: "
            f"{texture_count:,}"
        )

        print(
            f"Actual gateway geometry nodes: "
            f"{actual_geometry_count:,}"
        )

        print(
            f"Component geometry nodes: "
            f"{component_geometry_count:,}"
        )

        print(
            f"Geometry counts agree: "
            f"{actual_geometry_count == component_geometry_count}"
        )

        print(
            f"Signage geometry counts agree: "
            f"{signage_geometry_count == expected_signage_geometry_count}"
        )

        print(
            f"Signage texture counts agree: "
            f"{texture_count == expected_texture_count}"
        )


    def print_manager_statistics(self):

        if self.signage_manager is None:

            return

        manager = self.signage_manager

        statistics = manager.statistics

        print()

        print("SIGNAGE MANAGER STATISTICS")

        print("==========================")

        print(
            f"Completed updates: "
            f"{statistics.completed_updates:,}"
        )

        print(
            f"Skipped updates: "
            f"{statistics.skipped_updates:,}"
        )

        print(
            f"Successful creations: "
            f"{statistics.successful_creations:,}"
        )

        print(
            f"Successful releases: "
            f"{statistics.successful_releases:,}"
        )

        print(
            f"Creation failures: "
            f"{statistics.creation_failures:,}"
        )

        print(
            f"Release failures: "
            f"{statistics.release_failures:,}"
        )

        print(
            f"Peak materialised signage: "
            f"{statistics.peak_materialised_count:,}"
        )

        print(
            f"Available capacity: "
            f"{manager.available_capacity:,}"
        )

        print(
            f"Total creation duration: "
            f"{statistics.total_creation_duration:.6f} seconds"
        )

        print(
            f"Total release duration: "
            f"{statistics.total_release_duration:.6f} seconds"
        )

        print(
            f"Average creation duration: "
            f"{statistics.average_creation_duration * 1000:.3f} ms"
        )

        print(
            f"Average release duration: "
            f"{statistics.average_release_duration * 1000:.3f} ms"
        )

        print(
            f"Average update duration: "
            f"{statistics.average_update_duration * 1000:.3f} ms"
        )

        print(
            f"Last update duration: "
            f"{statistics.last_update_duration * 1000:.3f} ms"
        )

        print(
            f"Maximum update duration: "
            f"{statistics.maximum_update_duration * 1000:.3f} ms"
        )

        limit = (
            self.signage_policy.maximum_materialised_signage
        )

        residency_compliant = (

            manager.materialised_signage_count <= limit

            and statistics.peak_materialised_count <= limit
        )

        print(
            f"Residency limit respected: "
            f"{residency_compliant}"
        )

        counts_agree = (

            manager.materialised_signage_count

            == self.materialised_signage_count
        )

        print(
            f"Manager residency counts agree: "
            f"{counts_agree}"
        )


    def print_runtime_information(self):

        print()

        print("GATEWAY SIGNAGE RUNTIME INFORMATION")

        print("===================================")

        print(
            f"Signage mode: "
            f"{self.signage_mode}"
        )

        print(
            f"Updates paused: "
            f"{self.updates_paused}"
        )

        print(
            f"Logical gateways: "
            f"{len(self.gateways):,}"
        )

        print(
            f"Eligible gateways: "
            f"{self.eligible_gateway_count:,}"
        )

        print(
            f"Materialised signage: "
            f"{self.materialised_signage_count:,}"
        )

        print(
            f"Visible signage: "
            f"{self.visible_signage_count:,}"
        )

        print(
            f"Peak materialised signage: "
            f"{self.peak_signage_count:,}"
        )

        print(
            f"Mode switch duration: "
            f"{self.mode_switch_duration:.6f} seconds"
        )

        position = self.camera.getPos(
            self.inspection_node
        )

        print(
            f"Camera position: "
            f"({position[0]:.2f}, "
            f"{position[1]:.2f}, "
            f"{position[2]:.2f})"
        )

        self.print_manager_statistics()

        self.print_geometry_information()

        self.frame_sampler.print_statistics()

        snapshot = self.memory_monitor.capture()

        self.memory_monitor.print_snapshot(

            "CURRENT PROCESS MEMORY",

            snapshot
        )


    def destroy_application_resources(self):

        self.taskMgr.remove(
            self.signage_task_name
        )

        self.taskMgr.remove(
            self.performance_task_name
        )

        for event in (

            "1",

            "2",

            "3",

            "4",

            "5",

            "6"
        ):

            self.ignore(
                event
            )

        started = perf_counter()

        try:

            if self.status_text is not None:

                self.status_text.destroy()

                self.status_text = None

            self.destroy_inspection_environment()

        finally:

            BaseExplorerApp.destroy_application_resources(
                self
            )

            self.destruction_duration = (

                perf_counter()

                - started
            )

            gc.collect()

            print()

            print("INSPECTION ENVIRONMENT CLEANUP")

            print("==============================")

            print(
                f"Destruction duration: "
                f"{self.destruction_duration:.6f} seconds"
            )

            snapshot = self.memory_monitor.capture()

            self.memory_monitor.print_snapshot(

                "MEMORY AFTER INSPECTION CLEANUP",

                snapshot
            )


    def destroy_inspection_environment(self):

        first_error = None

        manager = self.signage_manager

        renderer = self.gateway_structure_renderer

        gateways = tuple(
            self.gateways
        )

        operations = [

            self.destroy_signage_manager
        ]

        operations.extend(

            gateway.destroy

            for gateway in gateways
        )

        if renderer is not None:

            operations.append(
                renderer.destroy
            )

        if self.ground_grid is not None:

            operations.append(
                self.ground_grid.destroy
            )

        for operation in operations:

            try:

                operation()

            except Exception as error:

                if first_error is None:

                    first_error = error

        if manager is not None:

            if not manager.is_destroyed:

                try:

                    manager.destroy()

                except Exception as error:

                    if first_error is None:

                        first_error = error

        gateways_released = all(

            not gateway.is_materialised

            and gateway.signage is None

            and gateway.energy_field is None

            for gateway in gateways
        )

        manager_released = (

            manager is None

            or (

                manager.is_destroyed

                and manager.gateway_count == 0
            )
        )

        structures_released = (

            renderer is None

            or (

                not renderer.is_materialised

                and renderer.node is None

                and renderer.batch_renderer_count == 0
            )
        )

        if self.inspection_node is not None:

            self.inspection_node.removeNode()

        self.inspection_node = None

        self.gateway_node = None

        self.gateway_district = None

        self.ground_grid = None

        self.gateways.clear()

        self.signage_manager = None

        self.gateway_structure_renderer = None

        self.signage_mode = None

        print()

        print(
            f"Gateway resources released: "
            f"{gateways_released}"
        )

        print(
            f"Signage manager released: "
            f"{manager_released}"
        )

        print(
            f"Batched structures released: "
            f"{structures_released}"
        )

        if first_error is not None:

            raise first_error


def parse_arguments():

    parser = argparse.ArgumentParser(

        description=(
            "Inspect dynamic gateway signage "
            "materialisation and rendering performance."
        )
    )

    parser.add_argument(

        "--gateways",

        type=int,

        default=28
    )

    parser.add_argument(

        "--mode",

        choices=("eager", "dynamic"),

        default="dynamic"
    )

    parser.add_argument(

        "--batched-gateways",

        action="store_true"
    )

    parser.add_argument(

        "--activation-distance",

        type=float,

        default=60.0
    )

    parser.add_argument(

        "--release-distance",

        type=float,

        default=80.0
    )

    parser.add_argument(

        "--maximum-signage",

        type=int,

        default=32
    )

    parser.add_argument(

        "--maximum-creations",

        type=int,

        default=1
    )

    parser.add_argument(

        "--maximum-releases",

        type=int,

        default=4
    )

    parser.add_argument(

        "--update-interval",

        type=float,

        default=0.1
    )

    parser.add_argument(

        "--warmup",

        type=float,

        default=5.0
    )

    parser.add_argument(

        "--duration",

        type=float,

        default=15.0
    )

    parser.add_argument(

        "--no-bloom",

        action="store_true"
    )

    parser.add_argument(

        "--allow-large",

        action="store_true"
    )

    arguments = parser.parse_args()

    if arguments.gateways <= 0:

        parser.error(
            "Gateway count must be positive."
        )

    if (

        not math.isfinite(arguments.warmup)

        or arguments.warmup < 0
    ):

        parser.error(
            "Warmup must be finite and non-negative."
        )

    if (

        not math.isfinite(arguments.duration)

        or arguments.duration <= 0
    ):

        parser.error(
            "Duration must be finite and positive."
        )

    if (

        arguments.mode == "eager"

        and arguments.gateways
        > GatewaySignageInspectionApp.MAXIMUM_SAFE_EAGER_GATEWAYS

        and not arguments.allow_large
    ):

        parser.error(
            "Eager signage with more than 200 gateways "
            "requires --allow-large."
        )

    try:

        GatewaySignagePolicy(

            activation_distance=(
                arguments.activation_distance
            ),

            release_distance=(
                arguments.release_distance
            ),

            maximum_materialised_signage=(
                arguments.maximum_signage
            ),

            maximum_creations_per_update=(
                arguments.maximum_creations
            ),

            maximum_releases_per_update=(
                arguments.maximum_releases
            ),

            update_interval_seconds=(
                arguments.update_interval
            )
        )

    except ValueError as error:

        parser.error(
            str(error)
        )

    return arguments


def main():

    arguments = parse_arguments()

    app = GatewaySignageInspectionApp(
        arguments=arguments
    )

    try:

        app.run()

    finally:

        app.destroy()

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )