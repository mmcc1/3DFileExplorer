import argparse

from time import perf_counter

from panda3d.core import WindowProperties

from base_explorer_app import BaseExplorerApp

from filesystem.drive_enumerator import DriveEnumerator

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)

from filesystem.drive_information_provider import (
    DriveInformationProvider
)

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from filesystem.synthetic_drive_filesystem import (
    SyntheticDriveFilesystem
)

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)

from models.drive_snapshot import DriveSnapshot

from rendering.drive_hub_renderer import DriveHubRenderer

from inspect_drives import (
    print_volume_information,
    print_storage_information,
    print_filesystem_warnings
)


class DriveHubInspectionApp(BaseExplorerApp):

    def __init__(
        self,
        snapshot,
        enumeration_duration,
        information_duration=None,
        synthetic=False
    ):

        if not isinstance(
            snapshot,
            DriveSnapshot
        ):

            raise TypeError(
                "Expected a drive snapshot."
            )

        self.snapshot = snapshot

        self.enumeration_duration = (
            enumeration_duration
        )

        self.information_duration = (
            information_duration
        )

        self.synthetic = synthetic

        self.layout_duration = 0.0

        self.materialisation_duration = 0.0

        super().__init__()


    def configure_window(self):

        super().configure_window()

        if self.synthetic:

            title = (

                "3D File Explorer - "

                f"Synthetic Drive Hub "

                f"({self.snapshot.drive_count} drives)"
            )

        else:

            title = "3D File Explorer - Windows Drive Hub"

        properties = WindowProperties()

        properties.setTitle(
            title
        )

        self.win.requestProperties(
            properties
        )


    def create_layout_engine(self):

        engine = DriveHubLayoutEngine()

        return engine


    def create_initial_environment(self):

        builder = DriveHubEnvironmentBuilder(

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

        materialisation_start = perf_counter()

        self.environment_renderer = DriveHubRenderer(

            parent=self.render
        )

        self.environment_renderer.create(
            self.layout
        )

        self.materialisation_duration = (

            perf_counter()

            - materialisation_start
        )


    def print_layout_information(self):

        print()

        print("DRIVE HUB ENVIRONMENT INSPECTION")

        print("================================")

        if self.synthetic:

            print(
                "Source: Synthetic filesystem"
            )

        else:

            print(
                "Source: Windows logical drives"
            )

        print(
            f"Enumerated at: "
            f"{self.snapshot.enumerated_at}"
        )

        print(
            f"Drives: "
            f"{self.snapshot.drive_count}"
        )

        print(
            f"Warnings: "
            f"{self.snapshot.warning_count}"
        )

        self.print_hub_information()

        self.print_drive_information()

        self.print_materialisation_information()

        self.print_performance_information()

        print()

        print_filesystem_warnings(
            self.snapshot
        )

        print()

        print(
            "Gateway crossings are diagnostic only."
        )

        print(
            "Directory transitions are disabled."
        )

        print()


    def print_hub_information(self):

        print()

        print("DRIVE HUB LAYOUT")

        print("================")

        print(
            f"Drive gateways: "
            f"{self.layout.gateway_count}"
        )

        print(
            f"Empty hub: "
            f"{self.layout.is_empty}"
        )

        print(
            f"Plaza radius: "
            f"{self.layout.plaza_radius:.2f}"
        )

        print(
            f"Gateway ring radius: "
            f"{self.layout.ring_radius:.2f}"
        )

        print(
            f"Width: "
            f"{self.layout.width:.2f}"
        )

        print(
            f"Depth: "
            f"{self.layout.depth:.2f}"
        )

        print(
            f"Environment centre: "
            f"{self.layout.bounds.centre}"
        )

        print(
            f"Navigation origin: "
            f"{self.layout.navigation_origin}"
        )


    def print_drive_information(self):

        if self.snapshot.is_empty:

            return

        print()

        print("DRIVE INFORMATION")

        print("=================")

        for placement in self.layout.placements:

            metadata = placement.metadata

            drive = metadata.drive_metadata

            x, y, z = placement.position

            print()

            print(
                f"Drive: {drive.name}"
            )

            print(
                f"Display name: {drive.display_name}"
            )

            print(
                f"Root path: {drive.absolute_path}"
            )

            print(
                f"Type: {drive.type_label}"
            )

            print(
                f"Gateway position: "
                f"({x:.3f}, {y:.3f}, {z:.3f})"
            )

            print(
                f"Gateway heading: "
                f"{placement.heading:.3f}"
            )

            print()

            print_volume_information(
                drive
            )

            print()

            print_storage_information(
                drive
            )


    def print_materialisation_information(self):

        renderer = self.environment_renderer

        infrastructure = (
            renderer.drive_hub_infrastructure
        )

        print()

        print("MATERIALISATION")

        print("===============")

        print(
            f"Materialised: "
            f"{renderer.is_materialised}"
        )

        print(
            f"Drive gateways: "
            f"{renderer.drive_gateway_count}"
        )

        print(
            f"Pathways: "
            f"{infrastructure.pathway_count}"
        )

        print(
            f"File monoliths: "
            f"{renderer.file_monolith_count}"
        )


    def print_performance_information(self):

        total_duration = (

            self.enumeration_duration

            + self.layout_duration

            + self.materialisation_duration
        )

        if self.information_duration is not None:

            total_duration += (
                self.information_duration
            )

        print()

        print("PERFORMANCE")

        print("===========")

        if self.synthetic:

            print(
                f"Synthetic snapshot generation: "
                f"{self.enumeration_duration:.6f} seconds"
            )

        else:

            print(
                f"Drive enumeration: "
                f"{self.enumeration_duration:.6f} seconds"
            )

        if self.information_duration is not None:

            print(
                f"Information retrieval: "
                f"{self.information_duration:.6f} seconds"
            )

        elif not self.synthetic:

            print(
                "Information retrieval: Skipped"
            )

        print(
            f"Layout construction: "
            f"{self.layout_duration:.6f} seconds"
        )

        print(
            f"Materialisation: "
            f"{self.materialisation_duration:.6f} seconds"
        )

        print(
            f"Total environment construction: "
            f"{total_duration:.6f} seconds"
        )


def create_native_snapshot(
    include_details
):

    enumeration_start = perf_counter()

    enumerator = DriveEnumerator()

    snapshot = enumerator.enumerate()

    enumeration_duration = (

        perf_counter()

        - enumeration_start
    )

    information_duration = None

    if include_details:

        information_start = perf_counter()

        provider = DriveInformationProvider(

            drive_api=enumerator.drive_api
        )

        snapshot = provider.enrich_snapshot(
            snapshot
        )

        information_duration = (

            perf_counter()

            - information_start
        )

    return (

        snapshot,

        enumeration_duration,

        information_duration
    )


def create_synthetic_snapshot(
    count
):

    enumeration_start = perf_counter()

    filesystem = SyntheticDriveFilesystem()

    snapshot = filesystem.create_snapshot(
        count
    )

    enumeration_duration = (

        perf_counter()

        - enumeration_start
    )

    return (

        snapshot,

        enumeration_duration,

        None
    )


def main():

    parser = argparse.ArgumentParser(

        description=(

            "Inspect Windows logical drives "

            "as a 3D drive hub environment."
        )
    )

    source_options = (
        parser.add_mutually_exclusive_group()
    )

    source_options.add_argument(

        "--synthetic",

        type=int,

        metavar="COUNT",

        help=(

            "Generate a synthetic drive hub "

            "containing zero to 26 drives."
        )
    )

    source_options.add_argument(

        "--no-details",

        action="store_true",

        help=(

            "Enumerate Windows logical drives "

            "without retrieving detailed information."
        )
    )

    arguments = parser.parse_args()

    synthetic = (
        arguments.synthetic is not None
    )

    if synthetic:

        if not 0 <= arguments.synthetic <= 26:

            parser.error(
                "Synthetic drive count must be "
                "between zero and 26."
            )

    print()

    if synthetic:

        print(
            "Generating synthetic drive snapshot..."
        )

    else:

        print(
            "Enumerating Windows logical drives..."
        )

    try:

        if synthetic:

            (
                snapshot,
                enumeration_duration,
                information_duration
            ) = create_synthetic_snapshot(
                arguments.synthetic
            )

        else:

            (
                snapshot,
                enumeration_duration,
                information_duration
            ) = create_native_snapshot(

                include_details=not arguments.no_details
            )

    except (
        DriveEnumerationError,
        OSError,
        ValueError
    ) as exception:

        print()

        print(
            str(exception)
        )

        return 1

    print()

    print(
        f"Drives: {snapshot.drive_count}"
    )

    print(
        f"Warnings: {snapshot.warning_count}"
    )

    print()

    print(
        "Constructing drive hub environment..."
    )

    app = DriveHubInspectionApp(

        snapshot=snapshot,

        enumeration_duration=enumeration_duration,

        information_duration=information_duration,

        synthetic=synthetic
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