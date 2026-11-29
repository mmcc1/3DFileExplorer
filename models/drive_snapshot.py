from dataclasses import dataclass

from datetime import datetime

from models.drive_metadata import DriveMetadata

from models.filesystem_warning import FilesystemWarning


@dataclass(frozen=True)
class DriveSnapshot:

    enumerated_at: datetime

    drives: tuple[DriveMetadata, ...] = ()

    warnings: tuple[FilesystemWarning, ...] = ()


    def __post_init__(self):

        if not isinstance(
            self.enumerated_at,
            datetime
        ):

            raise ValueError(
                "Invalid enumeration timestamp."
            )

        drives = tuple(
            self.drives
        )

        warnings = tuple(
            self.warnings
        )

        letters = set()

        for metadata in drives:

            if not isinstance(
                metadata,
                DriveMetadata
            ):

                raise TypeError(
                    "Invalid drive metadata."
                )

            if metadata.letter in letters:

                raise ValueError(
                    f"Duplicate drive letter: "
                    f"{metadata.letter}"
                )

            letters.add(
                metadata.letter
            )

        for warning in warnings:

            if not isinstance(
                warning,
                FilesystemWarning
            ):

                raise TypeError(
                    "Invalid filesystem warning."
                )

        object.__setattr__(
            self,
            "drives",
            drives
        )

        object.__setattr__(
            self,
            "warnings",
            warnings
        )


    @property
    def drive_count(self):

        return len(
            self.drives
        )


    @property
    def warning_count(self):

        return len(
            self.warnings
        )


    @property
    def has_warnings(self):

        return self.warning_count > 0


    @property
    def is_empty(self):

        return self.drive_count == 0