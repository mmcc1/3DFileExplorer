from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from models.filesystem_entry_type import FilesystemEntryType

@dataclass(frozen=True)
class FileMetadata:

    name: str

    size_bytes: int

    created_at: datetime

    modified_at: datetime

    absolute_path: str | None = None

    entry_type: FilesystemEntryType = (
        FilesystemEntryType.FILE
    )

    file_attributes: int | None = None

    reparse_tag: int | None = None


    @property
    def extension(self):

        extension = Path(
            self.name
        ).suffix

        if not extension:

            return "FILE"

        return extension.lstrip(".").upper()


    @property
    def formatted_size(self):

        size = float(
            self.size_bytes
        )

        units = [
            "B",
            "KiB",
            "MiB",
            "GiB",
            "TiB",
            "PiB"
        ]

        for unit in units:

            if size < 1024 or unit == units[-1]:

                if unit == "B":

                    return f"{int(size)} {unit}"

                return f"{size:.1f} {unit}"

            size /= 1024