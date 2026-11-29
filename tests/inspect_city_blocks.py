import random

from datetime import datetime

from time import perf_counter

from layout.city_block_packer import CityBlockPacker
from layout.city_layout_properties import CityLayoutProperties

from models.file_metadata import FileMetadata

from spatial.file_size_scaler import FileSizeScaler
from spatial.file_type_palette import FileTypePalette
from spatial.file_visual_resolver import FileVisualResolver


def create_test_files(
    count
):

    generator = random.Random(
        42
    )

    timestamp = datetime.now()

    extensions = (

        "txt",

        "pdf",

        "py",

        "png",

        "mp4",

        "zip",

        "json",

        "docx",

        "xlsx"
    )

    files = []

    for index in range(count):

        extension = generator.choice(
            extensions
        )

        exponent = generator.uniform(
            0,
            12
        )

        size_bytes = int(
            10 ** exponent
        )

        metadata = FileMetadata(
            name=f"file_{index:05d}.{extension}",
            size_bytes=size_bytes,
            created_at=timestamp,
            modified_at=timestamp
        )

        files.append(
            metadata
        )

    return files


def inspect_layout(
    file_count,
    packer
):

    files = create_test_files(
        file_count
    )

    started_at = perf_counter()

    blocks = packer.pack(
        files
    )

    elapsed = (
        perf_counter()
        - started_at
    )

    total_area = sum(
        block.area
        for block in blocks
    )

    occupied_area = sum(
        block.occupied_area
        for block in blocks
    )

    occupancy = (
        occupied_area / total_area
        if total_area > 0
        else 0.0
    )

    print()

    print(
        f"Files: {file_count:,}"
    )

    print(
        f"Blocks: {len(blocks):,}"
    )

    print(
        f"Total block area: {total_area:,.2f}"
    )

    print(
        f"Occupied area: {occupied_area:,.2f}"
    )

    print(
        f"Occupancy: {occupancy:.2%}"
    )

    print(
        f"Packing duration: {elapsed:.6f} seconds"
    )

    if blocks:

        first_block = blocks[0]

        print()

        print("FIRST BLOCK")

        print("-----------")

        for placement in first_block.files:

            x, y, z = placement.position

            width, depth, height = (
                placement.visual_properties.dimensions
            )

            print(
                f"{placement.metadata.name:<24} "
                f"Position: ({x:7.2f}, {y:7.2f}, {z:5.2f}) "
                f"Dimensions: "
                f"({width:5.2f}, {depth:5.2f}, {height:5.2f})"
            )


def main():

    layout_properties = CityLayoutProperties()

    size_scaler = FileSizeScaler()

    type_palette = FileTypePalette()

    visual_resolver = FileVisualResolver(
        size_scaler=size_scaler,
        type_palette=type_palette
    )

    packer = CityBlockPacker(
        layout_properties=layout_properties,
        file_visual_resolver=visual_resolver
    )

    print("CITY BLOCK PACKING DIAGNOSTIC")

    print("=============================")

    file_counts = (

        10,

        100,

        1000,

        5000,

        10000
    )

    for file_count in file_counts:

        inspect_layout(
            file_count,
            packer
        )


if __name__ == "__main__":

    main()