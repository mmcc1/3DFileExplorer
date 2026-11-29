import argparse

from pathlib import Path

from time import perf_counter

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from filesystem.directory_environment_builder import (
    DirectoryEnvironmentBuilder
)

from layout.city_layout_properties import CityLayoutProperties

from layout.city_block_packer import CityBlockPacker

from layout.city_layout_engine import CityLayoutEngine

from layout.gateway_layout_properties import GatewayLayoutProperties

from layout.gateway_district_planner import GatewayDistrictPlanner

from layout.environment_layout_engine import EnvironmentLayoutEngine

from spatial.file_size_scaler import FileSizeScaler

from spatial.file_type_palette import FileTypePalette

from spatial.file_visual_resolver import FileVisualResolver


def create_layout_engine():

    city_properties = CityLayoutProperties()

    visual_resolver = FileVisualResolver(
        size_scaler=FileSizeScaler(),
        type_palette=FileTypePalette()
    )

    block_packer = CityBlockPacker(
        layout_properties=city_properties,
        file_visual_resolver=visual_resolver
    )

    city_engine = CityLayoutEngine(
        layout_properties=city_properties,
        block_packer=block_packer
    )

    district_planner = GatewayDistrictPlanner(
        layout_properties=GatewayLayoutProperties()
    )

    engine = EnvironmentLayoutEngine(
        city_layout_engine=city_engine,
        gateway_district_planner=district_planner
    )

    return engine


def print_summary(
    snapshot,
    layout,
    enumeration_duration,
    layout_duration
):

    print()

    print("DIRECTORY LAYOUT INSPECTION")

    print("===========================")

    print(
        f"Directory: {snapshot.directory_path}"
    )

    print(
        f"Parent: {snapshot.parent_path}"
    )

    print(
        f"Root directory: {snapshot.is_root}"
    )

    print()

    print("FILESYSTEM")

    print("==========")

    print(
        f"Files: {snapshot.file_count}"
    )

    print(
        f"Directories: {snapshot.directory_count}"
    )

    print(
        f"Warnings: {snapshot.warning_count}"
    )

    print(
        f"Total logical file size: "
        f"{snapshot.total_file_size_bytes:,} bytes"
    )

    print()

    print("ENVIRONMENT")

    print("===========")

    print(
        f"Files: {layout.file_count}"
    )

    print(
        f"Blocks: {layout.block_count}"
    )

    print(
        f"Streets: {layout.city.street_count}"
    )

    print(
        f"Gateways: {layout.gateway_count}"
    )

    print(
        f"City rings: {layout.city.ring_count}"
    )

    print(
        f"Available blocks: "
        f"{layout.city.available_block_count}"
    )

    print(
        f"Environment width: {layout.width:.2f}"
    )

    print(
        f"Environment depth: {layout.depth:.2f}"
    )

    print(
        f"Environment centre: "
        f"{layout.bounds.centre}"
    )

    print(
        f"Navigation origin: "
        f"{layout.navigation_origin}"
    )

    print()

    print("PERFORMANCE")

    print("===========")

    print(
        f"Enumeration: "
        f"{enumeration_duration:.6f} seconds"
    )

    print(
        f"Layout construction: "
        f"{layout_duration:.6f} seconds"
    )

    total_duration = (

        enumeration_duration

        + layout_duration
    )

    print(
        f"Total: {total_duration:.6f} seconds"
    )


def print_blocks(
    layout,
    limit
):

    print()

    print("CITY BLOCKS")

    print("===========")

    for positioned_block in layout.city.blocks[:limit]:

        block = positioned_block.block

        print(
            f"Block: {block.block_index}"
        )

        print(
            f"    Files: {block.file_count}"
        )

        print(
            f"    Position: {positioned_block.position}"
        )

        print(
            f"    Occupancy: {block.occupancy:.4f}"
        )

    remaining = (
        layout.block_count - limit
    )

    if remaining > 0:

        print(
            f"... {remaining} additional blocks."
        )


def print_gateways(
    layout,
    limit
):

    print()

    print("GATEWAYS")

    print("========")

    placements = layout.get_gateway_placements()

    for placement in placements[:limit]:

        metadata = placement.metadata

        print(
            f"{metadata.name} | "
            f"{metadata.type_label}"
        )

        print(
            f"    Destination: "
            f"{metadata.destination_path}"
        )

        print(
            f"    Position: {placement.position}"
        )

        print(
            f"    Heading: {placement.heading}"
        )

    remaining = (
        layout.gateway_count - limit
    )

    if remaining > 0:

        print(
            f"... {remaining} additional gateways."
        )


def print_warnings(
    snapshot
):

    if not snapshot.has_warnings:

        return

    print()

    print("WARNINGS")

    print("========")

    for warning in snapshot.warnings:

        print(
            f"{warning.path} | "
            f"{warning.operation} | "
            f"{warning.message}"
        )


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Inspect a procedural layout generated "
            "from an actual directory."
        )
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=str(Path.cwd())
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=10
    )

    arguments = parser.parse_args()

    if arguments.limit < 0:

        parser.error(
            "--limit must be non-negative."
        )

    enumerator = DirectoryEnumerator()

    layout_engine = create_layout_engine()

    builder = DirectoryEnvironmentBuilder(
        layout_engine=layout_engine
    )

    enumeration_start = perf_counter()

    try:

        snapshot = enumerator.enumerate(
            arguments.directory
        )

    except DirectoryEnumerationError as exception:

        print(
            str(exception)
        )

        return 1

    enumeration_duration = (

        perf_counter()

        - enumeration_start
    )

    layout_start = perf_counter()

    layout = builder.build(
        snapshot
    )

    layout_duration = (

        perf_counter()

        - layout_start
    )

    print_summary(
        snapshot,
        layout,
        enumeration_duration,
        layout_duration
    )

    print_blocks(
        layout,
        arguments.limit
    )

    print_gateways(
        layout,
        arguments.limit
    )

    print_warnings(
        snapshot
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )