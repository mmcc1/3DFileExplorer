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

import os
import stat

from datetime import datetime
from pathlib import Path

from models.file_metadata import FileMetadata

from models.directory_metadata import DirectoryMetadata

from models.directory_snapshot import DirectorySnapshot

from models.filesystem_entry_type import FilesystemEntryType

from models.filesystem_warning import FilesystemWarning

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)


class DirectoryEnumerator:

    def enumerate(
        self,
        directory_path
    ):

        path = self.normalise_path(
            directory_path
        )

        files = []

        directories = []

        warnings = []

        try:

            with os.scandir(path) as entries:

                for entry in entries:

                    self.process_entry(
                        entry=entry,
                        files=files,
                        directories=directories,
                        warnings=warnings
                    )

        except OSError as exception:

            raise DirectoryEnumerationError(
                directory_path=path,
                original_exception=exception
            ) from exception

        files.sort(
            key=self.metadata_sort_key
        )

        directories.sort(
            key=self.metadata_sort_key
        )

        warnings.sort(
            key=self.warning_sort_key
        )

        snapshot = DirectorySnapshot(
            directory_path=str(path),
            parent_path=self.get_parent_path(path),
            enumerated_at=datetime.now(),
            files=tuple(files),
            directories=tuple(directories),
            warnings=tuple(warnings)
        )

        return snapshot


    def normalise_path(
        self,
        directory_path
    ):

        if isinstance(
            directory_path,
            str
        ) and not directory_path.strip():

            raise ValueError(
                "Directory path cannot be empty."
            )

        path = Path(
            directory_path
        )

        absolute_path = os.path.abspath(
            path
        )

        return Path(
            absolute_path
        )


    def get_parent_path(
        self,
        path
    ):

        parent = path.parent

        if parent == path:

            return None

        return str(
            parent
        )


    def process_entry(
        self,
        entry,
        files,
        directories,
        warnings
    ):

        try:

            entry_stat = entry.stat(
                follow_symlinks=False
            )

        except OSError as exception:

            warning = FilesystemWarning.from_exception(
                path=entry.path,
                operation="stat",
                exception=exception
            )

            warnings.append(
                warning
            )

            return

        try:

            entry_type = self.classify_entry(
                entry_stat
            )

            is_directory = self.is_directory_entry(
                entry_stat=entry_stat,
                entry_type=entry_type
            )

            if is_directory:

                metadata = self.create_directory_metadata(
                    entry=entry,
                    entry_stat=entry_stat,
                    entry_type=entry_type
                )

                directories.append(
                    metadata
                )

            elif self.is_file_entry(
                entry_stat=entry_stat,
                entry_type=entry_type
            ):

                metadata = self.create_file_metadata(
                    entry=entry,
                    entry_stat=entry_stat,
                    entry_type=entry_type
                )

                files.append(
                    metadata
                )

            else:

                warning = FilesystemWarning(
                    path=str(entry.path),
                    operation="classify",
                    message="Unsupported filesystem entry type."
                )

                warnings.append(
                    warning
                )

        except OSError as exception:

            warning = FilesystemWarning.from_exception(
                path=entry.path,
                operation="metadata",
                exception=exception
            )

            warnings.append(
                warning
            )

        except (OverflowError, ValueError) as exception:

            warning = FilesystemWarning(
                path=str(entry.path),
                operation="metadata",
                message=str(exception)
            )

            warnings.append(
                warning
            )


    def classify_entry(
        self,
        entry_stat
    ):

        attributes = getattr(
            entry_stat,
            "st_file_attributes",
            None
        )

        reparse_tag = getattr(
            entry_stat,
            "st_reparse_tag",
            None
        )

        mode = entry_stat.st_mode

        if attributes is not None:

            is_reparse_point = bool(
                attributes
                & stat.FILE_ATTRIBUTE_REPARSE_POINT
            )

            is_directory = bool(
                attributes
                & stat.FILE_ATTRIBUTE_DIRECTORY
            )

            if is_reparse_point:

                if reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT:

                    return FilesystemEntryType.JUNCTION

                if reparse_tag == stat.IO_REPARSE_TAG_SYMLINK:

                    if is_directory:

                        return (
                            FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK
                        )

                    return (
                        FilesystemEntryType.FILE_SYMBOLIC_LINK
                    )

                return (
                    FilesystemEntryType.OTHER_REPARSE_POINT
                )

        if stat.S_ISLNK(mode):

            # Without Windows directory attributes,
            # the target type cannot be established
            # without following the symbolic link.

            return FilesystemEntryType.UNKNOWN

        if stat.S_ISDIR(mode):

            return FilesystemEntryType.DIRECTORY

        if stat.S_ISREG(mode):

            return FilesystemEntryType.FILE

        return FilesystemEntryType.UNKNOWN


    def is_directory_entry(
        self,
        entry_stat,
        entry_type
    ):

        if entry_type.is_directory:

            return True

        if entry_type.is_file:

            return False

        attributes = getattr(
            entry_stat,
            "st_file_attributes",
            None
        )

        if attributes is not None:

            return bool(
                attributes
                & stat.FILE_ATTRIBUTE_DIRECTORY
            )

        return stat.S_ISDIR(
            entry_stat.st_mode
        )


    def is_file_entry(
        self,
        entry_stat,
        entry_type
    ):

        if entry_type.is_file:

            return True

        if entry_type.is_directory:

            return False

        return stat.S_ISREG(
            entry_stat.st_mode
        )


    def create_file_metadata(
        self,
        entry,
        entry_stat,
        entry_type
    ):

        metadata = FileMetadata(
            name=entry.name,
            size_bytes=entry_stat.st_size,
            created_at=self.get_creation_time(entry_stat),
            modified_at=self.get_modification_time(entry_stat),
            absolute_path=str(entry.path),
            entry_type=entry_type,
            file_attributes=getattr(
                entry_stat,
                "st_file_attributes",
                None
            ),
            reparse_tag=getattr(
                entry_stat,
                "st_reparse_tag",
                None
            )
        )

        return metadata


    def create_directory_metadata(
        self,
        entry,
        entry_stat,
        entry_type
    ):

        metadata = DirectoryMetadata(
            name=entry.name,
            absolute_path=str(entry.path),
            created_at=self.get_creation_time(entry_stat),
            modified_at=self.get_modification_time(entry_stat),
            entry_type=entry_type,
            file_attributes=getattr(
                entry_stat,
                "st_file_attributes",
                None
            ),
            reparse_tag=getattr(
                entry_stat,
                "st_reparse_tag",
                None
            )
        )

        return metadata


    def get_creation_time(
        self,
        entry_stat
    ):

        timestamp = getattr(
            entry_stat,
            "st_birthtime",
            None
        )

        if timestamp is None:

            timestamp = entry_stat.st_ctime

        return datetime.fromtimestamp(
            timestamp
        )


    def get_modification_time(
        self,
        entry_stat
    ):

        return datetime.fromtimestamp(
            entry_stat.st_mtime
        )


    @staticmethod
    def metadata_sort_key(
        metadata
    ):

        return (

            metadata.name.casefold(),

            metadata.name
        )


    @staticmethod
    def warning_sort_key(
        warning
    ):

        return (

            warning.path.casefold(),

            warning.path,

            warning.operation
        )