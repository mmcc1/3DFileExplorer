from dataclasses import dataclass

from datetime import datetime

from models.filesystem_entry_type import FilesystemEntryType


@dataclass(frozen=True)
class DirectoryMetadata:

    name: str

    absolute_path: str

    created_at: datetime

    modified_at: datetime

    entry_type: FilesystemEntryType = (
        FilesystemEntryType.DIRECTORY
    )

    file_attributes: int | None = None

    reparse_tag: int | None = None


    def __post_init__(self):

        if not isinstance(
            self.name,
            str
        ) or not self.name.strip():

            raise ValueError(
                "Directory name cannot be empty."
            )

        if not isinstance(
            self.absolute_path,
            str
        ) or not self.absolute_path.strip():

            raise ValueError(
                "Directory path cannot be empty."
            )

        if not isinstance(
            self.entry_type,
            FilesystemEntryType
        ):

            raise ValueError(
                "Invalid filesystem entry type."
            )

        if self.entry_type.is_file:

            raise ValueError(
                "Directory metadata cannot represent a file."
            )