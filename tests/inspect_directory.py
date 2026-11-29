import argparse

from collections import Counter

from pathlib import Path

from time import perf_counter

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)


def format_size(
    size_bytes
):

    size = float(
        size_bytes
    )

    units = (

        "B",

        "KiB",

        "MiB",

        "GiB",

        "TiB",

        "PiB"
    )

    for unit in units:

        if size < 1024 or unit == units[-1]:

            if unit == "B":

                return f"{int(size)} {unit}"

            return f"{size:.2f} {unit}"

        size /= 1024


def print_snapshot_summary(
    snapshot,
    duration
):

    print()

    print("DIRECTORY INSPECTION")

    print("====================")

    print(
        f"Directory: {snapshot.directory_path}"
    )

    print(
        f"Parent: {snapshot.parent_path}"
    )

    print(
        f"Root directory: {snapshot.is_root}"
    )

    print(
        f"Files: {snapshot.file_count}"
    )

    print(
        f"Directories: {snapshot.directory_count}"
    )

    print(
        f"Total entries: {snapshot.entry_count}"
    )

    print(
        f"Total file size: "
        f"{format_size(snapshot.total_file_size_bytes)}"
    )

    print(
        f"Warnings: {snapshot.warning_count}"
    )

    print(
        f"Enumeration time: {duration:.6f} seconds"
    )

    print(
        f"Enumerated at: {snapshot.enumerated_at}"
    )


def print_entry_classifications(
    snapshot
):

    classifications = Counter()

    for metadata in snapshot.files:

        classifications[
            metadata.entry_type.value
        ] += 1

    for metadata in snapshot.directories:

        classifications[
            metadata.entry_type.value
        ] += 1

    print()

    print("ENTRY CLASSIFICATIONS")

    print("=====================")

    for entry_type, count in sorted(
        classifications.items()
    ):

        print(
            f"{entry_type}: {count}"
        )


def print_files(
    snapshot,
    limit
):

    print()

    print("FILES")

    print("=====")

    for metadata in snapshot.files[:limit]:

        print(
            f"{metadata.name} | "
            f"{metadata.formatted_size} | "
            f"{metadata.entry_type.value}"
        )

        print(
            f"    Path: {metadata.absolute_path}"
        )

        print(
            f"    Created: {metadata.created_at}"
        )

        print(
            f"    Modified: {metadata.modified_at}"
        )

        print(
            f"    Attributes: {metadata.file_attributes}"
        )

        print(
            f"    Reparse tag: {metadata.reparse_tag}"
        )

    remaining = (
        snapshot.file_count - limit
    )

    if remaining > 0:

        print(
            f"... {remaining} additional files."
        )


def print_directories(
    snapshot,
    limit
):

    print()

    print("DIRECTORIES")

    print("===========")

    for metadata in snapshot.directories[:limit]:

        print(
            f"{metadata.name} | "
            f"{metadata.entry_type.value}"
        )

        print(
            f"    Path: {metadata.absolute_path}"
        )

        print(
            f"    Created: {metadata.created_at}"
        )

        print(
            f"    Modified: {metadata.modified_at}"
        )

        print(
            f"    Attributes: {metadata.file_attributes}"
        )

        print(
            f"    Reparse tag: {metadata.reparse_tag}"
        )

    remaining = (
        snapshot.directory_count - limit
    )

    if remaining > 0:

        print(
            f"... {remaining} additional directories."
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
            f"Path: {warning.path}"
        )

        print(
            f"Operation: {warning.operation}"
        )

        print(
            f"Message: {warning.message}"
        )

        print(
            f"Error number: {warning.error_number}"
        )

        print(
            f"Windows error: {warning.windows_error}"
        )

        print()


def main():

    parser = argparse.ArgumentParser(
        description="Inspect immediate directory contents."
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

    start = perf_counter()

    try:

        snapshot = enumerator.enumerate(
            arguments.directory
        )

    except DirectoryEnumerationError as exception:

        print()

        print(
            str(exception)
        )

        return 1

    duration = (
        perf_counter() - start
    )

    print_snapshot_summary(
        snapshot,
        duration
    )

    print_entry_classifications(
        snapshot
    )

    print_files(
        snapshot,
        arguments.limit
    )

    print_directories(
        snapshot,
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