import argparse

from time import perf_counter

from filesystem.drive_enumerator import DriveEnumerator

from filesystem.drive_enumeration_error import (
    DriveEnumerationError
)

from filesystem.drive_information_provider import (
    DriveInformationProvider
)


def print_volume_information(
    metadata
):

    information = metadata.volume_information

    if information is None:

        print("Volume information: Unavailable")

        return

    print(
        f"Volume label: "
        f"{information.volume_label or '(Unlabelled)'}"
    )

    print(
        f"Filesystem: "
        f"{information.filesystem_name}"
    )

    print(
        f"Volume serial number: "
        f"{information.formatted_serial_number}"
    )

    print(
        f"Maximum component length: "
        f"{information.maximum_component_length}"
    )

    print(
        f"Filesystem flags: "
        f"0x{information.filesystem_flags:08X}"
    )


def print_storage_information(
    metadata
):

    information = metadata.storage_information

    if information is None:

        print("Storage information: Unavailable")

        return

    print(
        f"Caller capacity: "
        f"{information.formatted_caller_capacity} "
        f"({information.caller_capacity_bytes:,} bytes)"
    )

    print(
        f"Volume-wide free space: "
        f"{information.formatted_volume_free_size} "
        f"({information.volume_free_bytes:,} bytes)"
    )

    print(
        f"Caller-available free space: "
        f"{information.formatted_caller_free_size} "
        f"({information.caller_free_bytes:,} bytes)"
    )

    used_size = information.formatted_caller_used_size

    utilisation = information.caller_utilisation_percentage

    if used_size is None:

        print(
            "Estimated caller utilised space: Unavailable"
        )

    else:

        print(
            f"Estimated caller utilised space: {used_size}"
        )

    if utilisation is None:

        print(
            "Estimated caller utilisation: Unavailable"
        )

    else:

        print(
            f"Estimated caller utilisation: "
            f"{utilisation:.2f}%"
        )


def print_filesystem_warnings(
    snapshot
):

    if not snapshot.has_warnings:

        return

    print("FILESYSTEM WARNINGS")

    print("===================")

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
        description="Inspect Windows logical drives."
    )

    parser.add_argument(

        "--details",

        action="store_true",

        help="Retrieve volume and storage information."
    )

    arguments = parser.parse_args()

    enumeration_start = perf_counter()

    try:

        enumerator = DriveEnumerator()

        snapshot = enumerator.enumerate()

    except (
        DriveEnumerationError,
        OSError
    ) as exception:

        print(
            str(exception)
        )

        return 1

    enumeration_duration = (

        perf_counter()

        - enumeration_start
    )

    information_duration = None

    if arguments.details:

        information_start = perf_counter()

        try:

            provider = DriveInformationProvider(
                drive_api=enumerator.drive_api
            )

            snapshot = provider.enrich_snapshot(
                snapshot
            )

        except OSError as exception:

            print(
                str(exception)
            )

            return 1

        information_duration = (

            perf_counter()

            - information_start
        )

    print()

    print("LOGICAL DRIVE INSPECTION")

    print("========================")

    print(
        f"Enumerated at: "
        f"{snapshot.enumerated_at}"
    )

    print(
        f"Drives: "
        f"{snapshot.drive_count}"
    )

    print(
        f"Warnings: "
        f"{snapshot.warning_count}"
    )

    print(
        f"Enumeration duration: "
        f"{enumeration_duration:.6f} seconds"
    )

    if information_duration is not None:

        print(
            f"Information retrieval duration: "
            f"{information_duration:.6f} seconds"
        )

        total_duration = (

            enumeration_duration

            + information_duration
        )

        print(
            f"Total duration: "
            f"{total_duration:.6f} seconds"
        )

    print()

    for metadata in snapshot.drives:

        print(
            f"Drive: {metadata.name}"
        )

        print(
            f"Root path: {metadata.absolute_path}"
        )

        print(
            f"Type: {metadata.type_label}"
        )

        if arguments.details:

            print(
                f"Display name: {metadata.display_name}"
            )

            print()

            print_volume_information(
                metadata
            )

            print()

            print_storage_information(
                metadata
            )

        print()

    print_filesystem_warnings(
        snapshot
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )