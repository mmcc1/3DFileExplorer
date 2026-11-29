from time import perf_counter

from inspect_city_blocks import create_test_files

from layout.city_block_packer import CityBlockPacker
from layout.city_layout_engine import CityLayoutEngine
from layout.city_layout_properties import CityLayoutProperties

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver


def inspect_layout(
    file_count,
    engine
):

    files = create_test_files(
        file_count
    )

    started_at = perf_counter()

    layout = engine.create_layout(
        files
    )

    layout_duration = (
        perf_counter()
        - started_at
    )

    started_at = perf_counter()

    world_placements = (
        layout.get_world_file_placements()
    )

    translation_duration = (
        perf_counter()
        - started_at
    )

    print()

    print(
        f"Files: {layout.file_count:,}"
    )

    print(
        f"Blocks: {layout.block_count:,}"
    )

    print(
        f"Expansion rings: {layout.ring_count:,}"
    )

    print(
        f"Available block positions: "
        f"{layout.available_block_count:,}"
    )

    print(
        f"Streets: {layout.street_count:,}"
    )

    print(
        f"Environment width: {layout.width:,.2f}"
    )

    print(
        f"Environment depth: {layout.depth:,.2f}"
    )

    print(
        f"Environment area: {layout.bounds.area:,.2f}"
    )

    print(
        f"World-space file placements: "
        f"{len(world_placements):,}"
    )

    print(
        f"Layout duration: "
        f"{layout_duration:.6f} seconds"
    )

    print(
        f"World translation duration: "
        f"{translation_duration:.6f} seconds"
    )

    print()

    print("FIRST BLOCK POSITIONS")

    print("---------------------")

    for block in layout.blocks[:16]:

        x, y, z = block.position

        print(
            f"Block: {block.block_index:4d} "
            f"Grid: ({block.grid_x:3d}, {block.grid_y:3d}) "
            f"World: ({x:8.2f}, {y:8.2f}, {z:5.2f}) "
            f"Files: {block.file_count:3d}"
        )


def main():

    properties = CityLayoutProperties()

    visual_resolver = FileVisualResolver(
        size_scaler=FileSizeScaler(),
        type_palette=FileTypePalette()
    )

    packer = CityBlockPacker(
        layout_properties=properties,
        file_visual_resolver=visual_resolver
    )

    engine = CityLayoutEngine(
        layout_properties=properties,
        block_packer=packer
    )

    print("CITY LAYOUT DIAGNOSTIC")

    print("======================")

    file_counts = (

        0,

        10,

        100,

        1000,

        5000,

        10000,

        50000
    )

    for file_count in file_counts:

        inspect_layout(
            file_count,
            engine
        )


if __name__ == "__main__":

    main()