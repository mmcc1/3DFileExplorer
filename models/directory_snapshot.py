#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

from dataclasses import dataclass

from datetime import datetime

from models.file_metadata import FileMetadata

from models.directory_metadata import DirectoryMetadata

from models.filesystem_warning import FilesystemWarning


@dataclass(frozen=True)
class DirectorySnapshot:

    directory_path: str

    parent_path: str | None

    enumerated_at: datetime

    files: tuple[FileMetadata, ...] = ()

    directories: tuple[DirectoryMetadata, ...] = ()

    warnings: tuple[FilesystemWarning, ...] = ()


    def __post_init__(self):

        if not isinstance(
            self.directory_path,
            str
        ) or not self.directory_path.strip():

            raise ValueError(
                "Directory path cannot be empty."
            )

        if self.parent_path is not None:

            if not isinstance(
                self.parent_path,
                str
            ) or not self.parent_path.strip():

                raise ValueError(
                    "Parent path cannot be empty."
                )

        if not isinstance(
            self.enumerated_at,
            datetime
        ):

            raise ValueError(
                "Invalid enumeration timestamp."
            )

        files = tuple(
            self.files
        )

        directories = tuple(
            self.directories
        )

        warnings = tuple(
            self.warnings
        )

        for metadata in files:

            if not isinstance(
                metadata,
                FileMetadata
            ):

                raise TypeError(
                    "Invalid file metadata."
                )

        for metadata in directories:

            if not isinstance(
                metadata,
                DirectoryMetadata
            ):

                raise TypeError(
                    "Invalid directory metadata."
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
            "files",
            files
        )

        object.__setattr__(
            self,
            "directories",
            directories
        )

        object.__setattr__(
            self,
            "warnings",
            warnings
        )


    @property
    def file_count(self):

        return len(
            self.files
        )


    @property
    def directory_count(self):

        return len(
            self.directories
        )


    @property
    def entry_count(self):

        return (
            self.file_count
            + self.directory_count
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

        return self.entry_count == 0


    @property
    def has_parent(self):

        return self.parent_path is not None


    @property
    def is_root(self):

        return not self.has_parent


    @property
    def total_file_size_bytes(self):

        total = sum(

            metadata.size_bytes

            for metadata in self.files
        )

        return total